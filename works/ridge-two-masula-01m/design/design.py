"""Masula, TASK-1515. 0.1 m, +X bow, y=60 keel line, waterline 5."""
from pathlib import Path
import numpy as np, json, hashlib, sys
from scipy import ndimage as nd
D=Path(__file__).resolve().parent
# X, bottom z, chine radius, sheer radius, sheer z. Design stations, not surveyed offsets.
ST=[[20,8,0,0,17],[24,4,1,4,15],[30,2,3,8,13],[39,0,6,11,11],
    [52,0,8,13,11],[84,0,8,13,11],[100,0,7,12,11],[108,1,5,10,12],
    [116,3,2,6,15],[121,6,1,2,18],[123,9,0,0,20]]
pairs=[40,54,68,82,98]
shape=(144,121,32)
outer=np.zeros(shape,bool)
sections={}
for x in range(20,124):
    b,l,u,h=[round(np.interp(x,*[np.array(ST)[:,j] for j in (0,i)])) for i in range(1,5)]
    sections[x]=(b,l,u,h)
    for z in range(b,h+1):
        w=round(l+(u-l)*(z-b)/(h-b))
        outer[x,60-w:61+w,z]=True
# One closed layer on the sides and underside. No lid.
kernel=nd.generate_binary_structure(3,1)
kernel[1,1,2]=False
skin=outer & ~nd.binary_erosion(outer,kernel)
# Seal stair steps so planks are face-connected, even at sharply flared ends.
skin |= outer & ~nd.binary_erosion(outer,np.pad(np.ones((3,3,2),bool),[(0,0),(0,0),(0,1)]))
H=np.zeros(shape,np.uint8)
T=np.zeros_like(H)
for x,y,z in zip(*np.where(skin)):
    b,l,u,h=sections[x]
    tint=68 if z<4 else (136,104,136,140)[(z//2)%4]
    # Stitched ochre bindings, dark wales, indigo wash and ivory trim.
    if z>=4 and (x+(z//3)%2)%5==0: tint=213
    if z==h-2: tint=42
    if z==h-1: tint=218
    if z==h: tint=68 if x%7 else 177
    if x in (20,21,122,123): tint=104 if z<h-2 else 208
    H[x,y,z]=tint
def plank(x,z,c):
    for y in range(47,74):
        if outer[x,y,z] and not H[x,y,z]: T[x,y,z]=c
for x in range(32,112):
    for y in range(52,69):
        if outer[x,y,2] and not H[x,y,2]: T[x,y,2]=136 if abs(y-60)%4==2 else 177
for x in range(26,37): plank(x,8,140 if x%3 else 104)
for x in range(108,117): plank(x,8,140 if x%3 else 104)
for i in pairs:
    for x in range(i-1,i+2): plank(x,8,213 if x==i else 177)
    for y in (55,65):
        for z in range(3,8):
            if not H[i,y,z]: T[i,y,z]=104
# narrow tie beams, leave the middle passage open
for x in (37,90,106):
    for y in range(48,73):
        if abs(y-60)>3 and outer[x,y,7] and not H[x,y,7]: T[x,y,7]=104
# Removable center boards and limbers keep the bilge open. Aisle runs between paired seats.
T[36:108,58:63,8]=0
T[34:109:9,60,2]=0
T[32:35,59:62,8]=0
T[110:113,59:62,8]=0
def report(a):
    occ=a>0
    return dict(voxels=int(occ.sum()),components=nd.label(occ)[1],voids=int((nd.binary_fill_holes(occ)^occ).sum()),mirror=int((a!=a[:,::-1,:]).sum()))
def save(name,a):
    data=''.join('%d,%d,%d,%d\n'%(x,y,z,a[x,y,z]) for x,y,z in zip(*np.where(a))).encode()
    (D/(name+'.txt')).write_bytes(data)
    return hashlib.sha256(data).hexdigest()
def compare(a,b):
    return [int(np.sum((a>0)&(b==0))),int(np.sum((a==0)&(b>0))),int(np.sum((a>0)&(b>0)&(a!=b)))]
def read(file):
    a=np.zeros(shape,np.uint8)
    x,y,z,c=np.loadtxt(file,encoding='utf8',delimiter=',',dtype=int).T
    a[x,y,z]=c
    return a
def oars(path):
    points=np.loadtxt(path,encoding='utf8',delimiter=',')[:,:3]+.5
    out=[]
    occ=H|T
    for n,x in enumerate(pairs,1):
        for side,sign in [('P',-1),('S',1)]:
            y=60.5+sign*sections[x][2]
            pos=[x+.5,y,13.25]
            rot=-5.4
            def move(pts,stroke,dip,drop=0):
                a,b,c=((pts-[1.5,16.5,16.5])*.5).T
                r,t=np.radians([rot+dip,stroke])
                u=b*np.cos(r)-c*np.sin(r)
                return np.array([pos[0]+a*np.cos(t)-u*np.sin(t),y+sign*(a*np.sin(t)+u*np.cos(t)),pos[2]-drop+b*np.sin(r)+c*np.cos(r)]).T
            def hits(drop):
                frames=np.array([move(points,q,d,drop) for q in range(-26,27,2) for d in range(0,13,2)])
                ix=np.floor(frames).astype(int).reshape(-1,3)
                return int(np.count_nonzero(occ[tuple(ix.T)]))
            seat,blade=move(np.array([[1.5,3.5,8.5],[1.5,66.5,4.5]]),0,0)
            i,j,k=np.floor(seat).astype(int)
            assert T[i,j,8] and not occ[i,j,9:23].any(), (i,j,k)
            out.append(dict(name='oar-'+side+str(n),side=side,at=pos,rotate=[sign*rot,0,0],
                         bladeZ=round(float(blade[2]),3),seat=seat.round(2).tolist(),hits=hits(0),control=hits(3)))
    return out
if __name__=='__main__':
    info={'sections':ST,'stations':pairs,'hull':report(H),'complete':report(H|T),'overlap':int(np.sum((H*T.astype(int))>0))}
    for name,a in [('hull',H),('deck',T)]:
        info[name+'Sha']=save(name,a)
        if '--readback' in sys.argv:
            info[name+'Delta']=compare(a,read(Path(sys.argv[1])/(name+'-actual.txt')))
            assert not any(info[name+'Delta'])
    info['oars']=oars(Path(sys.argv[1])/'oar.txt')
    print(info['hull'],info['complete'],info['overlap'],[(o['name'],o['hits'],o['control']) for o in info['oars']])
    assert len(info['oars'])==10
    assert all(o['hits']==0 and o['control']>0 and o['bladeZ']<5 for o in info['oars'])
    for port,starboard in zip(info['oars'][::2],info['oars'][1::2]):
        assert port['side']=='P' and starboard['side']=='S'
        assert np.allclose(port['at'],np.array(starboard['at'])*[1,-1,1]+[0,121,0])
        assert port['rotate'][0]==-starboard['rotate'][0]
    assert all(info[k]['voids']==info[k]['mirror']==0 for k in ('hull','complete'))
    assert info['hull']['components']==1 and info['complete']['components']==1 and info['overlap']==0
    sample=H.copy();sample[74,60,0]=0;sample[74,60,16]=99;sample[75,60,0]=1
    assert compare(H,sample)==[1,1,1]
    (D/'plan.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
