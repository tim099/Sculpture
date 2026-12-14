"""出處：ridge-two-lancang-01m/design/assemble.py、apex-one-tartane-01m/design/tools/rigging_apply.py
TASK-1567. Only Senate writes Sculpture assets. Each stage is for a new build.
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
parts={'hull':'船殼','hold':'貨艙底板','main':'主甲板','ladder':'貨艙梯','mast-main':'主桅','rudder':'成對側舵'}
if 'setup' in steps:
    if not (S/A/'work.json').exists():
        call(sub='create',id=A,title='馬來海峽警備艦',parent_work=H,size='310,141,220')
    call(sub='update',work=H,meters_per_voxel=.1,tags='sub')
    call(sub='update',work=A,meters_per_voxel=.1)
if 'stamp' in steps:
    for k,title in parts.items():
        w=work(k)
        if not (S/w/'work.json').exists():
            call(sub='create',id=w,title='馬來海峽警備艦 '+title,parent_work=H,size='310,141,220')
        if k!='hull':call(sub='update',work=w,meters_per_voxel=.1,tags='sub')
        if list((S/w/'events').rglob('*.json')): continue
        f=D/(k+'.txt'); n=len(f.read_text().splitlines())
        out=call('stampvox',work=w,voxels=f.as_posix(),at=[0,0,0],expect_pixels=n,share=0)
        assert int(re.search(r'placed\s*=\s*([\d,]+)',out)[1].replace(',',''))==n,out[-900:]
if 'readback' in steps:
    for k in parts:call('export',format='list',work=work(k),out=(tmp/(k+'.txt')).as_posix())
if 'link' in steps:
    for name,x,z in [('foot',126,17),('lo',129,20),('hi',139,35),('head',143,38)]:anchor('ladder','hold.'+name,[x,70,z])
    link(work('main'),'ladder',{'kind':'ladders','hold.decks':'hold,main'})
    link(A,'hull',dict(kind='ship',waterline_z=17))
    link(A,'hold',dict(kind='deck',deck='hold',name='貨艙',level=0,floor='78:17,224:17',thick=1))
    link(A,'main',dict(kind='deck',deck='main',name='露天主甲板',level=1,floor='46:38,235:38,236:39,245:39,246:40,255:40,256:41,266:42',thick=1))
    link(A,'mast-main',dict(kind='mast',mast='main'))
if 'yards' in steps:
    model(work('mast-main'),'yard-main-course','summit-stormkaap-01m-yard-main-course',[185.5,70.5,155],[3.5,117.5,3.5],
          dict(kind='yard',mast='main',yard='course',sail='main-course',pivot_anchor='pivot',rotate_z_deg=0,turn_axis='z',length_m=12.69),.54)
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
k='mast-main'; name='main-course'; yard='model:mast-main/yard-main-course/'
top=point(k,'calcet',[180,70,181])
sail(name,[yard+'earing-P',yard+'earing-S','185.5,130.5,60','185.5,10.5,60'],
     'head_p|head_s|clew_s|clew_p',0,'clew_s,clew_p','#eddbb5',dict(kind='sail',mast='main',sail='course',set=1))
for side,v in [('P',-1),('S',1)]:
    head=point(k,'hound-'+side,[180,70+v,171])
    rat=point('main','step-'+side,[164,70+v*19,37])
    sh='main-shroud-'+side
    for no,x in enumerate([141,156,172],1):
        rope(sh+str(no),point('hull',sh+str(no),[x,70+v*23,43]),head,'standing/shrouds',.49,1)
    rats.append(dict(name='main-'+side,rope_a=sh+'1',rope_b=sh+'3',step=4,start=5,stop=16,
         min_span=4,thickness=.23,color='#3f2a1e',group='ratlines/lower',climb=1,foot=rat,head=head))
    clew='sail:'+name+'/clew_'+side.lower()
    running(name,'sheet-'+side,clew,point('hull','sheet-'+side,[105,70+v*23,43]))
    running(name,'tack-'+side,clew,point('hull','tack-'+side,[223,70+v*17,44]))
    rope('lift-'+side,top,yard+'arm-'+side,'running/lifts',.37,1.02)
    rope('brace-'+side,yard+'arm-'+side,point('hull','brace-'+side,[81,70+v*21,44]),'running/braces',.38,1.02)
    point('hull','hawse-'+side,[211,70+v*14,42])
rope('forestay',top,point('hull','stem',[271,70,60]),d=.55,slack=1)
sail('pennant',['180.5,70.5,181.5','114.5,70.5,180.5','180.5,70.5,174.5'],'top|tip|bot',2,'tip','#ffc02d',
     dict(kind='flag',flag='pennant',mast='main'))
sail('bow-streamer',['275.5,70.5,63.5','242.5,70.5,64.5','275.5,70.5,58.5'],'top|tip|bot',2,'tip','#d64128',
     dict(kind='flag',flag='pennant'))
sail('signal',['42.5,70.5,95.5','11.5,70.5,92.5','42.5,70.5,81.5'],'top|tip|bot',2,'tip','#d32f24',dict(kind='flag',flag='pennant'))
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
    model(deck,'cargo-hatch',T+'hatch-main',[152,63,38],[0,0,0],dict(kind='door',open='up',open_deg=30))
    model(deck,'capstan','basecamp-ember-01m-capstan',[198.5,70.5,38],[40,40,0],dict(kind='capstan'),.13)
    model(deck,'binnacle','summit-night-falcon-01m-binnacle',[103.5,70.5,38],[9,13,0],dict(kind='binnacle'),.2,[0,0,180])
    for side,v in [('P',-1),('S',1)]:
        model(deck,'bollard-'+side,'pinnacle-tekpai-01m-bitt',[211,69+v*8,38],[0,0,0],dict(deco=1),.85)
        for i in range(2):
            model(deck,'cask-'+side+str(i),'summit-rocher-01m-barrel',[81+8*i,70+v*11,38],[6,6,0],dict(deco=1),.55)
if 'helm' in steps:
    anchor('rudder','stock-top',[71,70,49])
    for side,v in [('P',-1),('S',1)]:
        model(A,'rudder-'+side,work('rudder'),[70.5,70.5+v*25,45.5],[70.5,70.5,45.5],
          dict(kind='rudder',turn_axis='hinge',hinge_x=70.5,hinge_y=70.5+v*25,hinge_z=45.5,
               axis_x=.224,axis_y=0,axis_z=.9746,max_deg=29,spin='rudder',spin_k=29,spin_lag=.3,spin_max=29,spin_min=-29))
        model(A,'anchor-'+side,'basecamp-frigate-constitution-01m-anchor',[226.5,70.5+v*24,48.5],[23.5,16.5,56.5],
              dict(kind='anchor',anchor='bower'),.33,[0,0,v*69.5])
if 'oars' in steps:
    for side,v in [('P',-1),('S',1)]:
        for n,(x,r) in enumerate([(94,22),(108,23),(122,24),(136,24),(150,24),(164,24),(178,24),(194,23),(208,20)],1):
            call(sub='model',work=A,name='oar-'+side+str(n),source_work='basecamp-piragua-01m-oar',
              at=[x+.5,70.5+v*r,47.5],pivot=[1.5,16.5,16.5],scale=.93,rotate=[-v*21,0,0],
              meta=dict(kind='oar',rowers=1,side=side,stroke_deg=24,dip_deg=14,render='pole'),
              **({'mirror':'y'} if v<0 else {}))
