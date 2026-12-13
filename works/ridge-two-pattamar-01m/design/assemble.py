"""出處：ridge-two-masula-01m/design/assemble.py、apex-one-tartane-01m/design/tools/rigging_apply.py
TASK-1519. Only Senate writes Sculpture assets. Each stage is for a new build.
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
parts={'hull':'船殼','hold':'貨艙底板','main':'主甲板','ladder':'貨艙梯','mast-main':'主桅','mast-mizzen':'後桅','bowsprit':'斜桅','rudder':'尾舵與長舵柄'}
if 'stamp' in steps:
    for k,title in parts.items():
        w=work(k)
        if not (S/w/'work.json').exists():
            call(sub='create',id=w,title='Pattamar '+title,parent_work=H,size='370,141,290')
        if k!='hull':call(sub='update',work=w,meters_per_voxel=.1,tags='sub')
        if list((S/w/'events').rglob('*.json')): continue
        f=D/(k+'.txt'); n=len(f.read_text().splitlines())
        out=call('stampvox',work=w,voxels=f.as_posix(),at=[0,0,0],expect_pixels=n,share=0)
        assert int(re.search(r'placed\s*=\s*([\d,]+)',out)[1].replace(',',''))==n,out[-900:]
if 'readback' in steps:
    for k in parts:call('export',format='list',work=work(k),out=(tmp/(k+'.txt')).as_posix())
if 'link' in steps:
    for name,x,z in [('foot',148,17),('lo',151,20),('hi',161,35),('head',165,38)]:anchor('ladder','hold.'+name,[x,70,z])
    link(work('main'),'ladder',{'kind':'ladders','hold.decks':'hold,main'})
    link(A,'hull',dict(kind='ship',waterline_z=23))
    link(A,'hold',dict(kind='deck',deck='hold',name='貨艙',level=0,floor='90:17,224:17',thick=1))
    link(A,'main',dict(kind='deck',deck='main',name='露天主甲板',level=1,floor='67:38,231:38,241:39,251:40,261:41,271:42,281:43',thick=1))
    for k in ['main','mizzen','bowsprit']:
        link(A,'mast-'+k if k!='bowsprit' else k,dict(kind='mast',mast=k) if k!='bowsprit' else {})

# Raking spars with a one-third sling. Reuse individually anchored lateen yards.
spec=[('main',202,247,222,224.5,128.5,123.5,1.16,55,21.34,163,58,2),
      ('mizzen',126,153,148,139.5,91.5,78.5,1.31,54,13.72,68,55,1)]
if 'yards' in steps:
    for m,x,h,z,px,pz,mid,scale,pitch,length,cx,cz,stage in spec:
        model(work('mast-'+m),'yard-'+m,T+'yard-'+('main' if m=='main' else 'fore')+'-lateen',
            [px,66,pz],[mid,4.5,4.5],dict(kind='yard',rig='lateen',mast=m,yard='gaff',sail=m+'-lateen',
            pivot_anchor='pivot',rotate_y_deg=pitch,rotate_z_deg=0,turn_axis='z',length_m=length,diameter_m=.35),
            scale,[0,pitch,0])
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
for m,x,h,z,px,pz,mid,scale,pitch,length,cx,cz,stage in spec:
    k='mast-'+m; name=m+'-lateen'; yard='model:'+k+'/yard-'+m+'/'
    top=point(k,'calcet',[h,70,z]);foot=point('main','tack-'+m,[260 if m=='main' else 167,68,41 if m=='main' else 37])
    sail(name,[yard+'fore',yard+'peak',f'{cx}.5,69.5,{cz}.5'],'tack|head|clew',0,'clew',
         '#efdbab' if m=='main' else '#ce8543',dict(kind='sail',mast=m,sail='gaff',set=stage))
    running(name,'tack','sail:'+name+'/tack',foot)
    running(name,'halyard',top,yard+'sling')
    for side,v in [('P',-1),('S',1)]:
        head=point(k,'hound-'+side,[h-2,70+v,z-8])
        rat=point('main','step-'+m+side,[x-9,70+23*v,37])
        sh=m+'-shroud-'+side
        for no,dx in enumerate([-23,-10,3],1):
            rope(sh+str(no),point('hull',sh+str(no),[x+dx,70+v*30,44]),head,'standing/shrouds',.49,1)
        rats.append(dict(name=m+'-'+side,rope_a=sh+'1',rope_b=sh+'3',step=4,start=5,stop=16,
             min_span=4,thickness=.23,color='#3f2a1e',group='ratlines/lower',climb=1,foot=rat,head=head))
        running(name,'sheet-'+side,'sail:'+name+'/clew',point('hull','sheet-'+m+side,[cx-6,70+v*30,44]))
jib=point('bowsprit','jib-tack',[336,70,66])
rope('forestay','mast-main/calcet',jib,d=.65,slack=1)
rope('triatic','mast-mizzen/calcet','mast-main/calcet',d=.51)
rope('bobstay',point('hull','stem',[268,70,31]),jib,d=.55)
sail('jib',['266.50,70.50,186.50',jib,'279.5,70.5,65.5'],'head|tack|clew',0,'clew','#ffefcf',
     dict(kind='sail',mast='bowsprit',sail='staysail',set=3))
running('jib','halyard','mast-main/calcet','sail:jib/head')
for side,v in [('P',-1),('S',1)]:
    running('jib','sheet-'+side,'sail:jib/clew',point('hull','jib-'+side,[237,70+v*19,45]))
    point('hull','hawse-'+side,[248,70+v*15,42])
sail('pennant',['247.5,70.5,222.5','215.5,70.5,221.5','246.5,70.5,216.5'],'top|tip|bot',2,'tip','#a53221',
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
    model(deck,'cargo-hatch',T+'hatch-main',[175,63,38],[0,0,0],dict(kind='door',open='up',open_deg=30))
    model(deck,'capstan','basecamp-ember-01m-capstan',[230.5,70.5,38],[40,40,0],dict(kind='capstan'),.13)
    model(deck,'binnacle','summit-night-falcon-01m-binnacle',[103.5,70.5,38],[9,13,0],dict(kind='binnacle'),.2,[0,0,180])
    for side,v in [('P',-1),('S',1)]:
        model(deck,'bollard-'+side,'pinnacle-tekpai-01m-bitt',[242,69+v*10,39],[0,0,0],dict(deco=1),.85)
        for i in range(2):
            model(deck,'cask-'+side+str(i),'summit-rocher-01m-barrel',[110+8*i,70+v*17,38],[6,6,0],dict(deco=1),.55)
if 'helm' in steps:
    anchor('rudder','stock-top',[58,70,49])
    model(A,'rudder',work('rudder'),[71.5,70.5,0],[71.5,70.5,0],
        dict(kind='rudder',turn_axis='hinge',hinge_x=71.5,hinge_y=70.5,hinge_z=0,axis_x=-.2652,axis_y=0,axis_z=.9642,
             max_deg=32,spin='rudder',spin_k=32,spin_lag=.3,spin_max=32,spin_min=-32))
    for side,v in [('P',-1),('S',1)]:
        model(A,'anchor-'+side,'basecamp-frigate-constitution-01m-anchor',[248.5,70.5+v*21,48.5],[23.5,16.5,56.5],
              dict(kind='anchor',anchor='bower'),.3,[0,0,v*69.5])
