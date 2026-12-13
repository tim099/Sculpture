"""TASK-1538. 出處：ridge-two-surat-01m/design/design.py
Javanese Jong with twin steering oars. 0.1 m voxels, bow +X, keel line y=120.
"""
import hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
parts={}
def piece(k,z=90):
    parts[k]=np.zeros((480,241,z),np.uint8)
    return parts[k]
# x / bottom / maximum half-breadth / rail height (design offsets)
stations=[[40,68,1,89],[47,55,9,89],[58,39,18,87],[71,21,27,85],[87,8,35,84],
          [110,2,42,83],[133,0,48,83],[150,0,51,82],[156,0,52,64],[188,0,56,64],
          [237,0,57,64],[277,0,56,64],[310,1,53,65],[345,3,45,66],
          [370,8,36,68],[396,20,24,73],[413,39,13,79],[428,58,5,85],[435,67,1,89]]
def section(x):
    return [round(np.interp(x,*[np.array(stations)[:,v] for v in (0,i)])) for i in (1,2,3)]
def floor(x):return 50+max(0,(x-322)//8)
H=piece('hull'); A=piece('main'); B=piece('hold'); Q=piece('quarter'); L=piece('hold-ladder'); U=piece('aft-ladder')
R=piece('rudder'); O=np.zeros_like(H,dtype=bool)
for x in range(40,436):
    b,r,h=section(x)
    for z in range(b,h+1):
        f=np.interp((z-b)/max(1,36-b),[0,.07,.2,.35,.55,.8,1],[.05,.36,.64,.8,.94,.99,1])
        if b>=26:f=max(.58,f)
        tumble=round(max(0,z-47)*.07) if x<330 else 0
        w=max(0,round(r*f)-tumble)
        O[x,120-w:121+w,z]=True
skin=O & ~nd.binary_erosion(O,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
for x,y,z in zip(*np.nonzero(skin)):
    h=section(x)[2]
    c=68 if z<13 else (104,136,140,104)[(z//3)%4]
    if z in (35,36,47,48,49):c=68
    if z in (37,46,50):c=213
    if z>50:c=104 if x%6 else 68
    if z>h-7:c=[68,213,208,208,213,68][z-h+5]
    if x<=150 and 59<=z<=72:
        # Repeating stepped woven lozenge border.
        r=abs((x-42)%16-8)+abs(z-66)
        c=213 if r in (1,5,6) or z in (59,72) else 208 if r<5 else 68
    if x>=420 or x<=48:c=213 if z%9<2 else 208
    H[x,y,z]=c
# Deck floors and longitudinal risers
for x in range(40,436):
    for y in range(63,178):
        z=floor(x)-1
        if O[x,y,z] and not H[x,y,z] and not (212<=x<=233 and 115<=y<=125 or 259<=x<=277 and 114<=y<=126):
            A[x,y,z]=140 if (y-120)%5==0 else 177
            if x>322 and (x-322)%8==0 and not H[x,y,z-1]: A[x,y,z-1]=104
        if x<=150 and O[x,y,73] and not H[x,y,73]:Q[x,y,73]=177 if (y-120)%4 else 140
        if 78<=x<=395 and O[x,y,25] and not H[x,y,25]:B[x,y,25]=136 if (y-120)%4 else 104
# Aft rails, paired posts, sculpted prow and belt strakes.
for y in [90,105,135,150]:
    Q[148:151,y-1:y+2,74:82]=104
    Q[148:151,y-1:y+2,81:83]=213
for y0,y1 in [(90,106),(135,151)]:Q[149,y0:y1,80]=68
for x in range(50,422):
    for z in [36,48]:
        ys=np.where(O[x,:,z])[0]
        if len(ys):
            for y in [ys[0]-1,ys[-1]+1]:H[x,y,z]=213 if z==36 else 68
# Two open stairways. The one to the quarterdeck ascends toward the stern.
for part,start,d,low in [(L,217,1,26),(U,166,-1,50)]:
    for j in range(1,9):
        x=start+2*j*d; z=low+3*j-1
        for col in [x,x+d]:
            if part is U and col<=150:continue
            part[col,116:125,z]=177
        for y in [116,124]:
            for col in [x,x-d]:
                if part is U and col<=150:continue
                part[col,y,z-2:z+1]=104
    if part is U:
        U[151,116:125,73]=177
        for y in [116,124]:U[151,y,70:74]=104
    else:L[234,:,:]=0
for x in [212,257,279]:
    A[x,112:114,50]=104; A[x,127:129,50]=104
for y in [113,127]:A[212:234,y,50]=104
# Thick tapered lower masts with capped heads. Hollow-free spar bases.
def mast(k,x,foot,head,r,lean=0):
    a=piece('mast-'+k,365)
    for z in range(foot,head+1):
        t=(z-foot)/(head-foot); cx=x+round(t*lean)
        rad=r*(1-.58*t)+(.55 if z%29<2 else 0)
        for i in range(-5,6):
            for j in range(-5,6):
                if i*i+j*j<=rad*rad:
                    a[cx+i,120+j,z]=68 if z%29<2 else 104 if i<0 else 140
    return a
M=mast('main',244,50,256,3.7)
F=mast('fore',348,53,221,3.2,4)
N=mast('mizzen',123,74,207,2.9,-3)
P=piece('bowsprit')
for x in range(370,475):
    z=63+round((x-370)*.24)
    P[x,119:122,z-1:z+2]=68 if x%13<2 else 140
H[P>0]=0
# Clear the staircase up to the quarterdeck and the outer corners of the rail.
H[150:157,112:129,60:85]=0
H[Q>0]=0
H[150,92:149,78:82]=0
H[U>0]=0
# External bearings for separate port and starboard quarter rudders.
for side in (-1,1):
    for x in range(106,112):
        for off in range(39,54):
            H[x,120+side*off,69:72]=68 if off%6 else 213
# One moving blade, instanced twice outside the hull.
for z in range(7,82):
    x=round(109+(z-70)*.4)
    R[x-2:x+2,119:122,z]=104 if z%11 else 213
    if z<47:R[x-12:x-1,119:122,z]=68 if z%9 else 208
R[110:138,119:122,80:82]=140
R[131:138,119:122,80:82]=213
# A change in sheer is a step in the rail, never a transverse beam above deck.
for x in range(41,435):
    h=min(section(x-1)[2],section(x+1)[2])
    for z in range(h+1,section(x)[2]+1):
        ys=np.where(O[x,:,z])[0]
        H[x,ys[0]+3:ys[-1]-2,z]=0
# Companionway to the bilge. Last tread meets the underside of the hold floor.
V=piece('bilge-ladder')
B[178:199,115:126,25]=0
for j in range(1,9):
    x=181+2*j; z=3*j
    V[x:x+2,116:125,z]=177
    for y in [116,124]:V[x-1:x+1,y,z-2:z+1]=104
V[198,116:125,25]=177
V[H>0]=0
# Catheads support both anchor rings above the raised rail.
for side in (-1,1):
    for off in range(36,52):
        H[364:367,120+side*off,69:71]=213 if off in (40,50) else 104
    for off in (50,51):
        H[364:367,120+side*off,66:69]=104
# TASK-1541. Two raised walkways flank the keel. Leave the ladder landing at z=1.
W=piece('bilge')
for side in (-1,1):
    for x in range(155,291):
        for dy in range(5,9):
            W[x,120+side*dy,2]=104 if x%12 else 68
def metrics(a):
    i,j,k=np.nonzero(a)
    v=a[i.min():i.max()+1,j.min():j.max()+1,k.min():k.max()+1]
    o=v>0
    return dict(count=len(i),mirror=int((v!=v[:,::-1,:]).sum()),voids=int((nd.binary_fill_holes(o)^o).sum()),components=nd.label(o)[1])
def diff(a,b):
    return [int(np.sum((a>0)&(b==0))),int(np.sum((a==0)&(b>0))),int(np.sum((a!=0)&(b!=0)&(a!=b)))]
def run():
    report=dict(stations=stations,parts={})
    fixed=np.zeros((480,241,365),np.uint8)
    for name,a in parts.items():
        p=D/(name+'.txt'); pts=np.array(np.nonzero(a)).T
        np.savetxt(p,np.c_[pts,a[tuple(pts.T)]],fmt='%d',delimiter=',')
        q=metrics(a);q['sha']=hashlib.sha256(p.read_bytes()).hexdigest()
        if len(sys.argv)>1:
            b=np.zeros_like(a)
            x,y,z,c=np.loadtxt(Path(sys.argv[1])/(name+'.txt'),delimiter=',',dtype=int,encoding='utf8').T
            b[x,y,z]=c
            # Exports after assembly also include the linked staircase. Check its exact footprint first.
            stair={'main':'hold-ladder','quarter':'aft-ladder','hold':'bilge-ladder'}.get(name)
            if stair and (Path(sys.argv[1])/(name+'.txt')).read_text(encoding='utf8').find('# link '+stair+' ')>=0:
                mask=parts[stair]>0
                assert np.array_equal(b[mask],parts[stair][mask])
                b[mask]=0
            q['delta']=diff(a,b)
            assert not any(q['delta']), (name,q['delta'])
        report['parts'][name]=q
        if name=='rudder':
            overlap=np.vstack([pts[fixed[pts[:,0],pts[:,1]+side*55,pts[:,2]]>0] for side in (-1,1)])
        else:overlap=pts[fixed[tuple(pts.T)]>0]
        print(name,*list(q.values())[:4],len(overlap),overlap[:2])
        assert not len(overlap),name
        if name!='rudder':fixed[tuple(pts.T)]=a[tuple(pts.T)]
    q=report['fixed']=metrics(fixed)
    print(q)
    assert report['parts']['hull']['components']==1 and not report['parts']['hull']['voids']
    assert q["components"]==1 and not q["mirror"] and not q["voids"]
    sample=H.copy();sample[40,120,68]=0;sample[0,0,0]=1;sample[40,120,69]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
