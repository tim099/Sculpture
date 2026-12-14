"""TASK-1577 Xebec. Game interpretation, adapted from ridge-two-agadiri-01m/design."""
import json, hashlib, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
# x, keel bottom, maximum half-beam, top edge. Design interpolation, metres/voxel = 0.1.
stations=[[65,36,17,47],[70,20,18,47],[76,12,18,47],[83,8,19,46],
          [106,4,21,45],[134,2,23,44],[170,2,25,44],[193,2,25,44],
          [216,2,25,44],[244,3,24,44],[264,5,22,44],[283,9,18,45],
          [301,16,13,46],[316,27,8,49],[327,37,4,51],[335,46,2,55],
          [341,52,1,58],[344,56,0,60]]
parts={}; w=370; height=290
def new(k,shape=(w,141,64)):
    parts[k]=np.zeros(shape,dtype=np.uint8)
    return parts[k]
H=new('hull'); A=new('main'); B=new('hold'); L=new('ladder'); O=H.astype(bool)
def section(x):
    return [round(np.interp(x,*[np.array(stations)[:,v] for v in (0,k)])) for k in [1,2,3]]
for x in range(65,345):
    low,beam,top=section(x)
    for z in range(low,top+1):
        # Steep floors meeting a short keel. Fair bilges below the light bulwarks.
        t=min(1,max(0,(z-low-1)/max(1,30-low)))
        f=np.interp(t,[0,.10,.25,.50,.78,1],[.02,.25,.50,.77,.94,1])
        if x>=327:f=max(.35,f)
        width=min(beam,round(f*beam))
        O[x,70-width:71+width,z]=True
skin=O & ~nd.binary_erosion(O,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
for x,y,z in zip(*np.where(skin)):
    top=section(x)[2]
    c=68 if z<20 else (136,104,136,140)[(z//3)%4]
    if z in (20,21,32,33): c=254
    if 34<=z<=38:c=42 if (x+abs(z-36))%12 not in (0,6) else 254
    if z>38:c=104 if x%7 else 68
    if z>=top-5:c=[68,208,208,213,208,68][z-top+5]
    if x<72 and 28<=z<40:c=42 if (abs(y-70)+z)%7 else 213
    if x>=327:c=213 if z>52 else 208
    H[x,y,z]=c
# Stepped sheer at the ends, light teak deck. Twin hatch openings: ladder and grating.
def deck(x):return 38+max(0,(x-286)//10)
for x in range(65,345):
    for y in range(40,101):
        z=deck(x)-1
        if O[x,y,z] and not H[x,y,z]:
            if not(141<=x<=163 and 65<=y<=75 or 176<=x<=194 and 64<=y<=76):
                A[x,y,z]=140 if (y-70)%4==0 else 177
        if 90<=x<=280 and O[x,y,16] and not H[x,y,16]: B[x,y,16]=136 if (y-70)%3 else 104
for x in range(296,350,10):
    z=deck(x)-2
    for y in range(40,101):
        if A[x,y,z+1] and not H[x,y,z]:A[x,y,z]=104
for x in (140,164,174,196):
    A[x,62:79,38]=68
A[164,65:76,38]=0; A[140,65:76,38]=0
for y in [63,77]:
    A[140:165,y,38]=104
# Ladder foot (148,70,17), head (165,70,38)
for i in range(1,7):
    x=149+2*i; z=16+3*i
    L[x:x+2,66:75,z]=177
    for y in [66,74]:L[x-1:x+1,y,max(17,z-3):z+1]=104
L[162:164,66:75,37]=177
for y in [66,74]:L[161:164,y,35:38]=104
# Axial deck beams, decorative strakes under the sheer line.
for x in [97,125,139,166,174,196,214,233,255,274,289]:
    for y in range(41,100):
        if O[x,y,36] and not H[x,y,36]:A[x,y,36]=104
for x in range(72,341):
    _,b,h=section(x)
    for sign in [-1,1]:
        y=70+sign*(b+1)
        if O[x,70+sign*b,h-2]:H[x,y,h-2]=254 if x%8 else 68
# Clear rail steps. Add three stepped lozenges on the flat stern.
for x in range(66,344):
    for z in range(min(section(x-1)[2],section(x+1)[2])+1,section(x)[2]+1):
        ys=np.where(O[x,:,z])[0]
        if len(ys)>6:H[x,ys[0]+2:ys[-1]-1,z]=0
for y in range(54,87):
    for z in range(37,45):
        H[65,y,z]=[254,42,42,213,254,208,208,208,208,208][abs((y-65)%10-5)+abs(z-41)] if z not in (37,44) else 213
def spar(name,start,end,r0,r1):
    p=new(name,(w,141,height)); n=max(abs(a-b) for a,b in zip(start,end))
    for j in range(n+1):
        f=j/n
        x,y,z=np.rint(np.array(start)*(1-f)+np.array(end)*f).astype(int)
        rad=r0+(r1-r0)*f
        for i in range(-3,4):
            for k in range(-3,4):
                if i*i+k*k<=rad**2:
                    c=68 if j%32 in [0,1] or j>=n-3 else 104 if (k if name=="bowsprit" else i)<0 else 140
                    if name=='bowsprit':p[x,y+i,z+k]=c
                    else:p[x+i,y+k,z]=c
    return p
F=spar('mast-fore',(276,70,38),(300,70,179),2.2,1.05)
M=spar('mast-main',(202,70,38),(216,70,205),2.55,1.15)
N=spar('mast-mizzen',(126,70,38),(128,70,142),2.0,1.02)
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
    assert report['fixed']==dict(count=report["fixed"]["count"],mirror=0,voids=0,components=1)
    sample=H.copy();x,y,z=np.argwhere(H>0)[0];sample[x,y,z]=0;sample[0,0,0]=1;sample[65,70,41]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
