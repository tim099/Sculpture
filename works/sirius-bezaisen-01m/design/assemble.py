"""Place the TASK-1410 design in Sculpture using the standard work/stamp/anchor commands.

The work IDs are fixed to the single commissioned task. Existing masks are
verified by tools such as export; do not restamp over populated work on restart.
"""
from pathlib import Path
import json
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
ROOT = Path(__file__).resolve().parent
WORKS = ROOT.parent.parent
HULL = ROOT.parent.name
ASM = HULL + "-assembly"
FRAME = "224,128,170"

def call(op="work", **args):
    command = ["senate", "cmd", "sculpture", "--arg", "op=" + op, "--arg", "persona=Sirius"]
    for key, value in args.items():
        if isinstance(value, dict):
            value = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        command.extend(["--arg", f"{key}={value}"])
    run = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         encoding="utf-8", errors="replace")
    if run.returncode:
        raise RuntimeError(f"{args}: {run.stdout}")
    return run.stdout

def point(work, name, at):
    call(sub="anchor", work=work, name=name, at=at)

def child(name, title, size=FRAME):
    work = HULL + "-" + name
    if not (WORKS / work / "work.json").exists():
        args = dict(sub="create", work=work, size=size, title=title, parent_work=HULL)
        if name != "assembly":
            args["tags"] = "sub"
        call(**args)
    call(sub="update", work=work, meters_per_voxel=.1)
    print("works", work)
    return work

def stamp(work, name):
    path = ROOT / "masks" / (name + ".vox.txt")
    count = sum(1 for _ in path.open())
    result = call("stampvox", work=work, voxels=path, at="0,0,0", expect_pixels=count, share=0)
    placed = re.search(r"placed\s*=\s*([\d,]+)", result)
    if not placed or int(placed[1].replace(",", "")) != count:
        raise RuntimeError(result)
    print("stamp", work, count)

def link(work, name, source, meta):
    call(sub="link", work=work, name=name, source_work=source, at="0,0,0", meta=meta)

def model(work, name, source, at, pivot, meta, scale=1, rotate="0,0,0"):
    call(sub="model", work=work, name=name, source_work=source, at=at, pivot=pivot,
         scale=scale, rotate=rotate, meta=meta)

call(sub="update", work=HULL, size=FRAME, meters_per_voxel=.1, tags="sub")
child("assembly", "弁才船")
stamp(HULL, "hull")
link(ASM, "hull", HULL, {"kind":"ship","waterline_z":16})
print("hull connected")
hold = child("hold","弁才船 貨艙甲板")
stamp(hold, "hold")
link(ASM, "hold", hold, {"kind":"deck","deck":"hold","level":1,"floor":"45:12,171:12","thick":1})
deck = child("deck","弁才船 露天甲板與艉艙")
stamp(deck, "deck")
link(ASM, "weather", deck, {"kind":"deck","deck":"weather","level":2,"floor":"22:30,204:30","thick":2})
ladder = child("ladder","弁才船 貨艙梯")
stamp(ladder, "ladder")
for label, xyz in (("foot","82,72,12"),("lo","84,72,12"),("hi","102,72,30"),("head","104,72,30")):
    point(ladder, f"hold-ladder.{label}", xyz)
link(ASM, "ladder", ladder, {"kind":"ladders","hold-ladder.decks":"hold,weather"})
print("decks connected")
mast = child("mast","弁才船 帆柱")
stamp(mast, "mast")
for name, xyz in (("head","115,64,149"),("heel","115,64,24")):
    point(mast, name, xyz)
link(ASM, "main", mast, {"kind":"mast","mast":"main"})
yard = child("yard","弁才船 大方帆帆桁","4,110,6")
stamp(yard, "yard")
for name, xyz in (("pivot","1,54,2"),("ear-p","1,8,2"),("ear-s","1,100,2")):
    point(yard, name, xyz)
model(mast,"yard",yard,"114,64,146","1,54,2",
      {"kind":"yard","mast":"main","yard":"main","sail":"course","pivot_anchor":"pivot",
       "turn_axis":"z","length_ft":32.48,"diameter_in":11.8})
call(sub="sail", work=ASM, name="main-course",
     corners="model:main/yard/ear-p|model:main/yard/ear-s|112.5,111.5,53.5|112.5,16.5,53.5",
     corner_names="head-p|head-s|clew-s|clew-p", bind=0, free="clew-s,clew-p",
     color="#f1e3c4", res=24, fullness=1.03,
     note="Single woven square sail.")
call(sub="meta", work=ASM, part="sail", name="main-course", meta={"kind":"sail","mast":"main","sail":"course","set":1})
# Standing stays and the two sheets are attached to persistent anchor names.
for name, at in {
    "stay-bow":"194,64,31", "stay-stern":"69,64,30", "side-p":"83,42,30",
    "side-s":"83,86,30", "side-forward-p":"93,40,30", "side-forward-s":"93,88,30",
    "sheet-p":"72,44,30", "sheet-s":"72,84,30"
}.items():
    point(ASM, name, at)
for name, start, end in (
    ("forestay","stay-bow","main/head"), ("backstay","stay-stern","main/head"),
    ("shroud-p","side-p","main/head"), ("shroud-s","side-s","main/head"),
    ("shroud-forward-p","side-forward-p","main/head"), ("shroud-forward-s","side-forward-s","main/head"),
    ("sheet-p","sail:main-course/clew-p","sheet-p"), ("sheet-s","sail:main-course/clew-s","sheet-s"),
):
    call(sub="rope", work=ASM, name=name, **{"from":start,"to":end},
         group="running/sheets" if name.startswith("sheet") else "standing",
         slack=1.03 if name.startswith("sheet") else 1.005, color="#574738", thickness=.28)
print("standing rig and main sail")
rudder = child("rudder","弁才船 艉舵","24,6,40")
stamp(rudder, "rudder")
point(rudder,"stock-top","6,2,35")
model(ASM,"rudder",rudder,"16,64,38","6,2,35",
      {"kind":"rudder","hinge_x":16,"hinge_y":64,"hinge_z":38,"axis_x":0,"axis_y":0,
       "axis_z":1,"max_deg":35,"turn_axis":"hinge","spin":"rudder","spin_k":35,"spin_min":-35,
       "spin_max":35,"spin_lag":.3})
model(ASM,"anchor","apex-one-punt-01m-anchor-stone","172,80,41","5,1,12",
      {"kind":"anchor","hawse":"178,82,34"}, scale=1.5, rotate="75,0,0")
for name, at in (("bitt-bow","186,65,30"),("bitt-stern","27,64,30")):
    model(ASM,name,"pinnacle-tekpai-01m-bitt",at,"0,0,0",{},scale=1)
call(sub="wind",work=ASM,wind="-6,-2,0")
print(call(sub="ropecheck", work=ASM)[-1100:])
