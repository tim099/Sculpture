"""TASK-1556 Kora-kora. 出處：ridge-two-lancang-01m/design/design.py（甲板、梯子、桅與驗證）。
0.1 m grid. Bow +X. Lines drawn about y=70, final beam centered at y=110.
"""
import json, hashlib, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
# x, keel bottom, maximum half-beam, top edge. Design interpolation, metres/voxel = 0.1.
stations=[[23,60,1,71],[31,42,3,58],[45,23,8,46],[62,9,13,40],
 [80,3,16,38],[98,0,18,38],[132,0,19,38],[183,0,19,38],[213,1,18,38],
 [235,4,15,39],[253,11,11,41],[268,24,7,47],[282,43,3,60],[291,61,1,73]]
parts={}; w=310; height=220
def new(k,shape=(w,141,76)):
    parts[k]=np.zeros(shape,dtype=np.uint8)
    return parts[k]
H=new('hull'); A=new('main'); B=new('hold'); L=new('ladder'); O=H.astype(bool)
def section(x):
    return [round(np.interp(x,*[np.array(stations)[:,v] for v in (0,k)])) for k in [1,2,3]]
for x in range(23,292):
    low,beam,top=section(x)
    for z in range(low,top+1):
        # Broad floors for shallow coastal waters.
        t=min(1,max(0,(z-low-1)/max(1,24-low)))
        f=np.interp(t,[0,.10,.25,.50,.78,1],[.07,.46,.75,.93,1,1])
        if x<50:f=max(.42,f)
        if x>=265:f=max(.42,f)
        width=min(beam,round(f*beam))
        O[x,70-width:71+width,z]=True
skin=O & ~nd.binary_erosion(O,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
for x,y,z in zip(*np.where(skin)):
    top=section(x)[2]
    c=68 if z<15 else [104,136,104,140][z//3%4]
    if z in (15,16,27,32):c=208
    if z in (17,31) or z==top:c=213
    if top-5<=z<top:c=68 if (x+z)%10>1 else 213
    if x<53 or x>262:
        c=213 if (x+z)%9 in (0,1) else 208 if z>top-6 else 68
    H[x,y,z]=c
# Stepped sheer at the ends, light teak deck. Twin hatch openings: ladder and grating.
def deck(x):return 31
for x in range(23,292):
    for y in range(40,101):
        z=deck(x)-1
        if O[x,y,z] and not H[x,y,z]:
            if not(119<=x<=141 and 65<=y<=75 or 153<=x<=171 and 64<=y<=76):
                A[x,y,z]=140 if (y-70)%4==0 else 177
        if 78<=x<=224 and O[x,y,9] and not H[x,y,9]: B[x,y,9]=136 if (y-70)%3 else 104
for x in (118,142,151,173):
    A[x,62:79,38]=68
A[142,65:76,38]=0; A[118,65:76,38]=0
for y in [63,77]:
    A[118:143,y,38]=104
# Ladder foot (126,110,10), head (143,110,31)
for i in range(1,7):
    x=127+2*i; z=16+3*i
    L[x:x+2,66:75,z]=177
    for y in [66,74]:L[x-1:x+1,y,max(17,z-3):z+1]=104
L[140:142,66:75,37]=177
for y in [66,74]:L[139:142,y,35:38]=104
# Axial deck beams, decorative strakes under the sheer line.
for x in [97,117,144,151,173,191,207]:
    for y in range(41,100):
        if O[x,y,36] and not H[x,y,36]:A[x,y,36]=104
for x in range(24,291):
    _,b,h=section(x)
    for sign in [-1,1]:
        y=70+sign*(b+1)
        if O[x,70+sign*b,h-2]:H[x,y,h-2]=213 if x%9 else 208
# Trim rail steps, carve stern chevrons.
for x in range(24,291):
    for z in range(min(section(x-1)[2],section(x+1)[2])+1,section(x)[2]+1):
        ys=np.where(O[x,:,z])[0]
        if len(ys)>6:H[x,ys[0]+2:ys[-1]-1,z]=0
# Lower the coamings, beams and companionway to the open racing deck.
A[:,:,31:32]=A[:,:,38:39]
A[:,:,38]=0
L[:]=np.roll(L,-7,axis=2)
A[:,:,36]=0
# Raised tips with paired stepped finials.
for x,z,v in [(23,69,-1),(291,71,1)]:
    for j in range(8):
        H[x+v*j,69:72,z-2+j//2:z+1+j//2]=213 if j in (2,6) else 208
    H[x+v*7,69:72,z-6:z+2]=68
# Outrigger bundles at the waterline, crossbeams, slatted seats and side walkways.
for v in [-1,1]:
    for x in range(51,265):
        z=14+max(0,(abs(x-157)-86)//4)
        for j in range(38,43):
            H[x,70+v*j,z:z+3]=68 if x%13<2 else (140 if j%2 else 177)
    for x in range(63,254,19):
        r=section(x)[1]
        for j in range(r-1,45):
            H[x:x+2,70+v*j,28:30]=68 if j%6==0 else 140
        H[x:x+2,70+v*40,16:30]=104
    for j in range(23,45):
        H[60:257,70+v*j,30]=140 if j%4==0 else 177
    for x in range(63,254,10):
        for j in range(32,46):
            H[x-1:x+2,70+v*j,31:33]=104 if j%4 else 68
        H[x,70+v*45,33:35]=213
    for j in range(12,27): H[52:55,70+v*j,37:39]=68
    H[52:55,70+v*26,38:40]=213
    for x in (101,187,225):
        for j in range(12,25):
            H[x:x+8,70+v*j,30]=140
            H[x:x+8,70+v*j,31:]=0
A[H>0]=0
M=new('mast-main',(w,141,height))
for z in range(31,182):
    for i in range(-3,4):
        for j in range(-3,4):
            if i*i+j*j <= (2.6-(z-38)*.009)**2:
                M[180+i,70+j,z]=68 if z%24<2 else 104
# Square-stock rudder and long steering arm hinged at the inclined stern.
R=new('rudder')
for z in range(8,50):
    x=round(60+.23*z)
    R[x-2:x+1,69:72,z]=68
    if z<36:R[x-12:x-1,69:72,z]=104 if z%9 else 68
R[71:99,69:72,48:50]=140
R[69:73,69:72,47:50]=68
R[95:99,69:72,48:50]=213
for k,g in parts.items():
    parts[k]=np.pad(g,((0,0),(40,40),(0,0)))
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
    mask=sum((p[:,:,:76]>0).astype(int) for k,p in parts.items() if k!='rudder')
    print('overlap',np.count_nonzero(mask>1),'at',np.argwhere(mask>1)[:5])
    print("hull components",[(int((q==i).sum()),np.argwhere(q==i)[0].tolist()) for q in [nd.label(H>0)[0]] for i in range(2,min(q.max()+1,6))]);assert not np.any(mask>1) and metrics(H)['components']==1 and not metrics(H)['voids'] and not metrics(H)['mirror']
    fixed=np.zeros((w,221,height),np.uint8)
    for k,v in parts.items():
        if k!='rudder':fixed[:,:,:v.shape[2]] |= v
    report['fixed']=metrics(fixed)
    assert report['fixed']==dict(count=sum(q['count'] for k,q in report['parts'].items() if k!='rudder'),mirror=0,voids=0,components=1)
    sample=H.copy();x,y,z=np.argwhere(H>0)[0];sample[x,y,z]=0;sample[0,0,0]=1;sample[23,110,65]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
