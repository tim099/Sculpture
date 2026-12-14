"""出處：ridge-two-badan-01m/design/assemble.py、apex-one-tartane-01m/design/tools/rigging_apply.py
TASK-1559. Only Senate writes Sculpture assets. Each stage is for a new build.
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
    for i in range(2):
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
parts={'hull':'船殼','hold':'貨艙底板','main':'主甲板','ladder':'貨艙梯','mast-main':'主桅','rudder':'尾舵與長舵柄'}
if 'stamp' in steps:
    for k,title in parts.items():
        w=work(k)
        if not (S/w/'work.json').exists():
            call(sub='create',id=w,title='馬來小型沿岸貨船 '+title,parent_work=H,size='270,111,230')
        if k!='hull':call(sub='update',work=w,meters_per_voxel=.1,tags='sub')
        if list((S/w/'events').rglob('*.json')): continue
        f=D/(k+'.txt'); n=len(f.read_text().splitlines())
        out=call('stampvox',work=w,voxels=f.as_posix(),at=[0,0,0],expect_pixels=n,share=0)
        assert int(re.search(r'placed\s*=\s*([\d,]+)',out)[1].replace(',',''))==n,out[-900:]
if 'readback' in steps:
    for k in parts:call('export',format='list',work=work(k),out=(tmp/(k+'.txt')).as_posix())
if 'link' in steps:
    for name,x,z in [('foot',98,7),('lo',101,10),('hi',109,22),('head',112,25)]:anchor('ladder','hold.'+name,[x,55,z])
    link(work('main'),'ladder',{'kind':'ladders','hold.decks':'hold,main'})
    link(A,'hull',dict(kind='ship',waterline_z=15))
    link(A,'hold',dict(kind='deck',deck='hold',name='貨艙',level=0,floor='68:7,157:7',thick=1))
    link(A,'main',dict(kind='deck',deck='main',name='露天主甲板',level=1,floor='48:25,182:25',thick=1))
    link(A,'mast-main',dict(kind='mast',mast='main'))

# Single inclined quadrilateral sail, rig adapted from ridge-two-padewakang-01m
spec=[('main','main',135,139,145,138,114,.54,25,71,68,148,40,1)]
if 'yards' in steps:
    for m,deck,x,h,z,px,pz,scale,pitch,cx,cz,tx,tz,stage in spec:
        model(work('mast-'+m),'yard-'+m,T+'yard-main-lateen',[px+.5,51,pz+.5],[123.5,4.5,4.5],
          dict(kind='yard',rig='lateen',mast=m,yard='gaff',sail=m+'-tanja',pivot_anchor='pivot',
               rotate_y_deg=pitch,rotate_z_deg=0,turn_axis='z',length_m=round(18.4*scale,2),diameter_m=.34),
          scale,[0,pitch,0])
points={};ropes=[];sails=[];rats=[]
def point(k,name,at):
    points[k,name]=at
    return k+'/'+name
def rope(name,a,b,g='standing/stays',d=.53,slack=1.01,meta=None):
    ropes.append((name,a,b,g,d,slack,meta))
def sail(name,corners,names,bind,free,tint,meta):
    sails.append((name,corners,names,bind,free,tint,meta))
def running(name,p,a,b):
    rope(name+'.'+p,a,b,'running/'+p.split('-')[0]+'s',.47,1.015,dict(kind=p.split('-')[0],sail=name))
for m,deck,x,h,z,px,pz,scale,pitch,cx,cz,tx,tz,stage in spec:
    k='mast-'+m; top=point(k,'calcet',[h,55,z])
    name=m+'-tanja'; yard='model:'+k+'/yard-'+m+'/'
    sail(name,[yard+'fore',yard+'peak',f'{cx}.5,62.5,{cz}.5',f'{tx}.5,51.5,{tz}.5'],
        'throat|head|clew|tack',0,'clew','#d9a259' if m!='main' else '#f3deac',
        dict(kind='sail',mast=m,sail='gaff',set=stage))
    running(name,'halyard',top,yard+'sling')
    running(name,'tack','sail:'+name+'/tack',point(deck,'tack-'+m,[tx,51,24]))
    for side,v in [('P',-1),('S',1)]:
        head=point(k,'hound-'+side,[h-1,55+v,z-8])
        rat=point('main','step-'+m+side,[x-9,55+13*v,24])
        sh=m+'-shroud-'+side
        for no,dx in enumerate([-23,-10,3],1):
            rope(sh+str(no),point('hull',sh+str(no),[x+dx,55+v*18,31]),head,'standing/shrouds',.49,1)
        rats.append(dict(name=m+'-'+side,rope_a=sh+'1',rope_b=sh+'3',step=4,start=5,stop=16,
             min_span=4,thickness=.23,color='#3f2a1e',group='ratlines/lower',climb=1,foot=rat,head=head))
        running(name,'sheet-'+side,'sail:'+name+'/clew',point('hull','sheet-'+m+side,[cx+5,55+v*13,35]))
rope('forestay','mast-main/calcet',point('hull','stem',[192,55,39]),d=.52,slack=1)
for side,v in [('P',-1),('S',1)]:
    point('hull','hawse-'+side,[164,55+v*10,29])
sail('pennant',['139.5,55.5,145.5','106.5,55.5,143.5','139.5,55.5,139.5'],'top|tip|bot',2,'tip','#cb382c',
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

if 'fit' in steps:
    deck=work('main')
    model(deck,'cargo-hatch',T+'hatch-main',[114,50,25],[0,0,0],dict(kind='door',open='up',open_deg=30),.72)
    for side,v in [('P',-1),('S',1)]:
        model(deck,'bollard-'+side,'pinnacle-tekpai-01m-bitt',[157,54+v*6,25],[0,0,0],dict(deco=1),.6)
        for i in range(2):
            model(deck,'cask-'+side+str(i),'summit-rocher-01m-barrel',[82+8*i,55+v*12,25],[6,6,0],dict(deco=1),.47)
if 'helm' in steps:
    anchor('rudder','stock-top',[32,55,34])
    model(A,'rudder',work('rudder'),[51.5,55.5,0],[51.5,55.5,0],
        dict(kind='rudder',turn_axis='hinge',hinge_x=51.5,hinge_y=55.5,hinge_z=0,axis_x=-.4952,axis_y=0,axis_z=.8688,
             max_deg=30,spin='rudder',spin_k=30,spin_lag=.3,spin_max=30,spin_min=-30))
    for side,v in [('P',-1),('S',1)]:
        model(A,'anchor-'+side,'basecamp-frigate-constitution-01m-anchor',[164.5,55.5+v*16,34.5],[23.5,16.5,56.5],
              dict(kind='anchor',anchor='bower'),.23,[0,0,v*69.5])
