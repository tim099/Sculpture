"""Assemble the commissioned kohaya through the Sculpture CLI."""
from pathlib import Path
import json
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from draft import PLAN, RIG, OARS, SOLE, WL, YC, oar_mounts

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
ROOT = Path(__file__).resolve().parent
WORKS = ROOT.parent.parent
HULL = ROOT.parent.name
ASM = HULL + "-assembly"

def xyz(values):
    return ",".join(str(v) for v in values)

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
    call(sub="anchor", work=work, name=name, at=xyz(at))

def child(name, title, size=PLAN["frame"]):
    work = HULL + "-" + name
    if not (WORKS / work / "work.json").exists():
        args = dict(sub="create", work=work, size=xyz(size), title=title, parent_work=HULL)
        if name != "assembly":
            args["tags"] = "sub"
        call(**args)
    call(sub="update", work=work, meters_per_voxel=.1)
    return work

def stamp(work, name):
    path = ROOT / "masks" / (name + ".vox.txt")
    with path.open() as f:
        count = sum(1 for _ in f)
    result = call("stampvox", work=work, voxels=path, at="0,0,0", expect_pixels=count, share=0)
    placed = re.search(r"placed\s*=\s*([\d,]+)", result)
    if not placed or int(placed[1].replace(",", "")) != count:
        raise RuntimeError(result)
    print("stamp", work, count)

def link(name, source, meta):
    call(sub="link", work=ASM, name=name, source_work=source, at="0,0,0", meta=meta)

def model(work, name, source, at, pivot, meta, scale=1, rotate="0,0,0", **kwargs):
    call(sub="model", work=work, name=name, source_work=source, at=xyz(at), pivot=xyz(pivot),
         scale=scale, rotate=rotate, meta=meta, **kwargs)

def build():
    call(sub="update", work=HULL, size=xyz(PLAN["frame"]), meters_per_voxel=.1, tags="sub")
    child("assembly", "瀨戶內小早")
    stamp(HULL, "hull")
    link("hull", HULL, {"kind":"ship", "waterline_z":WL})
    deck = child("deck", "瀨戶內小早 底板及前艙箱")
    stamp(deck, "deck")
    link("weather", deck, {"kind":"deck", "deck":"weather", "level":1,
                           "name":"露天底板", "floor":f"19:{SOLE+1},130:{SOLE+1}", "thick":1})

    mast = child("mast", "瀨戶內小早 單帆柱")
    stamp(mast, "mast")
    point(mast, "head", (RIG["x"], YC, RIG["head_z"] - 1))
    point(mast, "heel", (RIG["x"], YC, 9))
    link("main", mast, {"kind":"mast", "mast":"main"})
    yard = child("yard", "瀨戶內小早 方帆桁", (4, 62, 6))
    stamp(yard, "yard")
    half = RIG["width_cells"] // 2
    for name, pos in (("pivot", 30), ("arm-P", 2), ("arm-S", 58),
                      ("ear-p", 30 - half), ("ear-s", 30 + half)):
        point(yard, name, (1, pos, 2))
    model(mast, "yard", yard, (RIG["x"], YC + .5, RIG["yard_z"]), (1, 30, 2),
          {"kind":"yard", "mast":"main", "yard":"course", "sail":"main-course",
           "pivot_anchor":"pivot", "turn_axis":"z", "length_ft":18.7, "diameter_in":4.0})
    clew_p = xyz((RIG["x"] - 2, YC - half + .5, RIG["clew_z"]))
    clew_s = xyz((RIG["x"] - 2, YC + half + .5, RIG["clew_z"]))
    call(sub="sail", work=ASM, name="main-course",
         corners=f"model:main/yard/ear-p|model:main/yard/ear-s|{clew_s}|{clew_p}",
         corner_names="head-p|head-s|clew-s|clew-p", bind=0, free="clew-s,clew-p",
         color="#ffffff", texture=ROOT / "masks/sailcloth.png", res=20, fullness=1.09)
    call(sub="meta", work=ASM, part="sail", name="main-course",
         meta={"kind":"sail", "mast":"main", "sail":"course", "set":1})

    for name, at in {"forestay":(126,YC+5,SOLE), "backstay":(23,YC,SOLE),
                     "shroud-p":(65,YC-15,17), "shroud-s":(65,YC+15,17),
                     "sheet-p":(51,YC-9,SOLE), "sheet-s":(51,YC+9,SOLE)}.items():
        point(ASM, name, at)
        sheet = name.startswith("sheet")
        start = f"sail:main-course/clew-{name[-1]}" if sheet else "main/head"
        call(sub="rope", work=ASM, name=name, **{"from":start,"to":name},
             group="running/sheets" if sheet else "standing",
             thickness=.24 if sheet else .34, slack=1.04 if sheet else 1.005, color="#654c36")
        if sheet:
            call(sub="meta", work=ASM, part="rope", name=name,
                 meta={"kind":"sheet", "sail":"main-course"})

    # Existing Japanese long scull, mirrored around its named pivot for port use.
    for side, _, i, at in oar_mounts():
        model(ASM, f"ro-{side}{i:02d}", OARS["source"], at, (5, 24, 46),
              {"kind":"oar", "rowers":1, "side":side,
               "stroke_deg":OARS["stroke_deg"], "dip_deg":OARS["dip_deg"]},
              scale=xyz(OARS["scale"]), **({"mirror":"y"} if side == "P" else {}))
    print("oars", len(list(oar_mounts())))

    model(ASM, "rudder", "sirius-bezaisen-01m-rudder", (12,YC+.5,21), (6,2,35),
          {"kind":"rudder","hinge_x":12,"hinge_y":YC+.5,"hinge_z":21,
           "axis_x":0,"axis_y":0,"axis_z":1,"turn_axis":"hinge","max_deg":35,
           "spin":"rudder","spin_k":35,"spin_min":-35,"spin_max":35,"spin_lag":.3}, scale=.57)
    model(ASM, "anchor", "apex-one-punt-01m-anchor-stone", (108,YC+.5,17.8), (5,1,12),
          {"kind":"anchor", "hawse":xyz((124,YC+7,20))}, scale=.60, rotate="72,0,0")
    for name, at in (("bitt-bow",(130,YC,15)), ("bitt-stern",(22,YC-2,15))):
        model(ASM, name, "pinnacle-tekpai-01m-bitt", at, (0,0,0), {}, scale=.5)
    call(sub="wind", work=ASM, wind="-4.5,-2,0")
    print(call(sub="ropecheck", work=ASM)[-1600:])

if __name__ == "__main__":
    build()
