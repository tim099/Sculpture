"""Generate the kohaya's hull, interior and sail spar in 0.1 m cells."""
from collections import deque
from math import cos, floor, pi, radians, sin
from pathlib import Path
import argparse
import csv
import json
import struct
import zlib

ROOT = Path(__file__).resolve().parent
PLAN = json.loads((ROOT / "plan.json").read_text(encoding="utf-8"))
YC = PLAN["center_y"]
WL = PLAN["waterline_z"]
SOLE = PLAN["sole_z"]
ROWS = PLAN["stations"]
RIG = PLAN["sail"]
OARS = PLAN["oars"]

def lerp(a, b, t):
    return a + (b - a) * t

def section(x):
    for a, b in zip(ROWS, ROWS[1:]):
        if a[0] <= x <= b[0]:
            rate = (x - a[0]) / (b[0] - a[0])
            return tuple(lerp(a[i], b[i], rate) for i in range(1, 4))
    raise ValueError(x)

def width(x, z):
    beam, keel, _ = section(x)
    height = max(0, z - keel)
    for a, b in (((0, .52), (2, .65)), ((2, .65), (6, .81)),
                 ((6, .81), (12, 1)), ((12, 1), (23, .95))):
        if a[0] <= height <= b[0]:
            return max(1, round(beam * lerp(a[1], b[1], (height - a[0]) / (b[0] - a[0]))))
    return max(1, round(beam * .95))

def paint(hexrgb):
    r, g, b = (int(hexrgb[i:i + 2], 16) for i in (0, 2, 4))
    return max(1, round(r * 7 / 255) * 32 + round(g * 7 / 255) * 4 + round(b * 3 / 255))

PLANKS = tuple(map(paint, ("805d34", "9a6e3e", "986334", "a17443", "aa804b")))
DARK = paint("412931")
IRON = paint("29232c")
STRIPE = paint("663637")
SOLE_COLORS = tuple(map(paint, ("bb9c65", "c6a675", "bf9d77", "ab8755")))

def vessel():
    hull, deck, mast, yard = {}, {}, {}, {}
    cells_below = 0
    for x in range(ROWS[0][0], ROWS[-1][0] + 1):
        _, k, edge = section(x)
        keel = round(k)
        cap = round(edge)
        for z in range(keel, cap + 1):
            w = width(x, z)
            cells_below += (2 * w + 1) if z < WL else 0
            previous = width(x, max(keel, z - 1))
            thickness = max(2, w - previous + 1)
            bow_end = x in (ROWS[0][0], ROWS[-1][0])
            for dy in range(-w, w + 1):
                if z > keel + 1 and abs(dy) < w - thickness + 1 and not bow_end:
                    continue
                plank = PLANKS[min(len(PLANKS) - 1, (z - keel) // 3)]
                if z >= cap - 1:
                    plank = DARK
                if z == cap - 2 and 17 <= x <= 130:
                    plank = STRIPE
                if x >= 132 and abs(dy) <= 1:
                    plank = IRON if z >= 21 else PLANKS[0]
                hull[x, YC + dy, z] = plank

        # Only one walkable floor. It follows the side shell without sealing a second deck.
        if 19 <= x <= 130:
            z = max(SOLE, keel + 1)
            for dy in range(-width(x, z) + 1, width(x, z)):
                p = (x, YC + dy, z)
                if p not in hull:
                    deck[p] = SOLE_COLORS[(abs(dy) // 2) % len(SOLE_COLORS)]

    # Low, narrow lidded box for papers and hand cargo on the raised bow, outside the oar run.
    for x in range(120, 127):
        for dy in range(-3, 4):
            for z in range(SOLE + 1, SOLE + 7):
                if abs(dy) == 3 or x in (120, 126) or z >= SOLE + 5 - (abs(dy) > 1):
                    deck[x, YC + dy, z] = DARK if z == SOLE + 6 else PLANKS[2]

    for z in range(9, RIG["head_z"] + 1):
        radius = 1 if z < 67 else 0
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if (dx, dy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                    continue
                mast[RIG["x"] + dx, YC + dy, z] = PLANKS[1] if z % 13 == 0 else SOLE_COLORS[3]
    for y in range(2, 59):
        yard[1, y, 2] = DARK if y in (4, 56) else SOLE_COLORS[2]
        if 20 < y < 39:
            yard[2, y, 2] = SOLE_COLORS[3]
    return dict(hull=hull, deck=deck, mast=mast, yard=yard), cells_below

def oar_mounts():
    for side, sign, key in (("P", -1, "port_x"), ("S", 1, "starboard_x")):
        for i, x in enumerate(OARS[key], 1):
            _, _, top = section(x)
            y = YC + .5 + sign * (width(x, SOLE) - .2)
            yield side, sign, i, (x + .5, y, max(OARS["rest_z"], round(top) + 2.0))

def oar_inspection(masks, source):
    scale = OARS["scale"]
    pivot = (5, 24, 46)
    voxels = [tuple(map(int, line.split(",")[:3])) for line in source.read_text(encoding="utf-8").splitlines()
              if line and not line.startswith("#")]
    occupied = set(masks["hull"]) | set(masks["deck"]) | set(masks["mast"])
    misses, collisions, broken_variant = [], [], []
    stations = list(oar_mounts())
    for phase in range(36):
        t = phase * pi / 18
        seen = {"P": set(), "S": set()}
        for side, sign, i, (x, y, z) in stations:
            a = -sign * radians(OARS["stroke_deg"]) * cos(t)
            d = sign * radians(OARS["dip_deg"]) * max(0, -sin(t))
            placed = set()
            for vx, vy, vz in voxels:
                u = (vx - pivot[0]) * scale[0]
                v = sign * (vy - pivot[1]) * scale[1]
                w = (vz - pivot[2]) * scale[2]
                q = v * cos(d) - w * sin(d)
                p = (floor(x + u * cos(a) - q * sin(a)),
                     floor(y + u * sin(a) + q * cos(a)), floor(z + v * sin(d) + w * cos(d)))
                placed.add(p)
                if phase == 9 and side == "P" and i == 1 and (p[0], p[1], p[2] - 4) in occupied:
                    broken_variant.append(p)
            if placed & occupied or placed & seen[side]:
                collisions.append((phase, side, i, len(placed & occupied), len(placed & seen[side])))
            seen[side].update(placed)
            if phase == 9:
                foot_x, foot_y = floor(x), floor(y - sign * 5 * scale[1])
                if ((foot_x, foot_y, SOLE) not in occupied
                        or any((foot_x, foot_y, zz) in occupied for zz in range(SOLE + 1, SOLE + 15))):
                    misses.append((side, i, foot_x, foot_y))
    return {"poses_per_oar": 36, "oars": len(stations), "bad_feet": misses, "collisions": collisions,
            "lowered_oar_foil_intersections": len(broken_variant)}

def connected(hull):
    remaining = set(hull)
    found = 0
    while remaining:
        found += 1
        queue = deque([remaining.pop()])
        while queue:
            x, y, z = queue.popleft()
            for p in ((x-1,y,z), (x+1,y,z), (x,y-1,z), (x,y+1,z), (x,y,z-1), (x,y,z+1)):
                if p in remaining:
                    remaining.remove(p)
                    queue.append(p)
    return found

def closed_air(hull):
    sx = range(9, 140)
    sy = range(YC - 16, YC + 17)
    sz = range(2, 29)
    air = {(x, y, z) for x in sx for y in sy for z in sz} - hull.keys()
    water = deque([(sx.start, sy.start, sz.start)])
    air.remove(water[0])
    while water:
        x, y, z = water.popleft()
        for p in ((x-1,y,z), (x+1,y,z), (x,y-1,z), (x,y+1,z), (x,y,z-1), (x,y,z+1)):
            if p in air:
                air.remove(p)
                water.append(p)
    return len(air)

def sail_texture(path):
    """Store the sewn cloth as a reproducible RGB texture."""
    width, height = 112, 96
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            j, px = divmod(x, width // RIG["seams"])
            dark = (7 if px == 0 else 0) + (8 if y <= 1 or y >= height - 2 else 0)
            shade = (0, -2, 3, -1, 2, -3, 1)[j] - dark + (x + 7 * y) % 3
            raw.extend(c + shade for c in (231, 219, 191))

    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))

    path.write_bytes(b"\x89PNG\r\n\x1a\n"
                     + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def write(out):
    out.mkdir(parents=True, exist_ok=True)
    masks, displacement = vessel()
    for name, cells in masks.items():
        with (out / (name + ".vox.txt")).open("w", encoding="utf-8", newline="\n") as f:
            for (x, y, z), color in sorted(cells.items()):
                f.write(f"{x},{y},{z},{color}\n")
    with (out / "stations.csv").open("w", encoding="utf-8", newline="") as f:
        table = csv.writer(f, lineterminator="\n")
        table.writerow(("x", "half_beam", "keel_z", "sheer_z", "waterline_half_beam"))
        for x, beam, keel, sheer in ROWS:
            table.writerow((x, beam, keel, sheer, width(x, WL) if WL >= keel else 0))
    source = ROOT.parent.parent / "kiara-gozabune-01m" / "design/masks/oars/oar.vox.txt"
    report = {
        "hull_voxels": len(masks["hull"]), "hull_components": connected(masks["hull"]),
        "closed_air_voxels": closed_air(masks["hull"]),
        "mirrored_difference": sum(masks["hull"].get((x, 2 * YC - y, z)) != c for (x, y, z), c in masks["hull"].items()),
        "design_waterline_displacement_t": round(displacement * .001025, 3),
        "oars": oar_inspection(masks, source),
    }
    (out / "geometry.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    sail_texture(out / "sailcloth.png")
    print(json.dumps(report))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "masks")
    write(parser.parse_args().out)
