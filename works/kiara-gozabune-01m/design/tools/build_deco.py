# 高松藩御座船 步驟 6 落地腳本：障子窗玻璃（material=glass）與可隱藏裝飾模型（deco=1）
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(HERE)
WORKS = os.path.dirname(os.path.dirname(DESIGN))
sys.path.insert(0, HERE)
import scmd

sys.stdout.reconfigure(encoding='utf-8')
ROOT_WORK = 'kiara-gozabune-01m'
ASM = 'kiara-gozabune-01m-assembly'

# 1. 障子窗玻璃（關聯，material=glass，不寫 render）
glass_wid = f'{ROOT_WORK}-glass'
if not os.path.exists(os.path.join(WORKS, glass_wid, 'work.json')):
    scmd.call('work', sub='create', work=glass_wid, size='300,151,90', title='高松藩御座船 屋形障子窗玻璃', parent_work=ROOT_WORK)
scmd.call('work', sub='update', work=glass_wid, meters_per_voxel=0.1, tags='sub')
subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'stamp_lists.py'),
                glass_wid, '0', os.path.join(DESIGN, 'masks', 'deco', 'glass.vox.txt')], check=True)
print(scmd.call('work', sub='link', work=ASM, name='障子窗玻璃', source_work=glass_wid, at='0,0,0',
                meta={'material': 'glass'}).splitlines()[0])

# 2. 4 種可隱藏裝飾子作品（外部模型 deco=1）
DECO_WORKS = [
    ('crest',        '高松藩御座船 藩紋牌匾',     '3,9,9',  'crest.vox.txt'),
    ('ridge-finial', '高松藩御座船 大棟金冠飾',   '7,5,7',  'finial.vox.txt'),
    ('miyoshi-cap',  '高松藩御座船 水押金箔冠',   '5,5,6',  'mcap.vox.txt'),
    ('manmaku',      '高松藩御座船 古代紫幔幕',   '12,1,4', 'manmaku.vox.txt'),
]
for suffix, title, size, mfile in DECO_WORKS:
    wid = f'{ROOT_WORK}-{suffix}'
    if not os.path.exists(os.path.join(WORKS, wid, 'work.json')):
        scmd.call('work', sub='create', work=wid, size=size, title=title, parent_work=ROOT_WORK)
    scmd.call('work', sub='update', work=wid, meters_per_voxel=0.1, tags='sub')
    subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'stamp_lists.py'),
                    wid, '0', os.path.join(DESIGN, 'masks', 'deco', mfile)], check=True)

# 3. 掛載 13 個 deco=1 外部模型到組裝件
PLACEMENTS = [
    ('紋章-上屋前', f'{ROOT_WORK}-crest',        '137,71,65'),
    ('紋章-上屋後', f'{ROOT_WORK}-crest',        '63,71,65'),
    ('大棟飾-前',   f'{ROOT_WORK}-ridge-finial', '135,73,79'),
    ('大棟飾-後',   f'{ROOT_WORK}-ridge-finial', '60,73,79'),
    ('水押金冠',    f'{ROOT_WORK}-miyoshi-cap',  '274,73,50'),
]
for idx, x0 in enumerate((70, 84, 108, 122), 1):
    PLACEMENTS.append((f'幔幕-P{idx}', f'{ROOT_WORK}-manmaku', f'{x0},57,64'))
    PLACEMENTS.append((f'幔幕-S{idx}', f'{ROOT_WORK}-manmaku', f'{x0},93,64'))

for name, src, at in PLACEMENTS:
    scmd.call('work', sub='model', work=ASM, name=name, source_work=src,
              at=at, pivot='0,0,0', scale=1, rotate='0,0,0', meta={'deco': 1})
print(scmd.call('work', sub='models', work=ASM))
print('STEP6_OK')
