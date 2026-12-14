"""TASK-1573 Djerba, game design. Adapted from ridge-two-badan-01m/design/design.py."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
w=270; height=230
parts={}
def new(k,shape=(w,111,64)):
    parts[k]=np.zeros(shape,dtype=np.uint8)
    return parts[k]
# x, keel bottom, maximum half-beam, sheer. +X bow, z=10 water.
stations=[[35,37,0,49],[39,30,1,46],[45,19,3,42],[52,9,6,39],[58,3,9,38],
          [68,1,14,35],[82,0,19,33],[95,0,21,32],[126,0,21,32],
          [141,0,19,32],[154,1,15,32],[165,4,10,33],[175,12,6,34],
          [185,24,2,36],[192,31,1,39],[195,35,0,40]]
def section(x):
    return [round(np.interp(x,*[np.array(stations)[:,v] for v in (0,k)])) for k in [1,2,3]]
H=new('hull'); A=new('main'); B=new('hold'); L=new('ladder'); O=H.astype(bool)
for x in range(35,196):
    low,beam,top=section(x)
    for z in range(low,top+1):
        f=np.interp((z-low)/max(1,10-low),[0,.09,.25,.6,1],[.1,.38,.68,.91,1])
        width=round(beam*f)
        O[x,55-width:56+width,z]=True
skin=O & ~nd.binary_erosion(O,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
for x,y,z in zip(*np.where(skin)):
    h=section(x)[2]
    c=68 if z<9 else [104,140,136][z//3%3]
    if z in (10,11,24):c=254
    if z>=h-5:c=[14,14,254,254,42,14][z-h+5]
    if 65<x<157 and h-5<=z<h and (abs(x%10-5)+abs(z-h+3))==2:c=244
    if x<43 or x>185:c=68 if z%5 else 213
    H[x,y,z]=c
# Trim transverse lips left by the stepped rail.
for x in range(36,195):
    for z in range(min(section(x-1)[2],section(x+1)[2])+1,section(x)[2]+1):
        ys=np.where(O[x,:,z])[0]
        if len(ys)>4:H[x,ys[0]+2:ys[-1]-1,z]=0
# Aft fin with a contrasting chevron, projecting beakhead and keel strip.
for z in range(38,48):
    for x in range(35-(z-37)//3,37):
        H[x,55,z]=213 if (x+z)%5==0 else 14
H[191:196,55,38:40]=213
for x in range(45,186):
    for y in range(34,77):
        if O[x,y,24] and not H[x,y,24] and not (94<=x<=111 and 50<=y<=60 or 115<=x<=127 and 51<=y<=59):
            A[x,y,24]=177 if y%5 else 140
        if 68<=x<=157 and O[x,y,6] and not H[x,y,6]:
            B[x,y,6]=104 if (y-55)%4 else 136
for y in (49,61):A[94:112,y,25]=104
for i in range(1,7):
    x=99+2*i;z=6+i*3
    L[x:min(x+2,112),51:60,z]=177
    for y in [51,59]:L[x-1:x+1,y,z-2:z+1]=104
# One slightly forward-raked mast, alternating dark bindings.
M=new('mast-main',(w,111,height))
for z in range(25,154):
    x=136+round((z-25)*.055)
    for i in range(-2,3):
        for j in range(-2,3):
            if i*i+j*j <= (2.15-(z-25)*.007)**2:M[x+i,55+j,z]=68 if z%21<2 else 104
# Steering arm turns through the stationary stern bearing.
R=new('rudder')
for z in range(3,35):
    x=round(54-.57*z)
    R[x-1:x+1,54:57,z]=68
    if z<25:R[x-10:x-1,55,z]=104 if z%8 else 213
R[34:76,54:57,33:35]=140
R[71:76,54:57,33:35]=213
R[H>0]=0

# A removable striped shelter over the aft working area. Avoid the tiller at y=55.
C=new('awning')
for x in (65,80):
    for y in (46,64):
        assert A[x,y,24]
        C[x,y,25:45]=104
    C[x,46:65,44]=104
for y in range(45,66):
    z=45+(10-abs(y-55))//4
    for x in range(63,83):
        C[x,y,z-1:z+1]=254 if (x-63)//4%2==0 else 46
        if y in (45,65):C[x,y,42:45]=14 if x%4 else 244
def metrics(v):
    o=v!=0
    return dict(count=int(o.sum()),mirror=int((v!=v[:,::-1,:]).sum()),voids=int((nd.binary_fill_holes(o)^o).sum()),components=nd.label(o)[1])
def diff(a,b):
    return [int(np.sum((a>0)&(b==0))),int(np.sum((a==0)&(b>0))),int(np.sum((a>0)&(b>0)&(a!=b)))]
def run():
    report={'stations':stations,'parts':{}}
    for name,a in parts.items():
        data=D/(name+'.txt'); pts=np.array(np.nonzero(a)).T
        np.savetxt(data,np.c_[pts,a[tuple(pts.T)]],fmt='%d',delimiter=',')
        q=metrics(a);q['sha']=hashlib.sha256(data.read_bytes()).hexdigest()
        if len(sys.argv)>1:
            b=np.zeros_like(a)
            x,y,z,c=np.loadtxt(Path(sys.argv[1])/(name+'.txt'),delimiter=',',dtype=int,encoding='utf8').T
            b[x,y,z]=c
            if name=="main" and "# link ladder " in (Path(sys.argv[1])/"main.txt").read_text(encoding="utf8"):
                assert np.array_equal(b[L>0],L[L>0])
                b[L>0]=0
            q['delta']=diff(a,b);assert not any(q['delta'])
        report['parts'][name]=q;print(name,*list(q.values())[:4])
    mask=sum((p[:,:,:64]>0).astype(int) for p in parts.values())
    print('overlap',np.count_nonzero(mask>1),'at',np.argwhere(mask>1)[:5])
    assert not np.any(mask>1) and metrics(H)['components']==1 and not metrics(H)['voids'] and not metrics(H)['mirror']
    fixed=np.zeros((w,111,height),np.uint8)
    for k,v in parts.items():
        if k not in ('rudder','awning'):fixed[:,:,:v.shape[2]] |= v
    report['fixed']=metrics(fixed)
    print(report['fixed'])
    assert report['fixed']==dict(count=sum(v["count"] for k,v in report["parts"].items() if k not in ("rudder","awning")),mirror=0,voids=0,components=1)
    sample=H.copy();x,y,z=np.argwhere(H>0)[0];sample[x,y,z]=0;sample[0,0,0]=1;sample[35,55,40]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
