"""Place the commissioned pearl sampan and its linked parts in Sculpture."""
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
FRAME = "104,48,52"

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
child("assembly", "珠江舢舨")
stamp(HULL, "hull")
link(ASM, "hull", HULL, {"kind":"ship","waterline_z":7})
deck = child("deck", "珠江舢舨 露天底板")
stamp(deck, "deck")
link(ASM, "weather", deck, {"kind":"deck","deck":"weather","level":1,"floor":"23:9,89:9","thick":1})
shelter = child("shelter", "珠江舢舨 弧棚")
stamp(shelter, "shelter")
model(ASM, "shelter", shelter, "47,14,10", "47,14,10", {"deco":1})
scull = child("scull", "珠江舢舨 單人艉櫓", "45,10,30")
stamp(scull, "scull")
for name, xyz in (("pivot","28,5,16"),("blade","1,5,2"),("seat","39,1,7")):
    point(scull, name, xyz)
model(ASM, "yuloh", scull, "21.5,24.5,19", "28,5,16",
      {"kind":"oar","rowers":1,"scull":1,"stroke_deg":20,"render":"pole"})
model(ASM, "anchor", "apex-one-punt-01m-anchor-stone", "82,21,12.5", "5,1,12",
      {"kind":"anchor","hawse":"87,17,16"}, scale=.65, rotate="72,0,0")
for name, at in (("bitt-bow","84,23,9.5"),("bitt-stern","27,19,9.5")):
    model(ASM, name, "pinnacle-tekpai-01m-bitt", at, "0,0,0", {}, scale=.5)
print(call(sub="ropecheck", work=ASM)[-1500:])
