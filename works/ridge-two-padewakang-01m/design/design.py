"""TASK-1557 Padewakang. 出處：ridge-two-lancang-01m/design/design.py（落格、甲板及驗證）。
+X forward, 0.1 m voxels, offsets about y=70, final center y=80.
"""
import json, hashlib, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
# x, keel bottom, maximum half-beam, top edge. Design interpolation, metres/voxel = 0.1.
stations=[[30,45,1,64],[39,29,8,60],[47,19,14,57],[55,10,20,55],
 [69,5,25,53],[89,1,29,51],[108,0,32,48],[137,0,34,46],[176,0,34,46],
 [205,1,32,46],[224,4,28,47],[245,10,21,48],[262,19,13,51],[278,34,5,54],[287,44,1,59]]
parts={}; w=310; height=240
def new(k,shape=(w,141,76)):
    parts[k]=np.zeros(shape,dtype=np.uint8)
    return parts[k]
H=new('hull'); A=new('main'); B=new('hold'); L=new('ladder'); O=H.astype(bool)
def section(x):
    return [round(np.interp(x,*[np.array(stations)[:,v] for v in (0,k)])) for k in [1,2,3]]
for x in range(30,288):
    low,beam,top=section(x)
    for z in range(low,top+1):
        # Broad floors for shallow coastal waters.
        t=min(1,max(0,(z-low-1)/max(1,24-low)))
        f=np.interp(t,[0,.10,.25,.50,.78,1],[.07,.46,.75,.93,1,1])
        if x<55:f=max(.28,f)
        if x>=265:f=max(.42,f)
        width=min(beam,round(f*beam))
        O[x,70-width:71+width,z]=True
skin=O & ~nd.binary_erosion(O,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
for x,y,z in zip(*np.where(skin)):
    top=section(x)[2]
    c=68 if z<11 else [104,136,104,140][z//4%4]
    if z in (21,22,34,35) or z>top-3:c=68
    if z in (23,33,36,top-2,top-6):c=213
    if top-6<z<top-2:c=208 if (x+z)%12<9 else 68
    if x<88 and z>39:
        dist=abs((x-33)%14-7)+abs(z-46)
        c=213 if dist in (2,6) else 208 if dist<6 else 68
    if x>274:c=213 if z%6==0 else 68
    H[x,y,z]=c
# Stepped sheer at the ends, light teak deck. Twin hatch openings: ladder and grating.
def deck(x):return 38+max(0,(x-226)//10)
for x in range(30,288):
    for y in range(35,106):
        z=deck(x)-1
        if O[x,y,z] and not H[x,y,z]:
            if not(119<=x<=141 and 65<=y<=75 or 153<=x<=171 and 64<=y<=76):
                A[x,y,z]=140 if (y-70)%4==0 else 177
        if 60<=x<=240 and O[x,y,10] and not H[x,y,10]: B[x,y,10]=136 if (y-70)%3 else 104
for x in range(236,290,10):
    z=deck(x)-2
    for y in range(35,106):
        if A[x,y,z+1] and not H[x,y,z]:A[x,y,z]=104
for x in (118,142,151,173):
    A[x,62:79,38]=68
A[142,65:76,38]=0; A[118,65:76,38]=0
for y in [63,77]:
    A[118:143,y,38]=104
# Ladder foot (122,80,11), head (143,80,38)
for i in range(1,9):
    x=123+2*i; z=10+3*i
    L[x:x+2,66:75,z]=177
    for y in [66,74]:L[x-1:x+1,y,max(11,z-3):z+1]=104
L[140:142,66:75,37]=177
for y in [66,74]:L[139:142,y,35:38]=104
# Axial deck beams, decorative strakes under the sheer line.
for x in [97,117,144,151,173,191,207]:
    for y in range(41,100):
        if O[x,y,36] and not H[x,y,36]:A[x,y,36]=104
for x in range(31,287):
    _,b,h=section(x)
    for sign in [-1,1]:
        y=70+sign*(b+1)
        if O[x,70+sign*b,h-2]:H[x,y,h-2]=213 if x%9 else 208
# Trim rail steps, carve stern chevrons.
for x in range(31,287):
    for z in range(min(section(x-1)[2],section(x+1)[2])+1,section(x)[2]+1):
        ys=np.where(O[x,:,z])[0]
        if len(ys)>6:H[x,ys[0]+2:ys[-1]-1,z]=0
# Limber slots in the floorboards over the shallow keel void.
B[173:178,68:73,10]=0
# Twin transverse rudder beams, sprung rails and striped end plates.
for v in [-1,1]:
    for j in range(17,30):
        H[57:61,70+v*j,43:46]=68
        H[57:61,70+v*j,51:53]=140
    H[57:61,70+v*29,43:54]=213
    for x in range(47,104):
        _,r,h=section(x)
        H[x,70+v*r,h:h+3]=213 if x%7==0 else 68
# Open-sided thatch gable above the freight hatch, clear of both gangways.
for x in [149,179]:
    for y in [55,84]: A[x:x+2,y:y+2,38:57]=104
for j in range(-16,17):
    z=63-abs(j)//2
    for x in range(146,184):
        A[x,70+j,z:z+2]=68 if x in (148,164,181) else 140 if j%3 else 177
A[146:184,69:72,64:66]=104
for v in [-1,1]:
    for x in range(60,95,8):
        A[x,70+v*15,38:48]=104
    A[60:93,70+v*15,47:49]=213
A[H>0]=0
for m,x,head,r in [('main',207,201,3.1),('mizzen',93,149,2.5)]:
    M=new('mast-'+m,(w,141,height))
    for z in range(38,head+1):
        for i in range(-3,4):
            for j in range(-3,4):
                if i*i+j*j <= (r-(z-38)*.009)**2:
                    M[x+i,70+j,z]=68 if z%24<2 else 104
# Square-stock rudder and long steering arm hinged at the inclined stern.
R=new('rudder')
for z in range(8,50):
    x=round(60+.23*z)
    R[x-2:x+1,69:72,z]=68
    if z<36:R[x-12:x-1,69:72,z]=104 if z%9 else 68
R[71:99,69:72,48:50]=140
R[69:73,69:72,47:50]=68
R[95:99,69:72,48:50]=213
# Keep the open thatch cover separate from the watertight shell.
roof=new('awning')
roof[146:184,54:87,39:]=A[146:184,54:87,39:]
A[roof>0]=0
for k,g in parts.items():
    parts[k]=np.pad(g,((0,0),(10,10),(0,0)))
H,L=parts['hull'],parts['ladder']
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
    mask=sum((p[:,:,:76]>0).astype(int) for k,p in parts.items() if k not in ('rudder','awning'))
    print('overlap',np.count_nonzero(mask>1),'at',np.argwhere(mask>1)[:5])
    assert not np.any(mask>1) and metrics(H)['components']==1 and not metrics(H)['voids'] and not metrics(H)['mirror']
    fixed=np.zeros((w,161,height),np.uint8)
    for k,v in parts.items():
        if k not in ('rudder','awning'):fixed[:,:,:v.shape[2]] |= v
    report['fixed']=metrics(fixed);print(report['fixed'],np.argwhere(nd.binary_fill_holes(fixed>0)^(fixed>0))[:6])
    assert report['fixed']==dict(count=sum(q['count'] for k,q in report['parts'].items() if k not in ('rudder','awning')),mirror=0,voids=0,components=1)
    sample=H.copy();x,y,z=np.argwhere(H>0)[0];sample[x,y,z]=0;sample[0,0,0]=1;sample[30,80,55]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
