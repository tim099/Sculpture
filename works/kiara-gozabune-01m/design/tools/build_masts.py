# 高松藩御座船 步驟 7 落地腳本：建立單桅子作品並掛載沿用的弁才船帆桁
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(HERE)
WORKS = os.path.dirname(os.path.dirname(DESIGN))
sys.path.insert(0, HERE)
import scmd

sys.stdout.reconfigure(encoding='utf-8')
ROOT_WORK = 'kiara-gozabune-01m'
ASM = 'kiara-gozabune-01m-assembly'
MAST = f'{ROOT_WORK}-mast'

if not os.path.exists(os.path.join(WORKS, MAST, 'work.json')):
    scmd.call('work', sub='create', work=MAST, size='300,151,210', title='高松藩御座船 單桅帆柱', parent_work=ROOT_WORK)
scmd.call('work', sub='update', work=MAST, meters_per_voxel=0.1, tags='sub')
subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'stamp_lists.py'),
                MAST, '0', os.path.join(DESIGN, 'masks', 'masts', 'mast.vox.txt')], check=True)

for aname, at in {
    'heel':    '182,75,6',
    'halyard': '182,75,186',
    'head':    '182,75,188',
    'truck':   '182,75,192',
}.items():
    scmd.call('work', sub='anchor', work=MAST, name=aname, at=at)

# 掛載沿用元件 sirius-bezaisen-01m-yard（0.1 m/格，scale=1.15 → 約 11.4 m 帆桁）
# 標記 yard=course（主桅最低方帆桁），確保 shipcheck 認桅與轉風角正確
scmd.call('work', sub='model', work=MAST, name='yard', source_work='sirius-bezaisen-01m-yard',
          at='186,75,180', pivot='1,54,2', scale='1.15', rotate='0,0,0',
          meta={'kind': 'yard', 'mast': 'main', 'yard': 'course', 'sail': 'course',
                'pivot_anchor': 'pivot', 'turn_axis': 'z', 'rotate_z_deg': 0,
                'length_ft': 37.35, 'diameter_in': 13.6})

# 將單桅關聯進組裝件，標記 kind=mast, mast=main
print(scmd.call('work', sub='link', work=ASM, name='main', source_work=MAST, at='0,0,0',
                meta={'kind': 'mast', 'mast': 'main'}).splitlines()[0])
print('STEP7_OK')
