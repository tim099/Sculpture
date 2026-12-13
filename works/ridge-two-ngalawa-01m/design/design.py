"""TASK-1530 Ngalawa. 出處：ridge-two-badan-01m/design/design.py 的回讀檢查，船體剖面與浮材另繪。"""
import json,hashlib,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
w=164; height=120
parts={k:np.zeros((w,101,height),np.uint8) for k in ('hull','main','mast-main','rudder')}
H,A,M,R=parts.values()
# x, keel, half-beam, rail. Water z5. Planked dugout with solid ends.
stations=[[40,3,2,13],[46,1,4,12],[57,0,6,11],[68,0,7,11],[95,0,7,11],
          [108,0,6,11],[116,1,4,12],[122,4,2,14],[128,10,0,15]]
for x in range(40,129):
    low,b,rail=[round(np.interp(x,np.array(stations)[:,0],np.array(stations)[:,i])) for i in (1,2,3)]
    for z in range(low,rail+1):
        half=max(0,b-max(0,4-z+low)**2//4)
        for dy in range(-half,half+1):
            if abs(dy)==half or z<=5 or x<47 or x>116:
                H[x,50+dy,z]=68 if z<4 or z==rail else 213 if z==rail-1 or z==6 else 42 if z>=rail-3 else 104
            elif z==6:A[x,50+dy,z]=177 if dy%3 else 140
# Twin lobes on the beak, copper-coloured sockets and paired float boards.
for v in (-1,1):
    for x in range(119,129):
        H[x,50+v,13:16+(x-119)//3]=140 if x<126 else 213
    for x in range(51,114):
        rise=round((max(0,abs(x-82)-19)/6)**2)
        for j in range(4):
            z=3+rise+j//2
            H[x,50+v*(30+j),z:z+2]=42 if x<57 or x>106 else 104 if not j%3 else 213
    for x in (65,99):
        for j in range(5,29):
            H[x:x+2,50+v*j,11:13]=68 if j in (7,8,25,27) else 140
        for z in range(5,15):
            j=28+round((10-z)*.7)
            H[x:x+2,50+v*j:51+v*j,z]=104
            H[x:x+2,50+v*(j+1),z]=213 if z>=12 else 104
        H[x:x+2,50+v*6,7:11]=104
    # Paired low fish baskets, woven rims. Leave centre free.
    for x in range(73,79):
        for j in range(3,6):
            H[x,50+v*j,7:10]=140 if x%2 else 177
            H[x,50+v*j,10]=213 if j!=4 or x in (73,78) else 68
        H[x,50+v*6,8]=104
for x in (65,99):A[x:x+2,44:57,6]=104
for z in range(7,65):
    x=91+round((z-7)*.07)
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
    mask=sum((p[:,:,:64]>0).astype(int) for p in parts.values())
    print('overlap',np.count_nonzero(mask>1),'at',np.argwhere(mask>1)[:5])
    assert not np.any(mask>1) and metrics(H)['components']==1 and not metrics(H)['voids'] and not metrics(H)['mirror']
    fixed=np.zeros((w,101,height),np.uint8)
    for k,v in parts.items():
        if k!='rudder':fixed[:,:,:v.shape[2]] |= v
    report['fixed']=metrics(fixed)
    print(report['fixed'])
    assert report['fixed']==dict(count=9129,mirror=0,voids=0,components=1)
    sample=H.copy();x,y,z=np.argwhere(H>0)[0];sample[x,y,z]=0;sample[0,0,0]=1;sample[70,50,1]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
