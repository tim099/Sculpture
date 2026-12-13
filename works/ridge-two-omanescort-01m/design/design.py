"""TASK-1537. 出處：ridge-two-surat-01m/design/design.py
Omani ocean escort, hypothetical Yaʿrubi-era form. 0.1 m voxels, bow +X, keel line y=120.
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
stations=[[55,44,31,87],[62,28,32,87],[70,10,33,86],[78,2,34,85],[100,0,37,84],
          [135,0,40,83],[150,0,41,82],[156,0,42,60],[184,0,43,60],[222,0,44,60],
          [262,0,44,60],[305,0,42,60],[328,1,39,61],[350,3,34,63],
          [370,9,28,65],[385,18,20,68],[400,32,12,72],[414,46,5,74],[421,55,1,80]]
def section(x):
    return [round(np.interp(x,*[np.array(stations)[:,v] for v in (0,i)])) for i in (1,2,3)]
def floor(x):return 50+max(0,(x-322)//8)
H=piece('hull'); A=piece('main'); B=piece('hold'); Q=piece('quarter'); L=piece('hold-ladder'); U=piece('aft-ladder')
G=piece('glass'); R=piece('rudder'); O=np.zeros_like(H,dtype=bool)
for x in range(55,422):
    b,r,h=section(x)
    for z in range(b,h+1):
        f=np.interp((z-b)/max(1,31-b),[0,.07,.2,.35,.55,.8,1],[.04,.26,.52,.71,.87,.96,1])
        if b>=26:f=max(.58,f)
        tumble=round(max(0,z-47)*.095) if x<330 else 0
        w=max(0,round(r*f)-tumble)
        O[x,120-w:121+w,z]=True
skin=O & ~nd.binary_erosion(O,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
for x,y,z in zip(*np.nonzero(skin)):
    h=section(x)[2]
    c=68 if z<=12 else (104,136,104,140)[(z//4)%4]
    if z in [28,29,30,40,41,42,43,44,45,46,47]:c=42
    if z in [31,32,39,48,49]:c=213
    if z>=50:c=68 if x%8<2 else 104
    if z>h-6:c=[213,42,42,213,68][z-h+4]
    if x<=150 and 59<=z<=72:c=42 if z not in (59,72) else 213
    if x>=401:c=213 if z>55 else 68
    H[x,y,z]=c
# Raised stern with paired arch windows, lattice and stepped gilt borders.
for cy in [100,113,127,140]:
    for dy in range(-6,7):
        for z in range(54,71):
            edge=69-max(0,abs(dy)-1)
            y=cy+dy
            if 56<=z<edge and abs(dy)<5 and dy!=0 and z!=62:
                G[55,y,z]=218
                H[55,y,z]=0
            else:H[55,y,z]=213 if z in (54,55,edge,70) or abs(dy)==5 else 104
for x in range(55,150):
    for sign in [-1,1]:
        off=(x-58)%16-8
        for z in range(61,71):
            if max(abs(off),abs(z-66))==4 or abs(off)+abs(z-66) in (0,5):
                ys=np.where(H[x,:,z])[0]
                y=ys[0] if sign<0 else ys[-1]
                H[x,y,z]=213
# Deck floors and longitudinal risers
for x in range(55,422):
    for y in range(70,171):
        z=floor(x)-1
        if O[x,y,z] and not H[x,y,z] and not (212<=x<=233 and 115<=y<=125 or 259<=x<=277 and 114<=y<=126):
            A[x,y,z]=140 if (y-120)%5==0 else 177
            if x>322 and (x-322)%8==0 and not H[x,y,z-1]: A[x,y,z-1]=104
        if x<=150 and O[x,y,73] and not H[x,y,73]:Q[x,y,73]=177 if (y-120)%4 else 140
        if 82<=x<=380 and O[x,y,25] and not H[x,y,25]:B[x,y,25]=136 if (y-120)%4 else 104
# Aft rails, paired posts, sculpted prow and belt strakes.
for y in [90,105,135,150]:
    Q[148:151,y-1:y+2,74:82]=104
    Q[148:151,y-1:y+2,81:83]=213
for y0,y1 in [(90,106),(135,151)]:Q[149,y0:y1,80]=68
for x in range(63,404):
    for z in [31,48]:
        ys=np.where(O[x,:,z])[0]
        if len(ys):
            for y in [ys[0]-1,ys[-1]+1]:H[x,y,z]=213 if z==34 else 68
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
M=mast('main',244,50,307,3.4)
F=mast('fore',333,51,268,3.1,6)
N=mast('mizzen',129,74,221,2.3,-3)
P=piece('bowsprit')
for x in range(361,473):
    z=59+round((x-361)*.26)
    P[x,119:122,z-1:z+2]=68 if x%13<2 else 140
H[P>0]=0
# Clear the staircase up to the quarterdeck and the outer corners of the rail.
H[150:157,112:129,60:85]=0
H[Q>0]=0
H[150,92:149,78:82]=0
H[U>0]=0
# Blue-and-gilt arch over the stern windows, raised stem and paired rail caps.
for y in range(95,146):
    k=abs(y-120)
    for z in range(75,86):
        if H[55,y,z]:H[55,y,z]=213 if k+2*abs(z-80) in (6,7,15,16,24) else 42
for x in range(406,422):
    z=section(x)[2]
    for v in (-1,1):
        y=120+v*section(x)[1]
        H[x,y,z-3:z+1]=42 if x<417 else 213
for x in range(418,422):
    H[x,120,78:84+(x-418)]=213
H[P>0]=0
# Independent rudder and its integral tiller under the quarterdeck.
for z in range(5,57):
    x=round(67-.325*z)
    R[x-2:x+1,118:123,z]=68
    if z<=45:R[x-21:x-2,119:122,z]=42 if z%10 in (0,1) else 104
R[48:108,119:122,54:57]=140
R[101:108,119:122,54:57]=213
# Stationary watertight bearing between the outer rudder stock and the inboard tiller.
H[55,116:125,53:58]=104
H[55,119:122,54:57]=213
G[55,116:125,53:58]=0
R[55,119:122,54:57]=0
# A change in sheer is a step in the rail, never a transverse beam above deck.
for x in range(56,421):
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
        overlap=pts[fixed[tuple(pts.T)]>0]
        print(name,*list(q.values())[:4],len(overlap),overlap[:2])
        assert not len(overlap),name
        if name!='rudder':fixed[tuple(pts.T)]=a[tuple(pts.T)]
    q=report['fixed']=metrics(fixed)
    print(q)
    assert report['parts']['hull']['components']==1 and not report['parts']['hull']['voids']
    assert q["components"]==1 and not q["mirror"] and not q["voids"]
    sample=H.copy();sample[55,120,60]=0;sample[0,0,0]=1;sample[55,120,61]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
