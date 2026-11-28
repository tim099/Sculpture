# 高松藩御座船 步驟 13：兩舷和船櫓列（kiara-gozabune-01m-oar, 0.05 m/格）與材質檢查
#   說明：
#   - 評估 kotoko-ganzengchuan-01m-oar（pivot=5,30,49, seat=5,12,26）：scale=0.5 下 seat 在 pivot 下方 11.5 格（z=20.5），
#     低於本船櫓床走道（z=27）6.5 格，故新造可共用的立式搖櫓元件 kiara-gozabune-01m-oar（供後續小早 TASK-1413 沿用）。
#   用法：python -I -X utf8 draft_oars.py [--apply] [--probe=oar_drop=4]
import os, sys, json, math, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, 'tools')
WORKS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
import lines as HL
import scmd

sys.stdout.reconfigure(encoding='utf-8')

ROOT_WORK = 'kiara-gozabune-01m'
WORK_OAR = f'{ROOT_WORK}-oar'


def pal(hex_value):
    r, g, b = (int(hex_value[i:i + 2], 16) for i in (1, 3, 5))
    return round(r * 7 / 255) * 32 + round(g * 7 / 255) * 4 + round(b * 3 / 255)


C_SHAFT = pal('#9a693d')  # 櫓柄淺檜木
C_BLADE = pal('#6e4828')  # 櫓葉深杉木
C_ROPE  = pal('#2b2620')  # 櫓栓綁繩與櫓腕加強箍


def load_ship_occ():
    occ = np.zeros((300, 151, 210), bool)
    for rel in (
        os.path.join('masks', 'hull', 'hull.vox.txt'),
        os.path.join('masks', 'decks', 'hold.vox.txt'),
        os.path.join('masks', 'decks', 'main.vox.txt'),
        os.path.join('masks', 'decks', 'upper.vox.txt'),
        os.path.join('masks', 'decks', 'ladders.vox.txt'),
        os.path.join('masks', 'deco', 'glass.vox.txt'),
    ):
        arr = np.loadtxt(os.path.join(HERE, rel), delimiter=',', comments='#', dtype=np.int32, ndmin=2, encoding='utf-8')
        occ[arr[:, 0], arr[:, 1], arr[:, 2]] = True
    return occ


def build_oar_model():
    # 0.05 m/格, frame 11x116x56 (scale=0.5 掛入 0.1 m/格船殼)
    # 沿 +Y（右舷）畫在「掃到一半」的中立姿勢：
    # pivot=(5, 24, 46) -> 掛在垣立櫓口 at.z=32.0
    # seat =(5, 19, 40) -> dy=-2.5 格 (0.25m 船內), dz=-3.0 格 => 船上 z=29.0（於 6 格內落上櫓床 z=27..29，避開屋形牆）
    # blade=(5, 110, 8) -> dy=+43.0 格 (4.3m 船外), dz=-19.0 格 => 船上 z=13.0（正入設計水線 DWL=13）
    G = np.zeros((11, 116, 56), np.uint8)
    px, py, pz = 5, 24, 46
    # 1) 船內櫓柄 (y=18..24，微上斜便於水主站立搖櫓，絕不觸及屋形側壁)
    for y in range(18, 25):
        t = (24 - y) / 6.0
        zc = int(round(pz + 2.0 * t))
        G[px, y, zc] = C_ROPE if y in (18, 24) else C_SHAFT
    # 2) 船外櫓臂與長櫓葉 (y=25..111, z 從 46 線性降至 8)
    for y in range(25, 112):
        t = (y - 24) / float(110 - 24)
        zc = int(round(pz + (8.0 - pz) * t))
        if y < 78:
            # 圓角細柄 1x1 / 加粗腕部
            G[px, y, zc] = C_ROPE if y == 26 else C_SHAFT
            if y <= 34:
                G[px, y, min(55, zc + 1)] = C_SHAFT
        else:
            # 寬扁和船櫓葉（寬 3 格 x=4..6）
            for dx in (-1, 0, 1):
                if 0 <= zc < 56:
                    G[px + dx, y, zc] = C_BLADE
            if y < 108 and 0 <= zc + 1 < 56:
                G[px, y, zc + 1] = C_BLADE
    return G


def main():
    apply_mode = '--apply' in sys.argv[1:]
    probe = {}
    for s in sys.argv[1:]:
        if s.startswith('--probe='):
            k, v = s[len('--probe='):].split('=')
            probe[k] = float(v)

    plan = HL.load_plan()
    L = HL.Lines(plan)
    yc = plan['space']['yc']  # 75
    rd = plan['hull_build']['rodoko']['v']
    occ = load_ship_occ()

    G = build_oar_model()
    oxs, oys, ozs = np.nonzero(G)
    piv = (5.0, 24.0, 46.0)
    scale = 0.5
    drop = probe.get('oar_drop', 0.0)

    # 挑選櫓位：先測試全部 10 站 oar_xs=[62..143]，確保每站櫓柄與掃掠皆不碰屋形牆與垣立
    oar_xs = [71, 80, 89, 98, 107, 116, 125, 134, 143]  # 先檢查 71..143（9 站）與 62（共 10 站）
    all_xs = rd['oar_xs']  # [62, 71, 80, 89, 98, 107, 116, 125, 134, 143]

    station_report = []
    static_hits = 0
    sweep_hits = 0
    bad_seats = 0

    for idx, x in enumerate(all_xs, 1):
        hb_top = int(round(float(L.Bs(x + 0.5))))
        y_out = hb_top + rd['overhang']
        # Pivot 掛在垣立櫓缺口正上方 z=32.0，y 略往外偏 +1.0 格使內端絕不擦屋形牆且仍距垣立 ≤ 2 格
        for side, sgn in (('S', 1), ('P', -1)):
            ax = x + 0.5
            ay = yc + sgn * (y_out + 0.5)
            az = 32.0 - drop
            # 靜態與全掃掠（stroke -28..+28 deg, dip 0..+12 deg）
            st_h = 0
            sw_h = 0
            for s_deg in (0, -28, 28):
                for d_deg in ((0,) if s_deg == 0 else (0, 12)):
                    sr = math.radians(s_deg)
                    dr = math.radians(d_deg)
                    cs, ss = math.cos(sr), math.sin(sr)
                    cd, sd = math.cos(dr), math.sin(dr)
                    for mx, my, mz in zip(oxs, oys, ozs):
                        lx = (mx - piv[0]) * scale
                        ly = sgn * (my - piv[1]) * scale
                        lz = (mz - piv[2]) * scale
                        # 回槳先抬（繞 X 軸）、再前後掃（繞 Z 軸）
                        ly1 = ly * cd - sgn * lz * sd
                        lz1 = sgn * ly * sd + lz * cd
                        lx2 = lx * cs - ly1 * ss
                        ly2 = lx * ss + ly1 * cs
                        wx = int(math.floor(ax + lx2))
                        wy = int(math.floor(ay + ly2))
                        wz = int(math.floor(az + lz1))
                        if 0 <= wx < 300 and 0 <= wy < 151 and 0 <= wz < 210 and occ[wx, wy, wz]:
                            if s_deg == 0 and d_deg == 0:
                                st_h += 1
                            else:
                                sw_h += 1
            static_hits += st_h
            sweep_hits += sw_h
            # 檢查 seat 落腳點（local (5, 19, 40) -> dy=-2.5*sgn；找該柱 25..30 內實心頂面＋頭上 15 格全空）
            sx_w = int(math.floor(ax))
            sy_w = int(math.floor(ay - sgn * 2.5))
            sol_zs = [zz for zz in range(24, 30) if occ[sx_w, sy_w, zz]]
            sz_w = (max(sol_zs) + 1) if sol_zs else -1
            floor_ok = bool(sol_zs and drop == 0)
            head_clear = bool(sz_w > 0 and not occ[sx_w, sy_w, sz_w:sz_w + 15].any())
            if not (floor_ok and head_clear):
                bad_seats += 1
            if side == 'S':
                station_report.append({
                    'x': x, 'y_out': y_out, 'seat': [sx_w, sy_w, sz_w],
                    'st_h': st_h, 'sw_h': sw_h, 'floor_ok': floor_ok, 'head_clear': head_clear,
                })

    R = {
        'oar_model_cells': int((G > 0).sum()),
        'oars_per_side': len(all_xs),
        'total_oars': len(all_xs) * 2,
        'blade_tip_z': 13.0 - drop,
        'static_hits': static_hits,
        'sweep_hits': sweep_hits,
        'bad_seats': bad_seats,
        'stations_S': station_report,
    }
    if probe:
        print(json.dumps({'probe': probe, **{k: v for k, v in R.items() if k != 'stations_S'}}, ensure_ascii=False))
        return

    os.makedirs(os.path.join(HERE, 'masks', 'oars'), exist_ok=True)
    omask = os.path.join(HERE, 'masks', 'oars', 'oar.vox.txt')
    with open(omask, 'w', encoding='utf-8') as f:
        f.write('# kiara-gozabune-01m-oar (0.05 m/voxel, x,y,z,color)\n')
        for mx, my, mz in zip(oxs, oys, ozs):
            f.write(f'{int(mx)},{int(my)},{int(mz)},{int(G[mx, my, mz])}\n')
    with open(os.path.join(HERE, 'verify_oars.json'), 'w', encoding='utf-8') as f:
        json.dump(R, f, ensure_ascii=False, indent=2)
    print('STATIC_CHECK:', json.dumps({k: v for k, v in R.items() if k != 'stations_S'}, ensure_ascii=False))
    if static_hits or sweep_hits or bad_seats:
        for st in station_report:
            if st['st_h'] or st['sw_h'] or not (st['floor_ok'] and st['head_clear']):
                print('ISSUE:', st)
        if not apply_mode:
            return

    if not apply_mode:
        return

    if not os.path.exists(os.path.join(WORKS, WORK_OAR, 'work.json')):
        scmd.call('work', sub='create', work=WORK_OAR, size='11,116,56',
                  title='高松藩御座船 和船立式長櫓（通用元件，0.05 m）', parent_work=ROOT_WORK)
    scmd.call('work', sub='update', work=WORK_OAR, meters_per_voxel=0.05, tags='sub')
    chk = subprocess.run(['senate', 'cmd', 'sculpture', '--arg', 'op=stats', '--arg', f'work={WORK_OAR}'],
                         capture_output=True, text=True, encoding='utf-8', errors='replace')
    if 'total_voxels = 0' in chk.stdout:
        subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(TOOLS, 'stamp_lists.py'),
                        WORK_OAR, '0', omask], check=True)

    for aname, at, note in (
        ('pivot', '5,24,46', '櫓支點（靠於垣立櫓口上緣）'),
        ('blade', '5,110,8', '櫓葉末端（入水至 DWL z=13）'),
        ('seat',  '5,19,40', '水主立式搖櫓站位（正踩櫓床走道）'),
    ):
        scmd.call('work', sub='anchor', work=WORK_OAR, name=aname, at=at, note=note, overwrite=1)
    # 依 Ship_Render §8 設預設 meta render=pole（長桿式低面數網格）
    scmd.call('work', sub='meta', work=WORK_OAR, part='work', meta={'render': 'pole'})

    for idx, x in enumerate(all_xs, 1):
        hb_top = int(round(float(L.Bs(x + 0.5))))
        y_out = hb_top + rd['overhang']
        # S 舷（原樣）
        scmd.call('work', sub='model', work=ROOT_WORK, name=f'oar-S{idx}', source_work=WORK_OAR,
                  at=f'{x + 0.5},{yc + y_out + 0.5},32.0', pivot='5,24,46', scale='0.5',
                  rotate='0,0,0', overwrite=1,
                  meta={'kind': 'oar', 'rowers': 1, 'side': 'S', 'stroke_deg': 28, 'dip_deg': 12})
        # P 舷（mirror=y）
        scmd.call('work', sub='model', work=ROOT_WORK, name=f'oar-P{idx}', source_work=WORK_OAR,
                  at=f'{x + 0.5},{yc - y_out + 0.5},32.0', pivot='5,24,46', scale='0.5',
                  mirror='y', rotate='0,0,0', overwrite=1,
                  meta={'kind': 'oar', 'rowers': 1, 'side': 'P', 'stroke_deg': 28, 'dip_deg': 12})

    print(scmd.call('work', sub='models', work=ROOT_WORK).splitlines()[0])
    print('STEP13_OK')


if __name__ == '__main__':
    main()
