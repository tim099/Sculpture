"""TASK-1568 Maluku. Adapted from ridge-two-korakora-01m/design/design.py.
Original offsets for the flagship. 10 voxels/m, +X bow, center y=140.
"""
import json, hashlib, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
stations=[[23,63,1,89],[32,46,5,74],[48,26,11,61],[66,12,20,55],[90,5,29,51],
 [116,1,38,50],[151,0,43,50],[190,0,44,50],[264,0,44,50],[304,1,40,50],
 [335,5,33,51],[363,11,23,55],[388,26,13,62],[406,47,5,77],[417,69,1,92]]
parts={};w=440;height=260
def new(k,shape=(w,281,104)):
    parts[k]=np.zeros(shape,dtype=np.uint8)
    return parts[k]
H=new('hull');A=new('main');B=new('hold');L=new('ladder');O=H.astype(bool)
def section(x):
    return [round(np.interp(x,np.array(stations)[:,0],np.array(stations)[:,i])) for i in [1,2,3]]
for x in range(23,418):
    low,b,top=section(x)
    for z in range(low,top+1):
        f=np.interp((z-low)/max(1,26-low),[0,.12,.28,.53,.82,1],[.1,.51,.78,.94,1,1])
        n=round(b*f)
        O[x,140-n:141+n,z]=True
skin=O & ~nd.binary_erosion(O,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
for x in range(23,418):
    low,b,t=section(x)
    for z in range(low,t+1):
        c=68 if z<14 else [136,104,140,104][z//4%4]
        if z in (23,24,36,37,42,t):c=213
        if z>t-8 and z<t:c=213 if abs(x%12-6)+abs(z-t+4)==4 else 208 if z>t-5 else 68
        if x<60 or x>376:c=213 if z%8<2 else 42 if z<t-3 else 68
        H[x,skin[x,:,z],z]=c
    if x in (23,417):continue
    for z in range(min(section(x-1)[2],section(x+1)[2])+1,t+1):
        ys=np.where(O[x,:,z])[0]
        if len(ys)>6:H[x,ys[0]+2:ys[-1]-1,z]=0
    for y in range(95,186):
        if O[x,y,42] and not H[x,y,42] and not(179<=x<=201 and 135<=y<=145 or 213<=x<=231 and 134<=y<=146):
            A[x,y,42]=140 if y%4==0 else 177
        if 68<=x<=361 and O[x,y,21] and not H[x,y,21]:B[x,y,21]=104 if y%4 else 136
# Drain between frames under the hold.
B[243:249,137:144,21]=0
for x in [178,202,211,233]:A[x,132:149,43]=68
A[202,135:146,43]=0;A[178,135:146,43]=0
for y in (133,147):A[178:203,y,43]=104
for i in range(1,7):
    x=187+2*i;z=21+3*i
    L[x:x+2,136:145,z]=177
    for y in [136,144]:L[x-1:x+1,y,max(22,z-3):z+1]=104
L[200:202,136:145,42]=177
for y in [136,144]:L[199:202,y,40:43]=104
for x,z,v in [(23,87,-1),(417,90,1)]:
    for j in range(8):
        H[x+v*j,138:143,z-3+j:z+1+j]=213 if j%3==0 else 208
    H[x+v*7,138:143,z-4:z+9]=213
for v in [-1,1]:
    for x in range(72,369):
        z=23+max(0,(abs(x-220)-116)//5)
        for j in range(63,70):
            H[x,140+v*j,z:z+5]=68 if x%17<2 else (140 if j%2 else 177)
    for x in range(83,359,18):
        r=section(x)[1]
        for j in range(r-1,72):H[x:x+3,140+v*j,39:42]=68 if j%8==0 else 140
        H[x:x+3,140+v*66,26:42]=104
    for j in range(49,72):H[78:363,140+v*j,42]=140 if j%4==0 else 177
    for x in range(82,359,12):
        for j in range(59,73):H[x-1:x+2,140+v*j,43:45]=104 if j%4 else 68
        H[x,140+v*72,45:47]=213
    for x in (126,218,314):
        for j in range(section(x)[1]-2,51):
            H[x:x+10,140+v*j,42]=140
            H[x:x+10,140+v*j,43:]=0
    for j in range(15,32):H[64:68,140+v*j,49:51]=68
    H[64:68,140+v*31,50:52]=213
H[320,[105,175],51]=0
A[H>0]=0
M=new('mast-main',(w,281,height))
for z in range(43,234):
    for i in range(-4,5):
        for j in range(-4,5):
            if i*i+j*j <= (3.6-(z-43)*.009)**2:
                M[258+i,140+j,z]=68 if z%24<2 else 104
# Open-sided two-tier pavilion aft; separate decorative model.
P=new('pavilion')
for x in (105,129,153):
    for y in (125,154):
        P[x:x+2,y:y+2,43:78]=68
        P[x:x+2,y:y+2,65:68]=213
for tier,half,lo,hi,peak in [(0,21,98,162,78),(1,12,107,153,90)]:
    for j in range(-half,half+1):
        for x in range(lo,hi):
            z=peak-abs(j)//2+max(0,6-min(x-lo,hi-1-x))//2
            P[x,140+j,z:z+2]=213 if x in (lo,hi-1) or abs(j)==half else (42 if tier else 208)
    P[lo:hi,140,peak+1:peak+4]=213
for x in (115,145):P[x,139:142,76:91]=68
R=new('rudder')
for z in range(2,50):
    x=round(60+.23*z)
    R[x-2:x+1,139:142,z]=68
    if z<36:R[x-12:x-1,139:142,z]=104 if z%9 else 68
R[71:99,139:142,48:50]=140
R[69:73,139:142,47:50]=68
R[95:99,139:142,48:50]=213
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
    mask=sum((p[:,:,:104]>0).astype(int) for k,p in parts.items() if k not in ('rudder','pavilion'))
    print('overlap',np.count_nonzero(mask>1),'at',np.argwhere(mask>1)[:5])
    print("hull components",[(int((q==i).sum()),np.argwhere(q==i)[0].tolist()) for q in [nd.label(H>0)[0]] for i in range(2,min(q.max()+1,6))]);assert not np.any(mask>1) and metrics(H)['components']==1 and not metrics(H)['voids'] and not metrics(H)['mirror']
    fixed=np.zeros((w,281,height),np.uint8)
    for k,v in parts.items():
        if k not in ('rudder','pavilion'):fixed[:,:,:v.shape[2]] |= v
    report['fixed']=metrics(fixed)
    print(report['fixed']);assert report['fixed']==dict(count=sum(q['count'] for k,q in report['parts'].items() if k not in ('rudder','pavilion')),mirror=0,voids=0,components=1)
    sample=H.copy();x,y,z=np.argwhere(H>0)[0];sample[x,y,z]=0;sample[0,0,0]=1;sample[23,140,67]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
