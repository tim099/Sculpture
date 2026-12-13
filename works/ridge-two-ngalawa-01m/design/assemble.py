"""出處：ridge-two-badan-01m/design/assemble.py、apex-one-tartane-01m/design/tools/rigging_apply.py
TASK-1530. Only Senate writes Sculpture assets. Each stage is for a new build.
"""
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
def work(k):return H if k=='hull' else H+'-'+k
def anchor(k,name,at):call(sub='anchor',work=work(k),name=name,at=at,overwrite=1)
def link(w,k,meta):call(sub='link',work=w,name=k,source_work=work(k),at=[0,0,0],meta=meta)
def model(w,name,source,at,pivot,meta,scale=1,rot=[0,0,0]):
    call(sub='model',work=w,name=name,source_work=source,at=at,pivot=pivot,meta=meta,scale=scale,rotate=rot)
parts={'hull':'船殼','main':'主甲板','mast-main':'主桅','rudder':'尾舵與長舵柄'}
if 'stamp' in steps:
    for k,title in parts.items():
        w=work(k)
        if not (S/w/'work.json').exists():
            call(sub='create',id=w,title='恩加拉瓦雙舷外浮材小艇 '+title,parent_work=H,size='164,101,120')
        if k!='hull':call(sub='update',work=w,meters_per_voxel=.1,tags='sub')
        if list((S/w/'events').rglob('*.json')): continue
        f=D/(k+'.txt'); n=len(f.read_text().splitlines())
        out=call('stampvox',work=w,voxels=f.as_posix(),at=[0,0,0],expect_pixels=n,share=0)
        assert int(re.search(r'placed\s*=\s*([\d,]+)',out)[1].replace(',',''))==n,out[-900:]
if 'readback' in steps:
    for k in parts:call('export',format='list',work=work(k),out=(tmp/(k+'.txt')).as_posix())
if 'link' in steps:
    link(A,'hull',dict(kind='ship',waterline_z=5))
    link(A,'main',dict(kind='deck',deck='main',name='艇底踏板',level=0,floor='47:7,116:7',thick=1))
    link(A,'mast-main',dict(kind='mast',mast='main'))
if 'yards' in steps:
    model(work('mast-main'),'yard-main',T+'yard-fore-lateen',
          [94.5,48,50.5],[78.5,4.5,4.5],dict(kind='yard',rig='lateen',mast='main',yard='gaff',sail='main-lateen',
          pivot_anchor='pivot',rotate_y_deg=54,rotate_z_deg=0,turn_axis='z',length_m=8.38,diameter_m=.18),
          .8,[0,54,0])
points={};ropes=[];sails=[];rats=[]
def point(k,name,at):
    points[k,name]=at
    return k+'/'+name
def rope(name,a,b,g='standing/stays',d=.43,slack=1.01,meta=None):
    ropes.append((name,a,b,g,d,slack,meta))
def sail(name,corners,names,bind,free,tint,meta):
    sails.append((name,corners,names,bind,free,tint,meta))
def running(name,p,a,b):
    rope(name+'.'+p,a,b,'running/'+p.split('-')[0]+'s',.37,1.02,dict(kind=p.split('-')[0],sail=name))
yard='model:mast-main/yard-main/'
top=point('mast-main','calcet',[95,50,64])
name='main-lateen'
sail(name,[yard+'fore',yard+'peak','48.5,58.5,20.5','112.5,48.5,18.5'],'throat|head|clew|tack',0,'clew',
     '#f4d699',dict(kind='sail',mast='main',sail='gaff',set=1))
running(name,'tack','sail:'+name+'/tack',point('hull','tack',[114,54,12]))
running(name,'halyard',top,yard+'sling')
for side,v in [('P',-1),('S',1)]:
    rope('shroud-'+side,point('hull','chain-'+side,[65,50+v*11,12]),top,'standing/shrouds',.31,1)
    running(name,'sheet-'+side,'sail:'+name+'/clew',point('hull','sheet-'+side,[50,50+v*5,12]))
    point('hull','hawse-'+side,[111,50+v*5,11])
rope('forestay',top,point('hull','stem',[124,50,14]),d=.32,slack=1)
sail('pennant',['95.5,50.5,64.5','76.5,50.5,63.5','95.5,50.5,60.5'],'top|tip|bot',2,'tip','#d84621',
     dict(kind='flag',flag='pennant',mast='main'))
if 'points' in steps:
    import numpy as np
    grid={k:np.loadtxt(D/(k+'.txt'),delimiter=',',dtype=int)[:,:3] for k in parts}
    for (k,name),at in points.items():
        pts=grid[k]; near=pts[np.argmin(np.sum((pts-at)**2,axis=1))]
        anchor(k,name,near.tolist())
if 'ropes' in steps:
    for name,a,b,g,d,slack,meta in ropes:
        if not a.startswith('sail:') and not b.startswith('sail:'):
            call(sub='rope',work=A,name=name,**{'from':a},to=b,group=g,thickness=d,slack=slack,
                 color='#36251c' if g.startswith('standing') else '#a37e4d',overwrite=1)
if 'rats' in steps:
    for r in rats:call(sub='ratlines',work=A,overwrite=1,**r)
if 'sails' in steps:
    for name,corners,names,bind,free,tint,meta in sails:
        call(sub='sail',work=A,name=name,corners='|'.join(corners),corner_names=names,bind=bind,free=free,
             color=tint,fullness=1.055,overwrite=1)
if 'lines' in steps:
    for name,a,b,g,d,slack,meta in ropes:
        if a.startswith('sail:') or b.startswith('sail:'):
            call(sub='rope',work=A,name=name,**{'from':a},to=b,group=g,thickness=d,slack=slack,color='#ad8556',overwrite=1)
if 'meta' in steps:
    data=[('sail',r[0],r[-1]) for r in sails]+[('rope',r[0],r[-1]) for r in ropes if r[-1]]
    f=tmp/'meta.tsv';f.write_text(''.join(k+'\t'+name+'\t'+val(meta)+'\n' for k,name,meta in data),encoding='utf8')
    call(sub='meta',work=A,file=f.as_posix())
    call(sub='wind',work=A,wind='4.5,-1.5,0',sail_seconds=3)
if 'check' in steps:print(call(sub='ropecheck',work=A)[-680:])

if 'helm' in steps:
    anchor('rudder','stock-top',[39,50,16])
    model(A,'rudder',work('rudder'),[39.5,50.5,0],[39.5,50.5,0],
        dict(kind='rudder',turn_axis='hinge',hinge_x=39.5,hinge_y=50.5,hinge_z=0,axis_x=0,axis_y=0,axis_z=1,
             max_deg=30,spin='rudder',spin_k=30,spin_lag=.3,spin_max=30,spin_min=-30))
    for side,v in [('P',-1),('S',1)]:
        model(A,'anchor-'+side,'basecamp-frigate-constitution-01m-anchor',[111.5,50.5+v*7,13.5],[23.5,16.5,56.5],
              dict(kind='anchor',anchor='bower'),.12,[0,0,v*69.5])
