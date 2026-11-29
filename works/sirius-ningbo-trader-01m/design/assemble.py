"""Place the independently designed TASK-1412 ship and parts."""
from pathlib import Path
from math import atan2, cos, degrees, hypot, radians, sin
import json
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
ROOT = Path(__file__).resolve().parent
WORKS = ROOT.parent.parent
HULL = ROOT.parent.name
ASM = HULL + "-assembly"
FRAME = "256,128,230"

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


PLAN = json.loads((ROOT/"plan.json").read_text(encoding="utf-8-sig"))

def xyz(*p):
    return ",".join(f"{v:.5g}" for v in p)

if "--resume-spars" not in sys.argv:
    call(sub="update", work=HULL, size=FRAME, meters_per_voxel=.1, tags="sub")
    child("assembly", "寧波唐船")
    stamp(HULL, "hull")
    link(ASM,"hull",HULL,{"kind":"ship","waterline_z":PLAN["waterline"]})
    hold=child("hold","寧波唐船 貨艙通板"); stamp(hold,"hold")
    link(ASM,"hold",hold,{"kind":"deck","deck":"hold","level":1,"floor":"50:12,205:12","thick":1})
    deck=child("deck","寧波唐船 露天主甲板"); stamp(deck,"deck")
    link(ASM,"weather",deck,{"kind":"deck","deck":"weather","level":2,"floor":"21:38,239:38","thick":1})
    ladder=child("ladder","寧波唐船 貨艙斜梯"); stamp(ladder,"ladder")
    for name, at in (("foot","89,75,12"),("lo","91,75,12"),("hi","117,75,38"),("head","119,75,38")):
        point(ladder,"cargo-ladder."+name,at)
    link(ASM,"ladder",ladder,{"kind":"ladders","cargo-ladder.decks":"hold,weather"})

    spar=child("spar","寧波唐船 共用上下帆桁","106,7,7"); stamp(spar,"spar")
    batten=child("batten","寧波唐船 共用竹篾","106,7,7"); stamp(batten,"batten")
else:
    spar, batten = HULL+"-spar", HULL+"-batten"
fore_spar=child("fore-spar","寧波唐船 前帆帆桁","106,7,7"); stamp(fore_spar,"spar")
fore_batten=child("fore-batten","寧波唐船 前帆竹篾","106,7,7"); stamp(fore_batten,"batten")
for part, pivot_x in ((spar,77),(batten,77),(fore_spar,28),(fore_batten,28)):
    for name,at in (("leading","28,2,2"),("trailing","77,2,2"),("fore","102,2,2"),("aft","2,2,2"),("pivot",xyz(pivot_x,2,2))):
        point(part,name,at)
for part in (batten, fore_batten):
    point(part, "arm-P", "2,2,2")
    point(part, "arm-S", "102,2,2")

for name,r in PLAN["masts"].items():
    sail=name+"-junk"
    mast=child(name,"寧波唐船 "+{"main":"主桅","fore":"前桅","mizzen":"後桅"}[name]); stamp(mast,name)
    point(mast,"head",xyz(r["x"],64,r["head"]-1))
    point(mast,"heel",xyz(r["x"],64,38))
    link(ASM,name,mast,{"kind":"mast","mast":name})
    pivot="leading" if r["pivot"]==28 else "trailing"
    joint=xyz(r["pivot"],2,2)
    x=r["x"]; y=61.5 if name=="main" else 62
    mt={"kind":"yard","mast":name,"sail":sail,"pivot_anchor":pivot,"turn_axis":"z","rotate_z_deg":0}
    for k,j,z,scale,theta in (("upper","course",r["top"],r["top_scale"],r["lean"]),("lower","lower",r["foot"],r["foot_scale"],0)):
        model(mast,k,fore_spar if name=="fore" else spar,xyz(x,y,z),joint,{**mt,"yard":j,"length_ft":round(32.8*scale,3),"diameter_in":4.5},scale=xyz(scale,1,1),rotate=xyz(0,theta,0))
    a=radians(r["lean"])
    for k in range(1,r["battens"]+1):
        t=k/(r["battens"]+1)
        vx=(1-t)*r["top_scale"]*cos(a)+t*r["foot_scale"]
        vz=-(1-t)*r["top_scale"]*sin(a)
        z=(1-t)*r["top"]+t*r["foot"]
        model(mast,f"batten-{k:02d}",fore_batten if name=="fore" else batten,xyz(x,y,z),joint,{**mt,"yard":"batten","batten":k},scale=xyz(hypot(vx,vz)*1.02,1,1),rotate=xyz(0,-degrees(atan2(vz,vx)),0))
    u,l=f"model:{name}/upper",f"model:{name}/lower"
    call(sub="sail",work=ASM,name=sail,corners=f"{u}/fore|{u}/aft|{l}/aft|{l}/fore",corner_names="head|peak|clew|tack",bind="0,2",color="#dcc496",res=24,fullness=1.05)
    call(sub="meta",work=ASM,part="sail",name=sail,meta={"kind":"sail","mast":name,"sail":"course","set":r["level"],"battens":r["battens"]})
    # Both shrouds are deck-belled, as in the painting. No European mast tops.
    for side, dy in (("p",-1),("s",1)):
        sh=f"{name}-stay-{side}"
        point(ASM,sh,xyz(x-18,64+dy*(18 if name=="fore" else 25),38))
        call(sub="rope",work=ASM,name=sh,**{"from":f"{name}/head","to":sh},thickness=.38,slack=1.007,color="#544437",group="standing")
    sheet=f"{name}-sheet"
    point(ASM,sheet,xyz(max(36,x-48),78,38))
    call(sub="rope",work=ASM,name=sheet,**{"from":f"sail:{sail}/clew","to":sheet},thickness=.34,slack=1.045,color="#635142",group="running/sheets")
    call(sub="meta",work=ASM,part="rope",name=sheet,meta={"kind":"sheet","sail":sail})

model(ASM,"rudder","kaguya-shachuan-01m-rudder","24,64,45","34,96,46",{"kind":"rudder","hinge_x":24,"hinge_y":64,"hinge_z":45,"axis_x":0,"axis_y":0,"axis_z":1,"turn_axis":"hinge","max_deg":35,"spin":"rudder","spin_k":35,"spin_min":-35,"spin_max":35,"spin_lag":.3},scale=.85)
model(ASM,"anchor","apex-one-punt-01m-anchor-stone","207,70,42.9","5,1,12",{"kind":"anchor","hawse":"217,86,45"},scale=1,rotate="72,0,0")
for name,at in (("bitt-bow","202,65,38"),("bitt-stern","48,78,38")):
    model(ASM,name,"pinnacle-tekpai-01m-bitt",at,"0,0,0",{},scale=1)
model(ASM,"cargo-hatch","kaguya-shachuan-01m-grating-main","126,55,38","0,0,0",{"kind":"grating","id":"grating-1"},scale=.7)
point(ASM,"streamer-low","165,64,192")
call(sub="sail",work=ASM,name="blue-streamer",corners="main/head|127,64,190|129,64,185|streamer-low",corner_names="head|fly|tail|hoist",free="fly,tail",bind=3,color="#315b88",res=14,fullness=1.06)
call(sub="meta",work=ASM,part="sail",name="blue-streamer",meta={"kind":"flag","flag":"pennant","mast":"main"})
call(sub="wind",work=ASM,wind="-4.5,-2,0")
print(call(sub="ropecheck",work=ASM)[-1800:])
