"""TASK-1527 Mtepe. 出處：ridge-two-sambuk-01m/design/design.py。寬底、縫板、前伸舟首。"""
import json, hashlib, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
# x, keel bottom, maximum half-beam, top edge. Design interpolation, metres/voxel = 0.1.
stations=[[65,36,16,45],[70,20,18,45],[76,10,19,45],[83,5,21,45],
          [106,1,24,44],[134,0,26,44],[160,0,26,44],[179,1,24,44],
          [194,3,21,44],[207,8,16,45],[219,17,10,47],[228,28,5,51],
          [235,39,2,57],[239,47,1,61]]
parts={}; w=310; height=220
def new(k,shape=(w,141,64)):
    parts[k]=np.zeros(shape,dtype=np.uint8)
    return parts[k]
H=new('hull'); A=new('main'); B=new('hold'); L=new('ladder'); O=H.astype(bool)
def section(x):
    return [round(np.interp(x,*[np.array(stations)[:,v] for v in (0,k)])) for k in [1,2,3]]
for x in range(65,240):
    low,beam,top=section(x)
    for z in range(low,top+1):
        # Broad floors for shallow coastal waters.
        t=min(1,max(0,(z-low-1)/max(1,24-low)))
        f=np.interp(t,[0,.10,.25,.50,.78,1],[.07,.46,.75,.93,1,1])
        if x>=228:f=max(.35,f)
        width=min(beam,round(f*beam))
        O[x,70-width:71+width,z]=True
skin=O & ~nd.binary_erosion(O,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
for x,y,z in zip(*np.where(skin)):
    top=section(x)[2]
    c=68 if z<21 else (136,104,136,140)[(z//3)%4]
    if z in (21,22,33,34): c=213
    if 34<=z<=38:c=68
    if z>38:c=104 if x%7 else 68
    if z>=top-5:c=[68,104,104,213,136,68][z-top+5]
    if x<72 and 28<=z<40:c=68 if (abs(y-70)+z)%7 else 213
    if x>=228:c=208 if z>50 else 104
    # Paired contrasting stitches across the plank seams.
    if 80<=x<=221 and 18<=z<=36 and (x+z//6*3)%6==0 and z%6 in (0,1,5): c=177
    H[x,y,z]=c
# Stepped sheer at the ends, light teak deck. Twin hatch openings: ladder and grating.
def deck(x):return 38+max(0,(x-226)//10)
for x in range(65,240):
    for y in range(40,101):
        z=deck(x)-1
        if O[x,y,z] and not H[x,y,z]:
            if not(119<=x<=141 and 65<=y<=75 or 153<=x<=171 and 64<=y<=76):
                A[x,y,z]=140 if (y-70)%4==0 else 177
        if 86<=x<=210 and O[x,y,16] and not H[x,y,16]: B[x,y,16]=136 if (y-70)%3 else 104
for x in range(236,290,10):
    z=deck(x)-2
    for y in range(40,101):
        if A[x,y,z+1] and not H[x,y,z]:A[x,y,z]=104
for x in (118,142,151,173):
    A[x,62:79,38]=68
A[142,65:76,38]=0; A[118,65:76,38]=0
for y in [63,77]:
    A[118:143,y,38]=104
# Ladder foot (126,70,17), head (143,70,38)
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
for x in range(72,238):
    _,b,h=section(x)
    for sign in [-1,1]:
        y=70+sign*(b+1)
        if O[x,70+sign*b,h-2]:H[x,y,h-2]=213 if x%9 else 208
# Trim rail steps, carve stern chevrons.
for x in range(66,239):
    for z in range(min(section(x-1)[2],section(x+1)[2])+1,section(x)[2]+1):
        ys=np.where(O[x,:,z])[0]
        if len(ys)>6:H[x,ys[0]+2:ys[-1]-1,z]=0
for y in range(55,86):
    for z in range(37,45):
        H[65,y,z]=213 if (abs(y-70)+z)%7==0 or z in (37,44) else 68
# Split working platforms flank the steering arm. Open center for helm access.
for v in [-1,1]:
    for x in (71,82):
        for b in (8,14):A[x,70+v*b,38:46]=104
    for b in range(6,16):A[67:86,70+v*b,46]=177 if b%3 else 140
# Swept stem with a stylised animal head and a pair of painted eyes.
for x in range(234,255):
    z=54+round((x-234)*.32)
    H[x,69:72,z-2:min(64,z+3)]=68
    H[x,69:72,z+2]=213
H[247:254,68:73,56:62]=104
H[254:259,69:72,55:59]=68
H[249:252,68:73,58:61]=213
H[250,68:73,59]=68
H[246:248,69:72,60:64]=68
H[237:239,70,58:60]=68
H[243:245,69:72,52:59]=208
M=new('mast-main',(w,141,height))
for z in range(38,182):
    for i in range(-3,4):
        for j in range(-3,4):
            if i*i+j*j <= (2.6-(z-38)*.009)**2:
                M[180+i,70+j,z]=68 if z%24<2 else 104
# Square-stock rudder and long steering arm hinged at the inclined stern.
R=new('rudder')
for z in range(8,50):
    x=round(71-.275*z)
    R[x-2:x+1,69:72,z]=68
    if z<36:R[x-12:x-1,69:72,z]=104 if z%9 else 68
R[57:97,69:72,48:50]=140
R[57:61,69:72,47:50]=68
R[92:97,69:72,48:50]=213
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
    fixed=np.zeros((w,141,height),np.uint8)
    for k,v in parts.items():
        if k!='rudder':fixed[:,:,:v.shape[2]] |= v
    report['fixed']=metrics(fixed)
    assert report['fixed']==dict(count=sum(q['count'] for k,q in report['parts'].items() if k!='rudder'),mirror=0,voids=0,components=1)
    sample=H.copy();x,y,z=np.argwhere(H>0)[0];sample[x,y,z]=0;sample[0,0,0]=1;sample[65,70,41]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
