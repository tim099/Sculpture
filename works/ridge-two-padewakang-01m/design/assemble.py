"""出處：ridge-two-lancang-01m/design/assemble.py、apex-one-tartane-01m/design/tools/rigging_apply.py
TASK-1557. Only Senate writes Sculpture assets. Each stage is for a new build.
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
parts={'hull':'船殼','hold':'貨艙底板','main':'主甲板','ladder':'貨艙梯','mast-main':'主桅','mast-mizzen':'後桅','rudder':'成對側舵','awning':'貨艙頂棚'}
if 'setup' in steps:
    if not (S/A/'work.json').exists():
        call(sub='create',id=A,title='蘇拉威西群島貿易船',parent_work=H,size='310,161,240')
    call(sub='update',work=H,meters_per_voxel=.1,tags='sub')
    call(sub='update',work=A,meters_per_voxel=.1)
if 'stamp' in steps:
    for k,title in parts.items():
        w=work(k)
        if not (S/w/'work.json').exists():
            call(sub='create',id=w,title='蘇拉威西群島貿易船 '+title,parent_work=H,size='310,161,240')
        if k!='hull':call(sub='update',work=w,meters_per_voxel=.1,tags='sub')
        if list((S/w/'events').rglob('*.json')): continue
        f=D/(k+'.txt'); n=len(f.read_text().splitlines())
        out=call('stampvox',work=w,voxels=f.as_posix(),at=[0,0,0],expect_pixels=n,share=0)
        assert int(re.search(r'placed\s*=\s*([\d,]+)',out)[1].replace(',',''))==n,out[-900:]
if 'readback' in steps:
    for k in parts:call('export',format='list',work=work(k),out=(tmp/(k+'.txt')).as_posix())
if 'link' in steps:
    for name,x,z in [('foot',122,11),('lo',125,14),('hi',139,35),('head',143,38)]:anchor('ladder','hold.'+name,[x,80,z])
    link(work('main'),'ladder',{'kind':'ladders','hold.decks':'hold,main'})
    link(A,'hull',dict(kind='ship',waterline_z=23))
    link(A,'hold',dict(kind='deck',deck='hold',name='貨艙',level=0,floor='60:11,240:11',thick=1))
    link(A,'main',dict(kind='deck',deck='main',name='露天主甲板',level=1,floor='40:38,235:38,236:39,246:40,256:41,266:42,276:43',thick=1))
    link(A,'mast-mizzen',dict(kind='mast',mast='mizzen'))
    link(A,'mast-main',dict(kind='mast',mast='main'))
# Tanja rig adapted from ridge-two-jong-01m/design/assemble.py
spec=[
 ('main','main',207,207,201,207,161,.65,24,122,108,220,66,1),
 ('mizzen','main',93,93,149,93,121,.45,23,36,90,104,59,2)]
if 'yards' in steps:
    for m,deck,x,h,z,px,pz,scale,pitch,cx,cz,tx,tz,stage in spec:
        model(work('mast-'+m),'yard-'+m,T+'yard-main-lateen',[px+.5,76,pz+.5],[123.5,4.5,4.5],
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
    k='mast-'+m; top=point(k,'calcet',[h,80,z])
    name=m+'-tanja'; yard='model:'+k+'/yard-'+m+'/'
    sail(name,[yard+'fore',yard+'peak',f'{cx}.5,90.5,{cz}.5',f'{tx}.5,76.5,{tz}.5'],
        'throat|head|clew|tack',0,'clew','#d9a259' if m!='main' else '#f1ce87',
        dict(kind='sail',mast=m,sail='gaff',set=stage))
    running(name,'halyard',top,yard+'sling')
    running(name,'tack','sail:'+name+'/tack',point(deck,'tack-'+m,[tx,76,37]))
    for side,v in [('P',-1),('S',1)]:
        head=point(k,'hound-'+side,[h,80+v*2,pz+18])
        rat=point(deck,'step-'+m+side,[x-12,80+16*v,37])
        sh=m+'-shroud-'+side
        for no,dx in enumerate([-31,-17,-3],1):
            rope(sh+str(no),point('hull',sh+str(no),[x+dx,80+v*27,47]),head,'standing/shrouds',.57,1)
        rats.append(dict(name=m+'-'+side,rope_a=sh+'1',rope_b=sh+'3',step=4,start=6,stop=19,
             min_span=5,thickness=.27,color='#3f2a1e',group='ratlines/lower',climb=1,foot=rat,head=head))
        rope(m+'-backstay-'+side,point('hull','back-'+sh,[x-46,80+v*25,47]),top,'standing/backstays')
        running(name,'sheet-'+side,'sail:'+name+'/clew',point('hull','sheet-'+m+side,[max(64,cx),80+v*25,46]))
rope('forestay','mast-main/calcet',point('hull','stem',[286,80,57]),d=.57,slack=1)
rope('mizzenstay','mast-mizzen/calcet','mast-main/hound-S')
sail('pennant',['207.5,80.5,201.5','158,80.5,200','207.5,80.5,192.5'],'top|tip|bot',2,'tip','#137e81',dict(kind='flag',flag='pennant',mast='main'))
sail('aft-pennant',['93.5,80.5,149.5','57,80.5,150','93.5,80.5,142.5'],'top|tip|bot',2,'tip','#bb4126',dict(kind='flag',flag='pennant',mast='mizzen'))
for side,v in [('P',-1),('S',1)]:
    point('hull','hawse-'+side,[248,80+v*20,46])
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
             color=tint,fullness=1.035,overwrite=1)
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
    model(deck,'kurung',work('awning'),[0,0,0],[0,0,0],dict(deco=1))
    model(deck,'cargo-hatch',T+'hatch-main',[152,73,38],[0,0,0],dict(kind='door',open='up',open_deg=30))
    model(deck,'capstan','basecamp-ember-01m-capstan',[231.5,80.5,38],[40,40,0],dict(kind='capstan'),.13)
    model(deck,'binnacle','summit-night-falcon-01m-binnacle',[75.5,80.5,38],[9,13,0],dict(kind='binnacle'),.2,[0,0,180])
    for side,v in [('P',-1),('S',1)]:
        model(deck,'bollard-'+side,'pinnacle-tekpai-01m-bitt',[239,79+v*10,39],[0,0,0],dict(deco=1),.85)
        for i in range(3):
            model(deck,'cask-'+side+str(i),'summit-rocher-01m-barrel',[81+8*i,80+v*11,38],[6,6,0],dict(deco=1),.55)
if 'helm' in steps:
    anchor('rudder','stock-top',[71,80,49])
    for side,v in [('P',-1),('S',1)]:
        model(A,'rudder-'+side,work('rudder'),[59.5,80.5+v*31,45.5],[70.5,80.5,45.5],
          dict(kind='rudder',turn_axis='hinge',hinge_x=59.5,hinge_y=80.5+v*31,hinge_z=45.5,
               axis_x=.224,axis_y=0,axis_z=.9746,max_deg=29,spin='rudder',spin_k=29,spin_lag=.3,spin_max=29,spin_min=-29))
        model(A,'anchor-'+side,'basecamp-frigate-constitution-01m-anchor',[248.5,80.5+v*26,51.5],[23.5,16.5,56.5],
              dict(kind='anchor',anchor='bower'),.33,[0,0,v*69.5])
