"""Generate TASK-1411 station lines and voxel masks (0.1 m per voxel)."""
import json
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
PLAN = json.loads((ROOT / "plan.json").read_text(encoding="utf-8-sig"))
SECTIONS = PLAN["sections"]
CENTER = PLAN["centerline"]
FIRST, LAST = SECTIONS[0][0], SECTIONS[-1][0]
DECK = PLAN["deck_floor"]
DEST = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "masks"
DEST.mkdir(parents=True, exist_ok=True)


def dimensions(x):
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        if a[0] <= x <= b[0]:
            f = (x - a[0]) / (b[0] - a[0])
            return [av + (bv - av) * f for av, bv in zip(a[1:], b[1:])]
    raise ValueError(x)


def half_width(x, z):
    if x < FIRST or x > LAST:
        return -1
    bottom, low, mid, top, rail = dimensions(x)
    bottom, rail = round(bottom), round(rail)
    if not bottom <= z <= rail:
        return -1
    bend = bottom + (rail - bottom) * .46
    if z < bend:
        return round(low + (mid - low) * (z - bottom) / (bend - bottom))
    return round(mid + (top - mid) * (z - bend) / (rail - bend))


def color(hex_value):
    r, g, b = (int(hex_value[i:i + 2], 16) for i in (0, 2, 4))
    return round(r * 7 / 255) * 32 + round(g * 7 / 255) * 4 + round(b * 3 / 255)


def neighbor_width(x, z, half):
    if FIRST <= x <= LAST and z > round(dimensions(x)[-1]):
        return half
    return half_width(x, z)


hull, deck, shelter, scull = {}, {}, {}, {}
for x in range(FIRST, LAST + 1):
    bottom, _, _, _, rail = map(round, dimensions(x))
    for z in range(bottom, rail + 1):
        half = half_width(x, z)
        inner_edge = min(half - 1, half_width(x, z - 1), neighbor_width(x - 1, z, half), neighbor_width(x + 1, z, half))
        for dy in range(-half, half + 1):
            if x == FIRST and z >= 15 and abs(dy) <= 4:
                continue  # lower transom at the sculling opening
            if z <= bottom + 1 or abs(dy) >= inner_edge or x in (FIRST, LAST):
                varnish = "615146" if z <= 6 else ("965631", "a2633a", "ac7346")[(z - 7) // 2 % 3]
                hull[x, CENTER + dy, z] = "553e32" if z == rail else varnish
    if 22 <= x <= 91:
        height = max(bottom + 2, DECK)
        half = half_width(x, height) - 1
        for dy in range(-half, half + 1):
            wood = ("a97849", "bd8b57", "ad7d4f", "b98755")[(abs(dy) // 2 + x // 17) % 4]
            deck[x, CENTER + dy, height] = wood
            if x in (23, 37, 47, 65, 80, 89):
                deck[x, CENTER + dy, height - 1] = "75543a"

# Low block above the stern deck carries the thole. Leave the shaft clear above it.
for x in range(20, 23):
    for dy in range(-1, 2):
        for z in range(14, 17):
            hull[x, CENTER + dy, z] = "5f4530"
for z in range(9, 18):
    hull[21, CENTER, z] = "5f4530"
for x in range(22, 24):
    for dy in range(-2, 3):
        deck[x, CENTER + dy, 13] = "815837"

# Removable canopy, with three bent ribs and open ends. Keep the floor route clear.
canopy = PLAN["shelter"]
lo, hi, radius = canopy["from_x"], canopy["to_x"], canopy["half_breadth"]
for x in range(lo, hi + 1):
    for dy in range(-radius, radius + 1):
        z = round(canopy["crown_z"] - (canopy["crown_z"] - canopy["spring_z"]) * (dy / radius) ** 2)
        strip = ("c8aa6e", "b59462", "d3b579")[(x // 3 + abs(dy) // 6) % 3]
        shelter[x, CENTER + dy, z] = "876239" if x in (lo, hi) else strip
        shelter[x, CENTER + dy, z - 1] = "876239" if x in (lo, (lo + hi) // 2, hi) else strip
        if abs(dy) == radius - 1 and x in (lo, (lo + hi) // 2, hi):
            for k in range(DECK + 1, z - 1):
                shelter[x, CENTER + dy, k] = "8e673e"

# Bent loom and flattened blade, in the middle of the transverse stroke.
for x in range(1, 43):
    z = round(2 + (x - 1) * 14 / 27) if x <= 28 else 16 + (x - 28) // 5
    if x <= 11:
        half = 1 if x in (1, 11) else 2
        for y in range(5 - half, 6 + half):
            scull[x, y, z] = "745032" if abs(y - 5) == half else "a3744a"
    scull[x, 5, z] = "875e3b"
    if x < 41:
        scull[x, 5, z + 1] = "9d734e"

for name, mask in (("hull", hull), ("deck", deck), ("shelter", shelter), ("scull", scull)):
    data = "".join(f"{x},{y},{z},{color(mask[x,y,z])}\n" for x, y, z in sorted(mask)).encode()
    (DEST / f"{name}.vox.txt").write_bytes(data)
    print(name, len(mask), sha256(data).hexdigest())

lines = ["station,bottom,flat_half,chime_half,rail_half,rail,width_at_waterline"]
for x, bottom, lo, mid, top, rail in SECTIONS:
    lines.append(f"{x},{bottom},{lo},{mid},{top},{rail},{max(0, 2 * half_width(x, PLAN['design_waterline']))}")
(DEST / "stations.csv").write_bytes(("\n".join(lines) + "\n").encode())
