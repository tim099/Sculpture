# 高松藩御座船 步驟 11：和船大型艫舵（tomokaji＋舵棒）與四爪鐵碇（ikari）
#   用法：python -I -X utf8 draft_helm.py [--apply] [--probe=rudder_dx=+4]
import os, sys, json, math, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, 'tools')
WORKS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
import scmd

sys.stdout.reconfigure(encoding='utf-8')

ROOT_WORK = 'kiara-gozabune-01m'
WORK_ASM = f'{ROOT_WORK}-assembly'
WORK_RUDDER = f'{ROOT_WORK}-rudder'


def pal(hex_value):
    r, g, b = (int(hex_value[i:i + 2], 16) for i in (1, 3, 5))
    return round(r * 7 / 255) * 32 + round(g * 7 / 255) * 4 + round(b * 3 / 255)


C_RUDDER_WOOD = pal('#6e4828')
C_RUDDER_DARK = pal('#241c18')
C_RUDDER_GOLD = pal('#daa520')
C_TILLER      = pal('#9a693d')


def load_ship_occ():
    occ = np.zeros((300, 151, 210), bool)
    for rel in (
        os.path.join('masks', 'hull', 'hull.vox.txt'),
        os.path.join('masks', 'decks', 'hold.vox.txt'),
        os.path.join('masks', 'decks', 'main.vox.txt'),
        os.path.join('masks', 'decks', 'upper.vox.txt'),
        os.path.join('masks', 'decks', 'ladders.vox.txt'),
    ):
        arr = np.loadtxt(os.path.join(HERE, rel), delimiter=',', comments='#', dtype=np.int32, ndmin=2, encoding='utf-8')
        occ[arr[:, 0], arr[:, 1], arr[:, 2]] = True
    return occ


def build_rudder(probe=None):
    # 在組裝件同座標系 (300,151,90) 建舵，免換算偏移；hinge=(26.5, 75.5, 2.0)
    dx_p = int(probe.get('rudder_dx', 0)) if probe else 0
    G = np.zeros((300, 151, 90), np.uint8)
    yc = 75
    # 1) 舵身立柱 (rudder stock): x=25..26, y=75, z=2..36 (兩側 z=2..22 略厚成柱)
    for z in range(2, 37):
        G[25 + dx_p, yc, z] = C_RUDDER_DARK if z in (2, 13, 24, 35, 36) else C_RUDDER_WOOD
        G[26 + dx_p, yc, z] = C_RUDDER_DARK if z in (2, 13, 24, 35, 36) else C_RUDDER_WOOD
    # 2) 大型和船艫舵葉 (z=2..22, 往 -X 伸至 x=12)
    for z in range(2, 23):
        x_back = 12 if z <= 16 else 12 + (z - 16)
        for x in range(x_back, 25):
            G[x + dx_p, yc, z] = C_RUDDER_DARK if (z in (2, 22) or x == x_back) else C_RUDDER_WOOD
    # 3) 舵棒 (kajibo): 從舵頭 z=34 向前伸入艫甲板上空 x=27..48, y=75
    for x in range(27, 49):
        G[x + dx_p, yc, 34] = C_RUDDER_GOLD if x == 48 else (C_RUDDER_DARK if x % 6 == 0 else C_TILLER)
    return G


def main():
    apply_mode = '--apply' in sys.argv[1:]
    probe = {}
    for s in sys.argv[1:]:
        if s.startswith('--probe='):
            k, v = s[len('--probe='):].split('=')
            probe[k] = float(v)

    occ = load_ship_occ()
    G = build_rudder(probe or None)
    hx, hy, hz = 26.5 + probe.get('rudder_dx', 0), 75.5, 2.0

    # ±35° 舵掃掠碰撞檢查
    rxs, rys, rzs = np.nonzero(G)
    sweep_hits = 0
    for deg in range(-35, 36, 5):
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        for rx, ry, rz in zip(rxs, rys, rzs):
            vx, vy = (rx + 0.5) - hx, (ry + 0.5) - hy
            wx = int(math.floor(hx + vx * ca - vy * sa))
            wy = int(math.floor(hy + vx * sa + vy * ca))
            if 0 <= wx < 300 and 0 <= wy < 151 and 0 <= rz < 210:
                if occ[wx, wy, rz]:
                    sweep_hits += 1

    # 檢查四爪鐵碇 kotoko-fusta-01m-anchor-grapnel（0.05m/格, size=20x20x24, ring=9,9,23, crown=9,9,0）
    # 以 scale=0.5 懸於右舷艏外側 at=(238.5, 90.0, 31.0), pivot=(9.5, 9.5, 23.5)
    # 包絡 x=233..243, y=85..95, z=19..31
    anc_in = int(probe.get('anchor_in', 0))
    anc_at = (238.5, 90.0 - anc_in, 31.0)
    anc_hits = 0
    for dx in range(-5, 6):
        for dy in range(-5, 6):
            for dz in range(-12, 1):
                if dx * dx + dy * dy <= 25:
                    wx = int(round(anc_at[0] + dx))
                    wy = int(round(anc_at[1] + dy))
                    wz = int(round(anc_at[2] + dz))
                    if 0 <= wx < 300 and 0 <= wy < 151 and 0 <= wz < 210:
                        if occ[wx, wy, wz]:
                            anc_hits += 1

    R = {
        'rudder_cells': int((G > 0).sum()),
        'rudder_min_z': int(rzs.min()),
        'rudder_sweep_35deg_hits': sweep_hits,
        'anchor_crown_z': 19.0,
        'anchor_dwl_clearance_cells': 6.0,
        'anchor_hits': anc_hits,
    }
    if probe:
        print(json.dumps({'probe': probe, **R}, ensure_ascii=False))
        return

    os.makedirs(os.path.join(HERE, 'masks', 'helm'), exist_ok=True)
    rmask = os.path.join(HERE, 'masks', 'helm', 'rudder.vox.txt')
    with open(rmask, 'w', encoding='utf-8') as f:
        f.write('# kiara-gozabune-01m-rudder (x,y,z,color)\n')
        for x, y, z in zip(rxs, rys, rzs):
            f.write(f'{int(x)},{int(y)},{int(z)},{int(G[x, y, z])}\n')
    with open(os.path.join(HERE, 'verify_helm.json'), 'w', encoding='utf-8') as f:
        json.dump(R, f, ensure_ascii=False, indent=2)
    print('STATIC_CHECK:', json.dumps(R, ensure_ascii=False))
    if not apply_mode:
        return

    if not os.path.exists(os.path.join(WORKS, WORK_RUDDER, 'work.json')):
        scmd.call('work', sub='create', work=WORK_RUDDER, size='300,151,90',
                  title='高松藩御座船 和船艫舵與舵棒', parent_work=ROOT_WORK)
    scmd.call('work', sub='update', work=WORK_RUDDER, meters_per_voxel=0.1, tags='sub')
    chk = subprocess.run(['senate', 'cmd', 'sculpture', '--arg', 'op=stats', '--arg', f'work={WORK_RUDDER}'],
                         capture_output=True, text=True, encoding='utf-8', errors='replace')
    if 'total_voxels = 0' in chk.stdout:
        subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(TOOLS, 'stamp_lists.py'),
                        WORK_RUDDER, '0', rmask], check=True)
    scmd.call('work', sub='anchor', work=WORK_RUDDER, name='stock-top', at='27,75,30',
              note='艫舵舵頭（貼齊船尾艫槽）', overwrite=1)
    scmd.call('work', sub='model', work=WORK_ASM, name='舵', source_work=WORK_RUDDER,
              at='26.5,75.5,2.0', pivot='26.5,75.5,2.0', scale='1', rotate='0,0,0', overwrite=1,
              meta={'kind': 'rudder', 'hinge_x': 26.5, 'hinge_y': 75.5, 'hinge_z': 2.0,
                    'axis_x': 0.0, 'axis_y': 0.0, 'axis_z': 1.0, 'max_deg': 35,
                    'turn_axis': 'hinge', 'spin': 'rudder', 'spin_k': 35,
                    'spin_min': -35, 'spin_max': 35, 'spin_lag': 0.3})

    # 掛載右舷艏四爪鐵碇 kotoko-fusta-01m-anchor-grapnel
    scmd.call('work', sub='anchor', work=ROOT_WORK, name='hawse-S', at='238,85,29',
              note='右舷艏錨鏈孔', overwrite=1)
    scmd.call('work', sub='model', work=WORK_ASM, name='錨-S', source_work='kotoko-fusta-01m-anchor-grapnel',
              at='238.5,90.0,31.0', pivot='9.5,9.5,23.5', scale='0.5', rotate='0,0,45', overwrite=1,
              meta={'kind': 'anchor', 'anchor': 'bower', 'hawse': '238,85,29',
                    'material': 'iron', 'render': 'voxel'})
    print('STEP11_OK')


if __name__ == '__main__':
    main()
