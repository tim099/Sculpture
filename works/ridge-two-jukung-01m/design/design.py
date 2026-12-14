"""TASK-1565 Balinese Jukung. Grid and roundtrip tests from ridge-two-ngalawa-01m.
+X bow, center y=50, scale 0.1m. Design proportions for gameplay.
"""
import json,hashlib,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
w=164; height=120
parts={k:np.zeros((w,101,height),np.uint8) for k in ('hull','main','mast-main','rudder')}
H,A,M,R=parts.values()
# x, keel, half-beam, rail. Water z5. Planked dugout with solid ends.
stations=[[40,4,1,14],[46,2,4,12],[57,0,6,11],[69,0,7,11],[103,0,7,11],
          [115,1,5,12],[126,3,3,14],[133,8,1,18],[136,15,0,20]]
for x in range(40,137):
    low,b,rail=[round(np.interp(x,np.array(stations)[:,0],np.array(stations)[:,i])) for i in (1,2,3)]
    for z in range(low,rail+1):
        half=max(0,b-max(0,4-z+low)**2//4)
        for dy in range(-half,half+1):
            if abs(dy)==half or z<=5 or x<47 or x>117:
                c=68 if z<3 else 42 if z<6 else 177
                if z>=rail-3:c=[213,42,42,68][z-rail+3]
                if z==rail-1 and x%9<3:c=213
                if x>120:c=213 if z%5==0 else 104
                H[x,50+dy,z]=c
            elif z==6:A[x,50+dy,z]=140 if dy%3 else 177
for v in (-1,1):
    # Round eyes and flared lip on the stem.
    for x in range(122,127):
        for z in range(9,14):
            dist=(x-124)**2+(z-11)**2
            if dist<=5:H[x,50+v*4,z]=68 if dist<=1 else 177 if dist<5 else 42
    H[130:137,50+v,16:18]=68
    H[130:137,50+v,18:20]=213
    # Two curved bamboo crossarms ending in narrow upswept floats.
    for x in range(48,126):
        rise=round((max(0,abs(x-86)-27)/5)**2)
        for j in range(3):
            z=4+rise
            H[x,50+v*(29+j),z-1]=177
            H[x,50+v*(29+j),z:z+3]=42 if x<54 or x>118 else 213 if x%13<2 else 177
    for x in (64,107):
        for j in range(5,31):
            z=11+round(4*min(1,(j-5)/10))-round(max(0,j-21)**2/9)
            H[x:x+2,50+v*j,z:z+3]=68 if j in (7,8,26,27) else 140 if j<23 else 104
        H[x:x+2,50+v*6,7:12]=104
    # Woven fish creels sit against the rails, centre aisle stays open.
    for x in range(75,83):
        for j in range(4,7):
            H[x,50+v*j,7:10]=140 if x%2 else 177
            H[x,50+v*j,10]=213 if j!=5 or x in (75,82) else 68
for z in range(7,71):
    x=93+round((z-7)*.06)
    M[x:x+2,50,z]=68 if z%13<2 else 104
R[38:40,50,1:17]=68
R[33:38,50,1:10]=104
R[33:38,50,8]=213
R[39:56,50,16]=140
R[53:56,50,16]=213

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
            q['delta']=diff(a,b);assert not any(q['delta'])
        report['parts'][name]=q;print(name,*list(q.values())[:4])
    mask=sum((p[:,:,:]>0).astype(int) for p in parts.values())
    print('overlap',np.count_nonzero(mask>1),'at',np.argwhere(mask>1)[:5])
    assert not np.any(mask>1) and metrics(H)['components']==1 and not metrics(H)['voids'] and not metrics(H)['mirror']
    fixed=np.zeros((w,101,height),np.uint8)
    for k,v in parts.items():
        if k!='rudder':fixed[:,:,:v.shape[2]] |= v
    report['fixed']=metrics(fixed)
    print(report['fixed'])
    assert report['fixed']==dict(count=10795,mirror=0,voids=0,components=1)
    sample=H.copy();x,y,z=np.argwhere(H>0)[0];sample[x,y,z]=0;sample[0,0,0]=1;sample[70,50,1]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
