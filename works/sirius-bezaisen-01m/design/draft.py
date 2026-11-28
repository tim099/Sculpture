"""TASK-1410. Generate the stepped lines and ordered masks for a small early Edo bezaisen.

Keep shipbuilding geometry and the reference provenance in plan.json.
The source files are plain voxel masks accepted by Senate stampvox.
"""
from hashlib import sha256
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
PLAN = json.loads((ROOT / "plan.json").read_text(encoding="utf-8-sig"))
SECTIONS = PLAN["sections"]
CENTER = PLAN["centerline"]
HOLD = PLAN["hold_floor"]
DECK = PLAN["weather_floor"]
D = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "masks"
D.mkdir(parents=True, exist_ok=True)

def dimensions(x):
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        if a[0] <= x <= b[0]:
            fraction = (x - a[0]) / (b[0] - a[0])
            return [av + (bv - av) * fraction for av, bv in zip(a[1:], b[1:])]
    raise ValueError(x)

def half_width(x, z):
    bottom, low, mid, top, rail = dimensions(x)
    if z < round(bottom) or z > round(rail):
        return -1
    shoulder = bottom + (rail - bottom) * .49
    if z < shoulder:
        return round(low + (mid - low) * (z - bottom) / (shoulder - bottom))
    return round(mid + (top - mid) * min(1, (z - shoulder) / (rail - shoulder)))

def beam(x, half, level, color, dest, omit=None):
    for dy in range(-half, half + 1):
        if omit is None or not omit(x, dy):
            dest[x, CENTER + dy, level] = color

def planking(x, y):
    return ("#c39763", "#b78a59", "#bf905f", "#c99d6a")[(y // 3 + (x // 39) * 2) % 4]

hull, hold, deck, ladder, mast, yard, rudder = ({} for _ in range(7))
for x in range(10, 219):
    bottom, _, _, _, rail = map(round, dimensions(x))
    for z in range(bottom, rail + 1):
        half = half_width(x, z)
        prior = half_width(x, z - 1)
        prev = half_width(x - 1, z) if x > 10 else -1
        nex = half_width(x + 1, z) if x < 218 else -1
        for dy in range(-half, half + 1):
            exposed = abs(dy) >= min(half - 1, max(prior, 0), max(prev, 0), max(nex, 0))
            if exposed or z <= bottom + 1 or x in (10, 218):
                color = "#3a2c24" if z >= rail - 1 or z in (24, 25) else "#5b3d2d" if z < 14 else "#815635"
                if z in (21, 22, 27):
                    color = "#714930"
                hull[x, CENTER + dy, z] = color
    if 25 <= x <= 186:
        width = half_width(x, HOLD - 2)
        if width >= 4:
            beam(x, width - 1, HOLD - 1, "#905e39", hold)
    if 15 <= x <= 210:
        z = max(DECK - 1, bottom + 2)
        half = half_width(x, z)
        for dy in range(-half + 1, half):
            if 83 <= x <= 102 and abs(dy - 8) <= 4:
                continue
            deck[x, CENTER + dy, z] = planking(x, CENTER + dy)
            if x % 16 in (0, 1):
                deck[x, CENTER + dy, z - 1] = "#785133"

# Stern deck shelter, with the forward entrance open and an overlapping plank roof.
for x in range(35, 62):
    for dy in range(-13, 14):
        if x < 37 or abs(dy) >= 12 or x >= 60 and abs(dy) > 5:
            for z in range(30, 44):
                deck[x, CENTER + dy, z] = "#895431" if z % 3 else "#734429"
        roof = 46 - abs(dy) // 5
        deck[x, CENTER + dy, roof] = "#3d2d24"
        deck[x, CENTER + dy, roof - 1] = "#593928"

# Handholds on the hold ladder sit outside the walking line.
for x in range(84, 103):
    rise = x - 84
    beam(x, 0, 0, "#815635", {})  # keep the ladder off centre for mast clearance
    for y in range(68, 77):
        ladder[x, y, 11 + rise] = "#7e5334"
    for y in (68, 76):
        ladder[x, y, 12 + rise] = "#67432c"

for z in range(21, 151):
    radius = 2.0 - 1.25 * max(0, z - 48) / 103
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if dx * dx + dy * dy <= (radius + .4) ** 2:
                mast[115 + dx, CENTER + dy, z] = "#5a3a25" if dx > 0 else "#936239"
for y in range(5, 104):
    for x, z in ((1, 2), (0, 2), (2, 2), (1, 3)):
        if x == 1 or 11 <= y <= 97:
            yard[x, y, z] = "#835633"
for z in range(1, 37):
    for x in range(5, 8):
        rudder[x, 2, z] = "#5b3d29"
    if z <= 19:
        for x in range(1, 6):
            rudder[x, 2, z] = "#765038"
for x in range(6, 22):
    rudder[x, 2, 35] = "#9d693e"

def palette(hex_value):
    r, g, b = (int(hex_value[i:i+2], 16) for i in (1,3,5))
    return round(r * 7 / 255) * 32 + round(g * 7 / 255) * 4 + round(b * 3 / 255)

for name, mask in zip(("hull","hold","deck","ladder","mast","yard","rudder"),
                      (hull,hold,deck,ladder,mast,yard,rudder)):
    data = "".join(f"{x},{y},{z},{palette(mask[x,y,z])}\n" for x,y,z in sorted(mask)).encode()
    (D / f"{name}.vox.txt").write_bytes(data)
    print(name, len(mask), sha256(data).hexdigest()[:16])

lines = ["x,z,half_width"]
for x in range(10, 219):
    for z in range(4, 40):
        width = half_width(x, z)
        if width >= 0:
            lines.append(f"{x},{z},{width}")
(D / "lines.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
