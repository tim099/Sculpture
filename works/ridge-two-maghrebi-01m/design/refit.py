from pathlib import Path
import sys,json,subprocess,re,time
D=Path(__file__).resolve().parent; S=D.parents[1]
H=D.parent.name; A=H+'-assembly'; T='apex-one-tartane-01m-'
tmp=Path(sys.argv[1]); steps=sys.argv[2:]
sys.stdout.reconfigure(encoding='utf8',line_buffering=True)
def val(v):
    if type(v) is dict:return json.dumps(v,separators=(',',':'),ensure_ascii=False)
    if type(v) in [list,tuple]:return ','.join(map(str,v))
    return str(v)
def call(op='work',**args):
    cmd=['senate','cmd','sculpture','--arg','op='+op,'--arg','persona=ridge-two']
    for k,v in args.items():cmd+=['--arg',k+'='+val(v)]
    for i in range(3):
        r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace')
        if not r.returncode:break
        if 'IOException' not in r.stdout:break
        time.sleep(2)
    print(op,args.get('sub',''),args.get('name',args.get('work',args.get('id',''))),r.returncode)
    if r.returncode:raise RuntimeError(r.stdout[-1300:])
    return r.stdout
# TASK-1570. Helper adapted from ridge-two-maluku-01m/design/assemble.py.
# Refit apex-one-tartane-01m-assembly at origin. Replace only the old nameboard.
# Original 25x11 stern recess at 85,84,33. RGB332 teal, ivory and ochre.
import numpy as np
source=np.loadtxt(tmp/'source.txt',delimiter=',',dtype=int,encoding='utf8')
def part(k,sz,pts,locations):
    w=H+'-'+k
    f=D/(k+'.txt')
    f.write_text(''.join('%d,%d,%d,%d\n'%(*p,c) for p,c in sorted(pts.items())),encoding='utf8')
    if not (S/w/'work.json').exists():
        call(sub='create',id=w,title='北非式塔爾塔納 '+k,parent_work=H,size=sz)
        call(sub='update',work=w,meters_per_voxel=.1,tags='sub')
        call('stampvox',work=w,voxels=f.as_posix(),at=[0,0,0],expect_pixels=len(pts),share=0)
    call('export',format='list',work=w,out=(tmp/f.name).as_posix())
    assert dict((tuple(row[:3]),row[3]) for row in np.loadtxt(tmp/f.name,delimiter=',',dtype=int,encoding='utf8'))==pts
    for i,at in enumerate(locations):
        if k=='bales':
            x,y,z=at
            a=source[(source[:,0]>=x)&(source[:,0]<x+14)&(source[:,1]>=y)&(source[:,1]<y+6)]
            assert len(a[a[:,2]==23])==84 and not len(a[(a[:,2]>=24)&(a[:,2]<32)])
        if k in steps:call(sub='model',work=H,name=k+str(i),source_work=w,at=at,pivot=[0,0,0],meta=dict(deco=1))
if 'check' in steps:
    call('export',format='list',work=H,out=(tmp/'variant.txt').as_posix())
    a=np.loadtxt(tmp/'variant.txt',delimiter=',',dtype=int,encoding='utf8')
    assert np.array_equal(source[:,:3],a[:,:3])
    print('changed',sum(source[:,3]!=a[:,3]))
    print(call(sub='ropecheck',work=H)[-420:])
p={}
for y in range(25):
 for z in range(11):
    d=min(abs(y-c) for c in (4,12,20))+abs(z-5)
    p[1,y,z]=14
    if z in (0,10) or y in (0,24) or d in (0,1,3):p[0,y,z]=244 if d!=3 else 254
part('lozenges',[2,25,11],p,[[85,84,33]])
p={}
for x in range(14):
 for y in range(6):
  for z in range(6):
    if (x%7 in (0,6))+(y in (0,5))+(z in (0,5))>=2:continue
    p[x,y,z]=104 if x%7 in (1,5) or y==3 else (213 if x<7 else 254)
part('bales',[14,6,6],p,[[177,77,24],[177,110,24]])