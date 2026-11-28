# 高松藩御座船 步驟 5 落地腳本：建立 4 件甲板與樓梯子作品、落格、設固定點與關聯
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(HERE)
WORKS = os.path.dirname(os.path.dirname(DESIGN))
sys.path.insert(0, HERE)
import scmd

sys.stdout.reconfigure(encoding='utf-8')
ROOT_WORK = 'kiara-gozabune-01m'
ASM = 'kiara-gozabune-01m-assembly'

SPECS = [
    ('deck-hold',  '高松藩御座船 下層貨艙甲板',            '300,151,90', 'hold',
     {'kind': 'deck', 'deck': 'hold',  'level': 0, 'name': '下層貨艙',         'floor': '54:6,206:6',  'thick': 2}),
    ('deck-main',  '高松藩御座船 主甲板與櫓床・一層屋形',  '300,151,90', 'main',
     {'kind': 'deck', 'deck': 'main',  'level': 1, 'name': '主甲板與櫓床',     'floor': '32:27,256:27','thick': 2}),
    ('deck-upper', '高松藩御座船 二層御座の間與入母屋屋頂','300,151,90', 'upper',
     {'kind': 'deck', 'deck': 'upper', 'level': 2, 'name': '二層御座の間',     'floor': '56:49,148:49','thick': 2}),
    ('ladders',    '高松藩御座船 貨艙梯與御座階梯',        '300,151,90', 'ladders',
     {'kind': 'ladders', 'hold-ladder.decks': 'hold,main', 'upper-ladder.decks': 'main,upper'}),
]

for suffix, title, size, mask_name, meta in SPECS:
    wid = f'{ROOT_WORK}-{suffix}'
    if not os.path.exists(os.path.join(WORKS, wid, 'work.json')):
        scmd.call('work', sub='create', work=wid, size=size, title=title, parent_work=ROOT_WORK)
    scmd.call('work', sub='update', work=wid, meters_per_voxel=0.1, tags='sub')
    mask_path = os.path.join(DESIGN, 'masks', 'decks', f'{mask_name}.vox.txt')
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'stamp_lists.py'), wid, '0', mask_path],
                       check=True, capture_output=True, text=True, encoding='utf-8')
    print(r.stdout.strip())

lad_wid = f'{ROOT_WORK}-ladders'
LAD_ANCHORS = {
    'hold-ladder.foot':  '174,75,6',
    'hold-ladder.lo':    '172,75,7',
    'hold-ladder.hi':    '152,75,27',
    'hold-ladder.head':  '150,75,27',
    'upper-ladder.foot': '112,75,27',
    'upper-ladder.lo':   '114,75,28',
    'upper-ladder.hi':   '135,75,49',
    'upper-ladder.head': '137,75,49',
}
for aname, at in LAD_ANCHORS.items():
    scmd.call('work', sub='anchor', work=lad_wid, name=aname, at=at)

for suffix, _, _, link_name, meta in SPECS:
    wid = f'{ROOT_WORK}-{suffix}'
    lname = f'甲板-{link_name}' if link_name != 'ladders' else '梯子'
    print(scmd.call('work', sub='link', work=ASM, name=lname, source_work=wid, at='0,0,0', meta=meta).splitlines()[0])
print('STEP5_OK')
