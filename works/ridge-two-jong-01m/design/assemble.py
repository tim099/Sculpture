"""出處：ridge-two-surat-01m/design/assemble.py、apex-one-tartane-01m/design/tools/rigging_apply.py
TASK-1538. Only Senate writes Sculpture assets. Each stage is for a new build.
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
    call(sub='model',work=w,name=name,source_work=source,at=at,pivot=pivot,meta=meta,scale=scale,rotate=rot,overwrite=1)
parts={'hull':'船殼','bilge':'艙底走板','hold':'貨艙底板','main':'主甲板','quarter':'艉樓','bilge-ladder':'艙底梯','hold-ladder':'貨艙梯','aft-ladder':'艉樓梯','mast-fore':'前桅','mast-main':'主桅','mast-mizzen':'後桅','bowsprit':'斜桅','rudder':'尾舵與長舵柄'}
if 'stamp' in steps:
    for k,title in parts.items():
        w=work(k)
        if not (S/w/'work.json').exists():
            call(sub='create',id=w,title='爪哇大型遠洋商船 Jong '+title,parent_work=H,size='480,241,365')
        if k!='hull':call(sub='update',work=w,meters_per_voxel=.1,tags='sub')
        if list((S/w/'events').rglob('*.json')): continue
        f=D/(k+'.txt'); n=len(f.read_text().splitlines())
        out=call('stampvox',work=w,voxels=f.as_posix(),at=[0,0,0],expect_pixels=n,share=0)
        assert int(re.search(r'placed\s*=\s*([\d,]+)',out)[1].replace(',',''))==n,out[-900:]
if 'readback' in steps:
    for k in parts:call('export',format='list',work=work(k),out=(tmp/(k+'.txt')).as_posix())
if 'link' in steps:
    for k,points,levels,upper in [
        ('hold-ladder',[(216,26),(219,29),(231,47),(235,50)],'hold,main','main'),
        ('aft-ladder',[(167,50),(164,53),(152,71),(149,74)],'main,quarter','quarter')]:
        for name,(x,z) in zip(('foot','lo','hi','head'),points):anchor(k,'stair.'+name,[x,120,z])
        link(work(upper),k,{'kind':'ladders','stair.decks':levels})
    for name,(x,z) in zip(('foot','lo','hi','head'),[(180,1),(183,4),(195,22),(199,26)]):
        anchor('bilge-ladder','stair.'+name,[x,120,z])
    link(work('hold'),'bilge-ladder',{'kind':'ladders','stair.decks':'bilge,hold'})
    link(A,'bilge',dict(kind='deck',deck='bilge',name='艙底',level=-1,floor='155:1,290:1',thick=1))
    link(A,'hull',dict(kind='ship',waterline_z=36))
    link(A,'hold',dict(kind='deck',deck='hold',name='貨艙',level=0,floor='78:26,395:26',thick=1))
    link(A,'main',dict(kind='deck',deck='main',name='通長主甲板',level=1,floor='56:50,326:50,334:51,350:53,366:55,382:57,398:59,414:61,422:62',thick=1))
    link(A,'quarter',dict(kind='deck',deck='quarter',name='艉樓甲板',level=2,floor='56:74,150:74',thick=1))
    for k in ['main','fore','mizzen']:link(A,'mast-'+k,dict(kind='mast',mast=k))
    link(A,'bowsprit',dict(name='艏斜桅'))
# Mast, deck, foot x, head x/z, sling x/z, scale, pitch, clew, tack, stage.
spec=[
 ('main','main',244,244,256,244,199, .69,26,153,124,264,75,1),
 ('fore','main',348,352,221,351,172, .61,24,271,116,369,78,2),
 ('mizzen','quarter',123,120,207,121,169, .56,23,49,132,138,91,2)]
if 'yards' in steps:
    for m,deck,x,h,z,px,pz,scale,pitch,cx,cz,tx,tz,stage in spec:
        model(work('mast-'+m),'yard-'+m,T+'yard-main-lateen',[px+.5,116,pz+.5],[123.5,4.5,4.5],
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
    k='mast-'+m; top=point(k,'calcet',[h,120,z])
    name=m+'-tanja'; yard='model:'+k+'/yard-'+m+'/'
    sail(name,[yard+'fore',yard+'peak',f'{cx}.5,132.5,{cz}.5',f'{tx}.5,116.5,{tz}.5'],
        'throat|head|clew|tack',0,'clew','#d9a259' if m!='main' else '#f1ce87',
        dict(kind='sail',mast=m,sail='gaff',set=stage))
    running(name,'halyard',top,yard+'sling')
    running(name,'tack','sail:'+name+'/tack',point(deck,'tack-'+m,[tx,116,73 if deck=='quarter' else 49]))
    for side,v in [('P',-1),('S',1)]:
        head=point(k,'hound-'+side,[h,120+v*2,pz+18])
        rat=point(deck,'step-'+m+side,[x-12,120+31*v,73 if deck=='quarter' else 49])
        sh=m+'-shroud-'+side
        for no,dx in enumerate([-31,-17,-3],1):
            rope(sh+str(no),point('hull',sh+str(no),[x+dx,120+v*50,80 if deck=='quarter' else 61]),head,'standing/shrouds',.57,1)
        rats.append(dict(name=m+'-'+side,rope_a=sh+'1',rope_b=sh+'3',step=4,start=6,stop=19,
             min_span=5,thickness=.27,color='#3f2a1e',group='ratlines/lower',climb=1,foot=rat,head=head))
        rope(m+'-backstay-'+side,point('hull','back-'+sh,[x-46,120+v*48,80 if deck=='quarter' else 60]),top,'standing/backstays')
        running(name,'sheet-'+side,'sail:'+name+'/clew',point('hull','sheet-'+m+side,[max(64,cx),120+v*38,80 if deck=='quarter' else 62]))
jib=point('bowsprit','outer',[473,120,87])
rope('forestay','mast-fore/calcet',jib,d=.7,slack=1)
rope('mainstay','mast-main/calcet','mast-fore/hound-S',d=.63)
rope('mizzenstay','mast-mizzen/calcet','mast-main/hound-S',d=.59)
rope('bobstay',point('hull','stem',[410,120,38]),jib,d=.6)
sail('jib',['382.5,120.5,187.5',jib,'397,121,92'],'head|tack|clew',0,'clew','#e6b875',dict(kind='sail',mast='bowsprit',sail='staysail',set=3))
running('jib','halyard','mast-fore/calcet','sail:jib/head')
for side,v in [('P',-1),('S',1)]:
    running('jib','sheet-'+side,'sail:jib/clew',point('hull','jib-'+side,[369,120+v*36,63]))
    point('hull','hawse-'+side,[365,120+v*38,61])
sail('pennant',['244.5,120.5,256.5','181,120.5,253','244.5,120.5,242.5'],'top|tip|bot',2,'tip','#a92a18',dict(kind='flag',flag='pennant',mast='main'))
sail('aft-pennant',['120.5,120.5,207.5','73,120.5,206','120.5,120.5,196.5'],'top|tip|bot',2,'tip','#108076',dict(kind='flag',flag='pennant',mast='mizzen'))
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
    deck=work('main'); upper=work('quarter')
    model(deck,'cargo-hatch',T+'hatch-main',[258,113,50],[0,0,0],dict(kind='door',open='up',open_deg=30))
    model(deck,'capstan','basecamp-ember-01m-capstan',[306.5,120.5,50],[40,40,0],dict(kind='capstan'),.22)
    model(deck,'cutter','basecamp-ember-01m-boat',[191,96,50],[90,26,0],dict(kind='boat',boat='cutter',length_m=5.04),.28)
    model(upper,'binnacle','summit-night-falcon-01m-binnacle',[101.5,120.5,74],[9,13,0],dict(kind='binnacle'),.34,[0,0,180])
    for side,v in [('P',-1),('S',1)]:
        model(upper,'lantern-'+side,'gura-tridente-01m-lantern',[80.5,120.5+22*v,74],[8.5,8.5,0],dict(kind='light',light_color='#ffad4f'),.4)
        model(deck,'bollard-'+side,'pinnacle-tekpai-01m-bitt',[360,119+v*24,53],[0,0,0],dict(deco=1),1)
        for i in range(5):
            model(deck,'cask-'+side+str(i),'summit-rocher-01m-barrel',[253+10*i,120+v*29,50],[6,6,0],dict(deco=1),.71)
if 'helm' in steps:
    anchor('rudder','stock-top',[113,120,81])
    anchor('rudder','spin-a',[109,120,70])
    for side,v in [('P',-1),('S',1)]:
        model(A,'rudder-'+side,work('rudder'),[109.5,120.5+v*55,70.5],[109.5,120.5,70.5],
              dict(kind='rudder',turn_axis='hinge',hinge_x=109.5,hinge_y=120.5+v*55,hinge_z=70.5,axis_x=.3714,axis_y=0,axis_z=.9285,
                   max_deg=29,spin='rudder',spin_k=29,spin_lag=.3,spin_max=29,spin_min=-29))
        model(A,'anchor-'+side,'basecamp-frigate-constitution-01m-anchor',[365.5,120.5+v*51,65.5],[23.5,16.5,56.5],
              dict(kind='anchor',anchor='bower'),.52,[0,0,v*65])
