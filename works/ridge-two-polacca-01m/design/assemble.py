"""出處：ridge-two-surat-01m/design/assemble.py、apex-one-tartane-01m/design/tools/rigging_apply.py
TASK-1571. Only Senate writes Sculpture assets. Each stage is for a new build.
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
parts={'hull':'船殼','hold':'貨艙底板','main':'主甲板','quarter':'艉樓','glass':'艉窗','bilge-ladder':'艙底梯','hold-ladder':'貨艙梯','aft-ladder':'艉樓梯','mast-fore':'前桅','mast-main':'主桅','mast-mizzen':'後桅','bowsprit':'斜桅','rudder':'尾舵與長舵柄'}
if 'stamp' in steps:
    for k,title in parts.items():
        w=work(k)
        if not (S/w/'work.json').exists():
            call(sub='create',id=w,title='馬格里布波拉卡 '+title,parent_work=H,size='480,241,365')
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
    link(work('hold'),'bilge-ladder',dict(kind='ladders'))
    link(A,'hull',dict(kind='ship',waterline_z=34))
    link(A,'glass',dict(material='glass'))
    link(A,'hold',dict(kind='deck',deck='hold',name='貨艙',level=0,floor='82:26,380:26',thick=1))
    link(A,'main',dict(kind='deck',deck='main',name='通長主甲板',level=1,floor='56:50,326:50,334:51,350:53,366:55,382:57,398:59',thick=1))
    link(A,'quarter',dict(kind='deck',deck='quarter',name='艉樓甲板',level=2,floor='56:74,150:74',thick=1))
    for k in ['main','fore','mizzen']:link(A,'mast-'+k,dict(kind='mast',mast=k))
    link(A,'bowsprit',dict(name='艏斜桅'))
# name: X position, foot deck, lower yard z, upper yard z, top x and z
masts={'main':(244,'main',190,291,244,331),'fore':(333,'main',149,0,345,281),'mizzen':(129,'quarter',137,0,126,202)}
# x,y,z of pivot at this scale, source radius, length and scale
yards={'main-course':([251,120.5,190],117,235,.935),
       'main-topsail':([251,120.5,291],61,123,1.16)}
if 'yards' in steps:
    model(work('mast-fore'),'yard-fore',T+'yard-main-lateen',[338,114,149],[123.5,4.5,4.5],
          dict(kind='yard',rig='lateen',mast='fore',yard='gaff',sail='fore-lateen',pivot_anchor='pivot',
          rotate_y_deg=55,rotate_z_deg=0,turn_axis='z',length_m=21.16,diameter_m=.4),1.15,[0,55,0])
    for n,(at,y,l,scale) in yards.items():
        m,role=n.split('-'); d=3.5 if role=='course' else 2.5
        model(work('mast-'+m),'yard-'+n,'summit-stormkaap-01m-yard-'+n,at,[d,y+.5,d],
              dict(kind='yard',mast=m,yard=role,sail=n,pivot_anchor='pivot',rotate_z_deg=0,turn_axis='z',length_m=round(l*scale*.1,2)),scale)
    model(work('mast-mizzen'),'yard-mizzen',T+'yard-main-lateen',[128,115,137],[123.5,4.5,4.5],
          dict(kind='yard',rig='lateen',mast='mizzen',yard='gaff',sail='mizzen-lateen',pivot_anchor='pivot',
          rotate_y_deg=42,rotate_z_deg=0,turn_axis='z',length_m=16.56,diameter_m=.32),.9,[0,42,0])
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
for m,(x,deck,low,high,h,z) in masts.items():
    k='mast-'+m; top=point(k,'calcet',[h,120,z])
    for side,v in [('P',-1),('S',1)]:
        # Step onto the weather deck, ratlines terminate at the lower masthead.
        head=point(k,'hound-'+side,[x,120+v*2,low+18])
        rat=point(deck,'step-'+m+side,[x-12,120+34*v,73 if deck=='quarter' else 49])
        sh=m+'-shroud-'+side
        for no,dx in enumerate([-31,-17,-3],1):
            rope(sh+str(no),point('hull',sh+str(no),[x+dx,120+v*50,80 if deck=='quarter' else 57]),head,'standing/shrouds',.57,1)
        rats.append(dict(name=m+'-'+side,rope_a=sh+'1',rope_b=sh+'3',step=4,start=6,stop=19,
             min_span=5,thickness=.27,color='#3f2a1e',group='ratlines/lower',climb=1,foot=rat,head=head))
        rope(m+'-backstay-'+side,point('hull','back-'+sh,[x-49,120+v*48,80 if deck=='quarter' else 57]),top,'standing/backstays')
    if m!='main':continue
    for role in ['course','topsail']:
        n=m+'-'+role; lower=role=='course'
        pos,y,_,scale=yards[n]
        yard='model:'+k+'/yard-'+n+'/'
        half=(84 if m=='main' else 70) if lower else (95 if m=='main' else 78)
        bot=(82 if m=='main' else 77) if lower else low+8
        u=(250 if m=='main' else 341)
        sail(n,[yard+'earing-P',yard+'earing-S',f'{u},{120.5+half},{bot}',f'{u},{120.5-half},{bot}'],
             'head_p|head_s|clew_s|clew_p',0,'clew_s,clew_p','#f5ddb0' if lower else '#fff1ce',
             dict(kind='sail',mast=m,sail=role,set=2 if lower else 1))
        for side,v in [('P',-1),('S',1)]:
            clew='sail:'+n+'/clew_'+side.lower()
            if lower:
                running(n,'sheet-'+side,clew,point('hull',n+'-sheet-'+side,[x-70,120+v*47,57]))
                running(n,'tack-'+side,clew,point('hull',n+'-tack-'+side,[x+36,120+v*46,57]))
            else:running(n,'sheet-'+side,clew,'model:'+k+'/yard-'+m+'-course/earing-'+side)
            rope(n+'-lift-'+side,top if not lower else k+'/hound-'+side,yard+'arm-'+side,'running/lifts',.37,1.02)
yard='model:mast-fore/yard-fore/'
sail('fore-lateen',[yard+'fore',yard+'peak','268,113,80'],'tack|head|clew',0,'clew','#f4cb90',dict(kind='sail',mast='fore',sail='gaff',set=1))
running('fore-lateen','halyard','mast-fore/calcet',yard+'sling')
running('fore-lateen','tack','sail:fore-lateen/tack',point('hull','fore-tack',[389,114,66]))
for side,v in [('P',-1),('S',1)]:
    running('fore-lateen','sheet-'+side,'sail:fore-lateen/clew',point('hull','fore-sheet-'+side,[257,120+v*45,57]))
yard='model:mast-mizzen/yard-mizzen/'
sail('mizzen-lateen',[yard+'fore',yard+'peak','58,118,95'],'tack|head|clew',0,'clew','#f4cb90',dict(kind='sail',mast='mizzen',sail='gaff',set=2))
running('mizzen-lateen','halyard','mast-mizzen/calcet',yard+'sling')
running('mizzen-lateen','tack','sail:mizzen-lateen/tack',point('main','miz-tack',[177,121,49]))
jib=point('bowsprit','outer',[464,120,87])
rope('forestay','mast-fore/calcet',jib,d=.7,slack=1)
rope('mainstay','mast-main/calcet','mast-fore/hound-S',d=.63)
rope('mizzenstay','mast-mizzen/calcet','mast-main/hound-S',d=.59)
rope('bobstay',point('hull','stem',[387,120,27]),jib,d=.6)
sail('jib',['382.5,120.5,220.5',jib,'391,121,86'],'head|tack|clew',0,'clew','#ffe9c1',dict(kind='sail',mast='bowsprit',sail='staysail',set=3))
running('jib','halyard','mast-fore/calcet','sail:jib/head')
for side,v in [('P',-1),('S',1)]:
    running('mizzen-lateen','sheet-'+side,'sail:mizzen-lateen/clew',point('hull','miz-sheet-'+side,[57,120+v*27,81]))
    running('jib','sheet-'+side,'sail:jib/clew',point('hull','jib-'+side,[339,120+v*44,58]))
    point('hull','hawse-'+side,[365,120+v*35,57])
sail('pennant',['244.5,120.5,331.5','186,120.5,326','244.5,120.5,319.5'],'top|tip|bot',2,'tip','#be3927',dict(kind='flag',flag='pennant',mast='main'))
sail('merchant',['126.5,120.5,202.5','87,120.5,201','87,120.5,181','126.5,120.5,182.5'],'top_h|top_f|bot_f|bot_h',3,'top_f,bot_f','#096566',dict(kind='flag',flag='ensign',nation='none'))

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
    for i in range(3):
        model(deck,'bales-'+str(i),'ridge-two-maghrebi-01m-bales',[170+17*i,143,50],[0,0,0],dict(deco=1),1.1)
    model(deck,'cargo-hatch',T+'hatch-main',[258,113,50],[0,0,0],dict(kind='door',open='up',open_deg=30))
    model(deck,'capstan','basecamp-ember-01m-capstan',[306.5,120.5,50],[40,40,0],dict(kind='capstan'),.22)
    model(deck,'cutter','basecamp-ember-01m-boat',[191,96,50],[90,26,0],dict(kind='boat',boat='cutter',length_m=5.04),.28)
    model(upper,'binnacle','summit-night-falcon-01m-binnacle',[112.5,120.5,74],[9,13,0],dict(kind='binnacle'),.34,[0,0,180])
    for side,v in [('P',-1),('S',1)]:
        model(upper,'lantern-'+side,'gura-tridente-01m-lantern',[63.5,120.5+22*v,74],[8.5,8.5,0],dict(kind='light',light_color='#ffad4f'),.4)
        model(deck,'bollard-'+side,'pinnacle-tekpai-01m-bitt',[353,119+v*24,53],[0,0,0],dict(deco=1),1)
        for i in range(3):
            model(deck,'cask-'+side+str(i),'summit-rocher-01m-barrel',[253+10*i,120+v*29,50],[6,6,0],dict(deco=1),.71)
if 'helm' in steps:
    anchor('rudder','stock-top',[49,120,56])
    model(A,'rudder',work('rudder'),[67.5,120.5,0],[67.5,120.5,0],
        dict(kind='rudder',turn_axis='hinge',hinge_x=67.5,hinge_y=120.5,hinge_z=0,axis_x=-.3091,axis_y=0,axis_z=.951,
             max_deg=31,spin='rudder',spin_k=31,spin_lag=.3,spin_max=31,spin_min=-31))
    for side,v in [('P',-1),('S',1)]:
        model(A,'anchor-'+side,'basecamp-frigate-constitution-01m-anchor',[365.5,120.5+v*46,65.5],[23.5,16.5,56.5],
              dict(kind='anchor',anchor='bower'),.52,[0,0,v*65])

if 'correct' in steps:
    for side,v in [('P',-1),('S',1)]:
        call(sub='model',work=A,name='anchor-'+side,at=[365.5,120.5+v*46,65.5])
if 'bilge' in steps:
    # The structural planking is part of the hull. Only describe its flat walkable area.
    if not (S/work('bilge')/'work.json').exists():
        call(sub='create',id=work('bilge'),title='波拉卡 艙底步行面',parent_work=H,size='480,241,365')
    call(sub='update',work=work('bilge'),meters_per_voxel=.1,tags='sub')
    anchor('bilge','landing',[180,120,1])
    link(A,'bilge',dict(kind='deck',deck='bilge',name='艙底',level=-2,floor='155:1,290:1',thick=1))
    call(sub='link',work=A,name='hold',meta=dict(crew_wait=1))