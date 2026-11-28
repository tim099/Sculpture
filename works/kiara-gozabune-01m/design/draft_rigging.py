# 高松藩御座船 步驟 8：索具、單面大和方帆（set=1）與高松藩旗幟
#   用法：python -I -X utf8 draft_rigging.py [--apply] [--probe=clew_z=-40]
import os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, 'tools')
WORKS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
import scmd

sys.stdout.reconfigure(encoding='utf-8')

ROOT_WORK = 'kiara-gozabune-01m'
WORK_ASM = f'{ROOT_WORK}-assembly'
WORK_HULL = ROOT_WORK
WORK_DECK = f'{ROOT_WORK}-deck-main'
WORK_MAST = f'{ROOT_WORK}-mast'
WORK_FLAGSTAFF = f'{ROOT_WORK}-flagstaff'


def load_ship_occ():
    occ = np.zeros((300, 151, 210), bool)
    for rel in (
        os.path.join('masks', 'hull', 'hull.vox.txt'),
        os.path.join('masks', 'decks', 'hold.vox.txt'),
        os.path.join('masks', 'decks', 'main.vox.txt'),
        os.path.join('masks', 'decks', 'upper.vox.txt'),
        os.path.join('masks', 'decks', 'ladders.vox.txt'),
        os.path.join('masks', 'masts', 'mast.vox.txt'),
    ):
        arr = np.loadtxt(os.path.join(HERE, rel), delimiter=',', comments='#', dtype=np.int32, ndmin=2, encoding='utf-8')
        occ[arr[:, 0], arr[:, 1], arr[:, 2]] = True
    return occ


def check_quad_clearance(occ, p0, p1, p2, p3):
    hits = 0
    min_clear = 999.0
    for i in range(25):
        u = i / 24.0
        for j in range(25):
            v = j / 24.0
            top = (1 - u) * p0 + u * p1
            bot = (1 - u) * p3 + u * p2
            p = (1 - v) * top + v * bot
            ix, iy, iz = int(round(p[0])), int(round(p[1])), int(round(p[2]))
            if 0 <= ix < 300 and 0 <= iy < 151 and 0 <= iz < 210:
                if occ[ix, iy, iz]:
                    hits += 1
                zs = np.where(occ[ix, iy, :85])[0]
                if len(zs):
                    min_clear = min(min_clear, float(p[2]) - float(zs.max()))
    return hits, round(min_clear, 2)


def make_textures():
    tdir = os.path.join(HERE, 'textures')
    os.makedirs(tdir, exist_ok=True)

    # 1) 大和方帆貼圖（18 反豎縫白帆＋高松藩黑圓紋船印；128x128 符上限）
    im = Image.new('RGB', (128, 128), (242, 232, 206))
    d = ImageDraw.Draw(im)
    for col in range(0, 128, 8):
        d.line([col, 0, col, 127], fill=(214, 198, 168), width=1)
    for row in range(0, 128, 21):
        d.line([0, row, 127, row], fill=(224, 210, 182), width=1)
    # 上方橫黑紋帶與大黑丸船印
    d.rectangle([0, 24, 127, 31], fill=(35, 32, 30))
    d.ellipse([48, 43, 80, 75], fill=(35, 32, 30))
    d.ellipse([54, 49, 74, 69], fill=(242, 232, 206))
    d.ellipse([58, 53, 70, 65], fill=(35, 32, 30))
    im.save(os.path.join(tdir, 'sail_gozabune.png'))

    # 2) 桅頂吹流長旗（朱紅白條）
    pen = Image.new('RGB', (64, 16), (176, 36, 28))
    dp = ImageDraw.Draw(pen)
    dp.rectangle([0, 0, 14, 15], fill=(238, 230, 212))
    dp.ellipse([4, 4, 10, 11], fill=(176, 36, 28))
    dp.line([0, 7, 63, 7], fill=(218, 165, 32), width=2)
    pen.save(os.path.join(tdir, 'pennant.png'))

    # 3) 船尾日之丸國旗（白地朱丸，nation=japan）
    ens = Image.new('RGB', (72, 48), (244, 240, 232))
    de = ImageDraw.Draw(ens)
    de.ellipse([22, 10, 50, 38], fill=(192, 32, 32))
    ens.save(os.path.join(tdir, 'ensign.png'))


def main():
    apply_mode = '--apply' in sys.argv[1:]
    probe = {}
    for s in sys.argv[1:]:
        if s.startswith('--probe='):
            k, v = s[len('--probe='):].split('=')
            probe[k] = float(v)

    occ = load_ship_occ()
    # 計算帆四角靜態座標：ear-p=(186, 22.1, 180), ear-s=(186, 127.9, 180)
    p0 = np.array([186.0, 22.1, 180.0])
    p1 = np.array([186.0, 127.9, 180.0])
    dz = probe.get('clew_z', 0.0)
    p2 = np.array([186.5, 125.0, 62.0 + dz])
    p3 = np.array([186.5, 25.0, 62.0 + dz])

    sail_hits, min_clear = check_quad_clearance(occ, p0, p1, p2, p3)
    area_m2 = round(float(np.linalg.norm(np.cross(p1 - p0, p3 - p0))) * 0.01, 2)
    stages = {
        '0_全收': [],
        '1_收帆': ['main-course (set=1)'],
        '2_戰鬥帆': ['main-course (set=1)'],
        '3_滿帆': ['main-course (set=1)'],
        '常駐旗幟': ['pennant (flag=pennant, nation=none)', 'ensign (flag=ensign, nation=japan)'],
    }
    R = {
        'sail_area_m2': area_m2,
        'sail_static_occ_hits': sail_hits,
        'sail_min_clearance_above_ship_cells': min_clear,
        'stages': stages,
    }
    if probe:
        print(json.dumps({'probe': probe, **R}, ensure_ascii=False))
        return

    with open(os.path.join(HERE, 'verify_rigging.json'), 'w', encoding='utf-8') as f:
        json.dump(R, f, ensure_ascii=False, indent=2)
    print('STATIC_CHECK:', json.dumps(R, ensure_ascii=False))
    if not apply_mode:
        return

    make_textures()

    # 1. 建立並落格船尾右舷旗桿（x=32, y=84, z=28..62，避開中線 y=75 艫舵棒）
    os.makedirs(os.path.join(HERE, 'masks', 'rig'), exist_ok=True)
    fs_vox = os.path.join(HERE, 'masks', 'rig', 'flagstaff.vox.txt')
    with open(fs_vox, 'w', encoding='utf-8') as f:
        f.write('# kiara-gozabune-01m-flagstaff (x,y,z,color)\n')
        for z in range(28, 63):
            c = 32 if z in (28, 29, 45) else (208 if z >= 61 else 140)
            assert not occ[32, 84, z], f'flagstaff hits ship at z={z}'
            f.write(f'32,84,{z},{c}\n')
    if not os.path.exists(os.path.join(WORKS, WORK_FLAGSTAFF, 'work.json')):
        scmd.call('work', sub='create', work=WORK_FLAGSTAFF, size='300,151,90',
                  title='高松藩御座船 船尾旗桿', parent_work=ROOT_WORK)
    scmd.call('work', sub='update', work=WORK_FLAGSTAFF, meters_per_voxel=0.1, tags='sub')
    chk = subprocess.run(['senate', 'cmd', 'sculpture', '--arg', 'op=stats', '--arg', f'work={WORK_FLAGSTAFF}'],
                         capture_output=True, text=True, encoding='utf-8', errors='replace')
    if 'total_voxels = 0' in chk.stdout:
        subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(TOOLS, 'stamp_lists.py'),
                        WORK_FLAGSTAFF, '0', fs_vox], check=True)
    scmd.call('work', sub='link', work=WORK_ASM, name='旗桿', source_work=WORK_FLAGSTAFF, at='0,0,0', overwrite=1)

    # 2. 登記各部件固定點
    anchors = [
        (WORK_HULL, 'stay-bow',  '258,75,33', '前支索艏部繫點'),
        (WORK_HULL, 'backstay-p','148,46,35', '左舷後支索繫點'),
        (WORK_HULL, 'backstay-s','148,104,35','右舷後支索繫點'),
        (WORK_HULL, 'shroud-p1', '170,48,29', '左舷前靜索'),
        (WORK_HULL, 'shroud-p2', '165,48,29', '左舷後靜索'),
        (WORK_HULL, 'shroud-s1', '170,102,29','右舷前靜索'),
        (WORK_HULL, 'shroud-s2', '165,102,29','右舷後靜索'),
        (WORK_HULL, 'tack-p',    '214,55,29', '左舷前帆腳索眼'),
        (WORK_HULL, 'tack-s',    '214,95,29', '右舷前帆腳索眼'),
        (WORK_DECK, 'halyard-belay', '176,75,27', '昇降索繫樁'),
        (WORK_DECK, 'sheet-p',   '150,51,27', '左舷帆腳索栓'),
        (WORK_DECK, 'sheet-s',   '150,99,27', '右舷帆腳索栓'),
        (WORK_DECK, 'brace-p',   '148,50,27', '左舷轉桁索栓'),
        (WORK_DECK, 'brace-s',   '148,100,27','右舷轉桁索栓'),
        (WORK_FLAGSTAFF, 'top',  '32,84,61',  '國旗上索點'),
        (WORK_FLAGSTAFF, 'bot',  '32,84,45',  '國旗下索點'),
    ]
    for w, name, at, note in anchors:
        scmd.call('work', sub='anchor', work=w, name=name, at=at, note=note, overwrite=1)

    # 3. 掛帆與兩面旗（冪等先清）
    for old_s in ('main-course', 'pennant', 'ensign'):
        subprocess.run(['senate', 'cmd', 'sculpture', '--arg', 'op=work', '--arg', 'sub=unsail',
                        '--arg', 'persona=kiara', '--arg', f'work={WORK_ASM}', '--arg', f'name={old_s}'],
                       capture_output=True)
    tex_sail = os.path.join(HERE, 'textures', 'sail_gozabune.png').replace('\\', '/')
    tex_pen = os.path.join(HERE, 'textures', 'pennant.png').replace('\\', '/')
    tex_ens = os.path.join(HERE, 'textures', 'ensign.png').replace('\\', '/')
    sails = [
        ('main-course',
         'model:main/yard/ear-p|model:main/yard/ear-s|186.5,125.0,62.0|186.5,25.0,62.0',
         'head-p|head-s|clew-s|clew-p', '2,3', '0', '24', '1.05', '#f2ead8', tex_sail,
         {'kind': 'sail', 'mast': 'main', 'sail': 'course', 'set': 1}),
        ('pennant',
         '182.5,75.5,192.5|152.5,75.5,192.0|182.5,75.5,188.5',
         'head|fly|foot', '1', '2', '12', '1.04', '#b0241c', tex_pen,
         {'kind': 'flag', 'flag': 'pennant', 'mast': 'main', 'nation': 'none'}),
        ('ensign',
         '旗桿/top|14.5,84.5,61.5|14.5,84.5,45.5|旗桿/bot',
         'head|fly-top|fly-foot|foot', '1,2', '3', '12', '1.04', '#f4f0e8', tex_ens,
         {'kind': 'flag', 'flag': 'ensign', 'nation': 'japan'}),
    ]
    for name, corners, cnames, free, bind, res, full, color, tex, meta in sails:
        scmd.call('work', sub='sail', work=WORK_ASM, name=name, corners=corners,
                  corner_names=cnames, free=free, bind=bind, res=res, fullness=full,
                  color=color, texture=tex)
        scmd.call('work', sub='meta', work=WORK_ASM, part='sail', name=name, meta=meta)

    # 4. 建立 14 條索具並標 meta
    ropes = [
        ('forestay',          'main/head',               '船殼/stay-bow',        '1.0007', '0.55', '#2b2620', 'standing',         {'kind': 'stay'}),
        ('backstay-p',        'main/head',               '船殼/backstay-p',      '1.0',    '0.45', '#2b2620', 'standing',         {'kind': 'backstay'}),
        ('backstay-s',        'main/head',               '船殼/backstay-s',      '1.0',    '0.45', '#2b2620', 'standing',         {'kind': 'backstay'}),
        ('shroud-p1',         'main/head',               '船殼/shroud-p1',       '1.0',    '0.45', '#2b2620', 'standing/shrouds', {'kind': 'shroud'}),
        ('shroud-p2',         'main/head',               '船殼/shroud-p2',       '1.0',    '0.45', '#2b2620', 'standing/shrouds', {'kind': 'shroud'}),
        ('shroud-s1',         'main/head',               '船殼/shroud-s1',       '1.0',    '0.45', '#2b2620', 'standing/shrouds', {'kind': 'shroud'}),
        ('shroud-s2',         'main/head',               '船殼/shroud-s2',       '1.0',    '0.45', '#2b2620', 'standing/shrouds', {'kind': 'shroud'}),
        ('main.halyard',      'main/halyard',            'model:main/yard/pivot','1.0',    '0.4',  '#a08458', 'running/halyards', {'kind': 'halyard'}),
        ('main.halyard-fall', 'main/halyard',            '甲板-main/halyard-belay','1.01', '0.35', '#a08458', 'running/halyards', {'kind': 'halyard'}),
        ('main-course.sheet-p','sail:main-course/clew-p','甲板-main/sheet-p',    '1.02',   '0.38', '#a08458', 'running/sheets',   {'kind': 'sheet', 'sail': 'main-course'}),
        ('main-course.sheet-s','sail:main-course/clew-s','甲板-main/sheet-s',    '1.02',   '0.38', '#a08458', 'running/sheets',   {'kind': 'sheet', 'sail': 'main-course'}),
        ('main-course.tack-p', 'sail:main-course/clew-p','船殼/tack-p',          '1.02',   '0.38', '#a08458', 'running/tacks',    {'kind': 'tack',  'sail': 'main-course'}),
        ('main-course.tack-s', 'sail:main-course/clew-s','船殼/tack-s',          '1.02',   '0.38', '#a08458', 'running/tacks',    {'kind': 'tack',  'sail': 'main-course'}),
        ('main-course.brace-p','model:main/yard/ear-p',  '甲板-main/brace-p',    '1.02',   '0.35', '#a08458', 'running/braces',   {'kind': 'brace', 'sail': 'main-course'}),
        ('main-course.brace-s','model:main/yard/ear-s',  '甲板-main/brace-s',    '1.02',   '0.35', '#a08458', 'running/braces',   {'kind': 'brace', 'sail': 'main-course'}),
    ]
    for rname, rfrom, rto, slack, thick, color, grp, meta in ropes:
        subprocess.run(['senate', 'cmd', 'sculpture', '--arg', 'op=work', '--arg', 'sub=unrope',
                        '--arg', 'persona=kiara', '--arg', f'work={WORK_ASM}', '--arg', f'name={rname}'],
                       capture_output=True)
        scmd.call('work', sub='rope', work=WORK_ASM, name=rname, **{'from': rfrom, 'to': rto},
                  slack=slack, thickness=thick, color=color, group=grp)
        scmd.call('work', sub='meta', work=WORK_ASM, part='rope', name=rname, meta=meta)

    scmd.call('work', sub='wind', work=WORK_ASM, wind='4.5,-1.5,0')
    print(scmd.call('work', sub='ropecheck', work=WORK_ASM))
    print('STEP8_OK')


if __name__ == '__main__':
    main()
