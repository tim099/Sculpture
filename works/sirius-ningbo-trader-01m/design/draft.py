"""TASK-1412 station offsets to voxel masks, 0.1 m per cell."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "plan.json").read_text(encoding="utf-8-sig"))
SECTIONS = P["sections"]
LEFT, RIGHT = SECTIONS[0][0], SECTIONS[-1][0]
CY = P["center"]
HOLD, DECK = P["hold"], P["deck"]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "masks"
OUT.mkdir(parents=True, exist_ok=True)


def station(x):
    for a,b in zip(SECTIONS, SECTIONS[1:]):
        if a[0] <= x <= b[0]:
            t = (x-a[0])/(b[0]-a[0]); return [u+(v-u)*t for u,v in zip(a[1:],b[1:])]
    raise ValueError(x)


def width(x,z, above=-1):
    if x < LEFT or x > RIGHT: return -1
    low, sole, bend, rail, high = station(x)
    low,high = round(low),round(high)
    if z < low: return -1
    if z > high: return above
    knuckle = low + .43*(high-low)
    if z <= knuckle: return round(sole+(bend-sole)*(z-low)/(knuckle-low))
    return round(bend+(rail-bend)*(z-knuckle)/(high-knuckle))


def paint(z, rail, x, dy, w):
    if z >= rail-1: return "9e3632"
    if z < 25: return "e3d8c6" if z >= 9 else "c3bca9"
    if z in (25,26): return "a3a29b"
    if z in (27,28): return "513728"
    px = (x-8) % 19-9
    pz = z-(rail-6 if x < 62 else 35)
    if abs(dy)>=w and abs(px)+abs(pz)<=3:
        return "a74a40" if px==0 and pz==0 else "f4ead1"
    if x < 34 and z > rail-9: return "a8784c" if (x+z)%5>1 else "cbb589"
    return "282728" if z%6 else "3f3330"


parts = {name:{} for name in ("hull","hold","deck","ladder","spar","batten",*P["masts"])}
hull,hold,deck,ladder = (parts[n] for n in ("hull","hold","deck","ladder"))
for x in range(LEFT,RIGHT+1):
    base,_,_,_,rail = map(round,station(x))
    for z in range(base,rail+1):
        w=width(x,z)
        inner=min(w-1,max(width(x,z-1),0),max(width(x-1,z,w),0),max(width(x+1,z,w),0))
        for dy in range(-w,w+1):
            if z <= base+1 or abs(dy)>=inner or x in (LEFT,RIGHT):
                hull[x,CY+dy,z]=paint(z,rail,x,dy,w)
    if 50 <= x <= 205:
        for dy in range(-width(x,HOLD-1)+1,width(x,HOLD-1)):
            hold[x,CY+dy,HOLD-1]="89623e" if (x//11+abs(dy)//3)%3 else "986d43"
    if LEFT+1 <= x <= RIGHT-1:
        for dy in range(-width(x,DECK-1)+1,width(x,DECK-1)):
            if 92 <= x <= 116 and 8 <= dy <= 16: continue
            deck[x,CY+dy,DECK-1]=("bd935e","ad8252","c69e69")[(x//29+abs(dy)//3)%3]

# The hold steps rise toward the bow, clear of the mainmast and the cargo cover.
for x in range(91,118):
    z=11+x-91
    for y in range(CY+8,CY+17):
        ladder[x,y,z]="9c7145"
        if y in (CY+8,CY+16): ladder[x,y,z+1]="754e36"

for name, r in P["masts"].items():
    x=r["x"]
    for z in range(max(HOLD-1, round(station(x)[0])+1),r["head"]+1):
        side=2 if name=="main" and z<140 else 1
        for dx in range(-side,side+1):
            for dy in range(-side,side+1):
                if dx*dx+dy*dy <= side*side+1:
                    parts[name][x+dx,CY+dy,z]="903b2c" if z>r["top"]+2 else ("bd9060" if z%13<2 else "614229")

# Both sets of spars share a stock; the masts take either pivot for an asymmetric sail.
for x in range(1,104):
    parts["spar"][x,2,2]="866344"
    parts["batten"][x,2,2]="7d8c5b" if x%10 else "53563b"
    if x in range(22,83): parts["spar"][x,2,3]="775637"


def index(rgb):
    r,g,b=[int(rgb[i:i+2],16) for i in (0,2,4)]
    return round(r*7/255)*32+round(g*7/255)*4+round(b*3/255)


for name,mask in parts.items():
    body="".join(f"{x},{y},{z},{index(mask[x,y,z])}\n" for x,y,z in sorted(mask)).encode()
    (OUT/f"{name}.vox.txt").write_bytes(body)
    print(name,len(mask),sha256(body).hexdigest()[:16])
lines = ["x,bottom,sole_half,chime_half,rail_half,rail,waterline_half"]
lines.extend(",".join(map(str,(*row,width(row[0],P['waterline'])))) for row in SECTIONS)
(OUT/"stations.csv").write_bytes(("\n".join(lines)+"\n").encode())
