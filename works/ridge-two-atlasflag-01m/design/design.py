"""TASK-1579. Atlas flagship, a game design based on ridge-two-polacca-01m.
0.1 m voxels, bow +X, keel at y=120. Red and gold stern gallery and pavilion.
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
stations=[[55,44,32,84],[62,28,34,84],[70,10,37,84],[78,2,40,84],[100,0,43,83],
          [135,0,45,81],[150,0,46,81],[156,0,46,59],[184,0,47,59],[222,0,48,59],
          [278,0,48,59],[313,0,45,59],[340,0,40,60],[358,3,34,62],
          [376,11,28,65],[391,28,17,69],[399,41,8,74],[403,51,1,79]]
def section(x):
    return [round(np.interp(x,*[np.array(stations)[:,v] for v in (0,i)])) for i in (1,2,3)]
def floor(x):return 50+max(0,(x-322)//8)
H=piece('hull'); A=piece('main'); B=piece('hold'); Q=piece('quarter'); L=piece('hold-ladder'); U=piece('aft-ladder')
G=piece('glass'); R=piece('rudder'); O=np.zeros_like(H,dtype=bool)
for x in range(55,404):
    b,r,h=section(x)
    for z in range(b,h+1):
        f=np.interp((z-b)/max(1,34-b),[0,.07,.2,.35,.55,.8,1],[.03,.26,.54,.74,.9,.98,1])
        if b>=26:f=max(.58,f)
        tumble=round(max(0,z-47)*.095) if x<330 else 0
        w=max(0,round(r*f)-tumble)
        O[x,120-w:121+w,z]=True
skin=O & ~nd.binary_erosion(O,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
for x,y,z in zip(*np.nonzero(skin)):
    h=section(x)[2]
    c=68 if z<=12 else (104,136,104,140)[(z//4)%4]
    if z in [31,32,33,45,46,47]:c=208
    if z in [34,35,48,49]:c=213
    if z>=50:c=68 if x%8<2 else 104
    if z>h-6:c=[213,208,208,213,68][z-h+4]
    if x<=150 and 61<=z<=70:c=42 if z not in (61,70) else 213
    if 36<=z<=44:
        d=abs((x-55)%16-8)+abs(z-40)
        c=213 if d in (0,4) else 208 if d<4 else 68
    if x>=393:c=213 if z>55 else 68
    H[x,y,z]=c
# Raised stern with paired arch windows, lattice and stepped gilt borders.
for cy in [99,113,127,141]:
    for dy in range(-6,7):
        for z in range(54,71):
            edge=70-abs(dy)
            y=cy+dy
            if 56<=z<edge and abs(dy)<5 and dy!=0 and z!=62:
                G[55,y,z]=218
                H[55,y,z]=0
            else:H[55,y,z]=213 if z in (54,55,edge,70) or abs(dy)==5 else 104
for x in range(55,150):
    for sign in [-1,1]:
        off=(x-56)%18-9
        for z in range(61,71):
            if max(abs(off),abs(z-66))==3 or abs(off)+abs(z-66)==4:
                ys=np.where(H[x,:,z])[0]
                y=ys[0] if sign<0 else ys[-1]
                H[x,y,z]=213
# Deck floors and longitudinal risers
for x in range(55,404):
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
for x in range(63,393):
    for z in [34,48]:
        ys=np.where(O[x,:,z])[0]
        if len(ys):
            for y in [ys[0]-1,ys[-1]+1]:H[x,y,z]=213 if z==34 else 208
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
M=mast('main',244,50,331,3.6)
F=mast('fore',333,51,281,3.1,6)
N=mast('mizzen',129,74,202,2.3,-3)
P=piece('bowsprit')
for x in range(361,466):
    z=59+round((x-361)*.27)
    P[x,119:122,z-1:z+2]=68 if x%13<2 else 140
H[P>0]=0
# Clear the staircase up to the quarterdeck and the outer corners of the rail.
H[150:157,112:129,60:85]=0
H[Q>0]=0
H[150,92:149,78:82]=0
H[U>0]=0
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
for x in range(56,403):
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
# Pair of catheads rests on the top of the rail, leaving the anchor rings free.
cat=[]
for sign in (-1,1):
    for x in range(364,367):
        for j in range(32,45):
            for z in range(64,66):
                y=120+sign*j
                assert not H[x,y,z]
                c=244 if j in (35,43) else 104
                H[x,y,z]=c
                cat.append(f'{x},{y},{z},{c}')
(D/'catheads.txt').write_text('\n'.join(cat)+'\n')
# Four-post shade on the quarterdeck, clear of the tiller, lights and mizzen.
C=piece('canopy',118)
for x in (72,101):
    for y in (97,143):
        assert Q[x,y,73]
        C[x-1:x+2,y-1:y+2,74:102]=104
        C[x-1:x+2,y-1:y+2,93:96]=213
    C[x,97:144,97]=213
for x in range(68,106):
    for y in range(93,148):
        edge=min(x-68,105-x,y-93,147-y)
        z=99+min(edge,15)*2//3
        C[x,y,z-1:z+1]=213 if edge in (0,4,14) else 208 if (abs(y-120)//6)%2 else 68
        if edge==0:
            C[x,y,94+(x+abs(y-120))%3:99]=208
            C[x,y,94+(x+abs(y-120))%3]=213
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
        if name not in ('rudder','canopy'):fixed[tuple(pts.T)]=a[tuple(pts.T)]
    q=report['fixed']=metrics(fixed)
    print(q)
    assert report['parts']['hull']['components']==1 and not report['parts']['hull']['voids']
    assert q["components"]==1 and not q["mirror"] and not q["voids"]
    sample=H.copy();sample[55,120,60]=0;sample[0,0,0]=1;sample[55,120,61]=1
    assert diff(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if __name__=='__main__':run()
