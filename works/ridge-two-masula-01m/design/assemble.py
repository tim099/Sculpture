"""TASK-1515. Use Senate for all Sculpture mutations."""
from pathlib import Path
import subprocess, json, sys, re
sys.stdout.reconfigure(encoding='utf-8',line_buffering=True)
D=Path(__file__).resolve().parent
H=D.parent.name
A=H+'-assembly'
T=H+'-deck'
def call(op='work',**args):
    cmd=['senate','cmd','sculpture','--arg','op='+op,'--arg','persona=ridge-two']
    for k,v in args.items():
        if isinstance(v,dict): v=json.dumps(v,ensure_ascii=False,separators=(',',':'))
        cmd+=['--arg',k+'='+str(v)]
    r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace')
    print(op,args.get('sub'),args.get('name',args.get('work')),r.returncode)
    if r.returncode: raise RuntimeError(r.stdout[-1600:])
    return r.stdout
if 'setup' in sys.argv:
    call(sub='update',work=H,meters_per_voxel=.1,tags='sub')
    for work,title in [(A,'馬德拉斯接駁艇 Masula'),(T,'Masula・橫座與艙底鋪板')]:
        if not (D.parents[1]/work/'work.json').exists():
            call(sub='create',id=work,title=title,parent_work=H,size='144,121,42')
        call(sub='update',work=work,meters_per_voxel=.1,**({'tags':'sub'} if work==T else {}))
def stamp(work,name):
    path=D/(name+'.txt')
    n=len(path.read_text().splitlines())
    result=call('stampvox',work=work,voxels=path.as_posix(),at='0,0,0',expect_pixels=n,share=0)
    count=re.search(r'placed\s*=\s*([\d,]+)',result)
    assert count and int(count[1].replace(',',''))==n,result[-850:]
def model(name,source,at,pivot,meta,scale,rotate,mirror=''):
    call(sub='model',work=A,name=name,source_work=source,at=at,pivot=pivot,meta=meta,
         scale=scale,rotate=rotate,**({'mirror':mirror} if mirror else {}))
def xyz(a):return ','.join(map(str,a))
if 'hull' in sys.argv: stamp(H,'hull')
if 'deck' in sys.argv: stamp(T,'deck')
if 'link' in sys.argv:
    call(sub='link',work=A,name='hull',source_work=H,at='0,0,0',meta=dict(kind='ship',waterline_z=5))
    call(sub='link',work=A,name='weather',source_work=T,at='0,0,0',
         meta=dict(kind='deck',deck='weather',level=1,floor='26:8,36:8,37:2,107:2,108:8,116:8',thick=1))
if 'readback' in sys.argv:
    for work,part in [(H,'hull'),(T,'deck')]:
        call('export',format='list',work=work,out=(Path(sys.argv[1])/(part+'-actual.txt')).as_posix())
if 'oars' in sys.argv:
    for o in json.loads((D/'plan.json').read_text())['oars']:
        model(o['name'],'basecamp-piragua-01m-oar',xyz(o['at']),'1.5,16.5,16.5',
              dict(kind='oar',rowers=1,side=o['side'],stroke_deg=26,dip_deg=12,render='pole'),.5,
              xyz(o['rotate']),'y' if o['side']=='P' else '')
if 'anchor' in sys.argv:
    model('anchor','apex-one-punt-01m-anchor-stone','110,56,12','5,1,12',
          dict(kind='anchor',hawse='111,52,13'),.55,'72,0,0')
    for name,at in [('bitt-bow','113,59,9'),('bitt-stern','29,59,9')]:
        model(name,'pinnacle-tekpai-01m-bitt',at,'0,0,0',dict(deco=1),.5,'0,0,0')
if 'check' in sys.argv: print(call(sub='ropecheck',work=A)[-450:])
