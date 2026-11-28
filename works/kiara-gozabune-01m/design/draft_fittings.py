# 高松藩御座船 步驟 10：甲板物件、貨艙貨位、繫纜木樁與夜燈（全數引用目錄元件）
#   用法：python -I -X utf8 draft_fittings.py [--apply] [--probe=shift_out=8]
import os, sys, json, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, 'tools')
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
import scmd

sys.stdout.reconfigure(encoding='utf-8')

ROOT_WORK = 'kiara-gozabune-01m'
WORK_ASM = f'{ROOT_WORK}-assembly'
WORK_HOLD = f'{ROOT_WORK}-deck-hold'
WORK_MAIN = f'{ROOT_WORK}-deck-main'
WORK_UPPER = f'{ROOT_WORK}-deck-upper'


def load_ship_occ():
    occ = np.zeros((300, 151, 210), bool)
    for rel in (
        os.path.join('masks', 'hull', 'hull.vox.txt'),
        os.path.join('masks', 'decks', 'hold.vox.txt'),
        os.path.join('masks', 'decks', 'main.vox.txt'),
        os.path.join('masks', 'decks', 'upper.vox.txt'),
        os.path.join('masks', 'decks', 'ladders.vox.txt'),
        os.path.join('masks', 'masts', 'mast.vox.txt'),
        os.path.join('masks', 'deco', 'glass.vox.txt'),
    ):
        arr = np.loadtxt(os.path.join(HERE, rel), delimiter=',', comments='#', dtype=np.int32, ndmin=2, encoding='utf-8')
        occ[arr[:, 0], arr[:, 1], arr[:, 2]] = True
    return occ


def main():
    apply_mode = '--apply' in sys.argv[1:]
    probe = {}
    for s in sys.argv[1:]:
        if s.startswith('--probe='):
            k, v = s[len('--probe='):].split('=')
            probe[k] = float(v)

    occ = load_ship_occ()
    dy_probe = int(probe.get('shift_out', 0))

    # 定義每個放置件：name, host_work, src_work, at (x,y,z), box_size_in_01m (sx,sy,sz), pivot, scale, rotate, meta
    # crate: 12x12x12 @0.05m -> scale=0.5 => 6x6x6
    # barrel: 12x12x18 @0.05m -> scale=0.5 => 6x6x9
    # bitt: 4x4x6 @0.05m -> scale=1.0 => 4x4x6
    # lantern: 17x17x36 @0.05m -> scale=0.25 => 4.25x4.25x9
    # door: 2x14x32 @0.05m -> scale=0.5 => 1x7x16
    items = []
    # 1) 貨艙對稱貨箱與酒桶（x=76..136，踩在 hold z=6 上，避開 x=150..185 梯井與桅桿，deco=1）
    for idx, x in enumerate((76, 88, 100), 1):
        items.append((f'貨箱-P{idx}', WORK_HOLD, 'summit-rocher-01m-crate', (x, 62 - dy_probe, 6), (6, 6, 6), '0,0,0', '0.5', '0,0,0', {'deco': 1}))
        items.append((f'貨箱-S{idx}', WORK_HOLD, 'summit-rocher-01m-crate', (x, 83 + dy_probe, 6), (6, 6, 6), '0,0,0', '0.5', '0,0,0', {'deco': 1}))
    for idx, x in enumerate((114, 126), 1):
        items.append((f'貨桶-P{idx}', WORK_HOLD, 'summit-rocher-01m-barrel', (x, 62 - dy_probe, 6), (6, 6, 9), '0,0,0', '0.5', '0,0,0', {'deco': 1}))
        items.append((f'貨桶-S{idx}', WORK_HOLD, 'summit-rocher-01m-barrel', (x, 83 + dy_probe, 6), (6, 6, 9), '0,0,0', '0.5', '0,0,0', {'deco': 1}))

    # 2) 一層屋形兩側儲備木箱（避開中央走道 y=68..82 與門 x=126..134，deco=1）
    for idx, x in enumerate((66, 82), 1):
        items.append((f'屋備箱-P{idx}', WORK_MAIN, 'summit-rocher-01m-crate', (x, 57 - dy_probe, 27), (6, 6, 6), '0,0,0', '0.5', '0,0,0', {'deco': 1}))
        items.append((f'屋備箱-S{idx}', WORK_MAIN, 'summit-rocher-01m-crate', (x, 88 + dy_probe, 27), (6, 6, 6), '0,0,0', '0.5', '0,0,0', {'deco': 1}))

    # 3) 前後甲板繫纜木樁（pinnacle-tekpai-01m-bitt, deco=1）
    for nm, x, y in (('繫纜柱-艏P', 220, 64 - dy_probe), ('繫纜柱-艏S', 220, 83 + dy_probe),
                     ('繫纜柱-艫P', 44,  63 - dy_probe), ('繫纜柱-艫S', 44,  84 + dy_probe)):
        items.append((nm, WORK_MAIN, 'pinnacle-tekpai-01m-bitt', (x, y, 27), (4, 4, 6), '0,0,0', '1.0', '0,0,0', {'deco': 1}))

    # 4) 和式停泊夜燈與御座廊燈（kiara-gozabune-01m-lantern, kind=light, light=amber, 不標 deco）
    # 掛於艫兩側與上層前陽台兩角（實踩甲板面 z=27 與 z=49；保留原 id 以維持 Blockside 掛點一致）
    for nm, host, x, y, z, mid in (
        ('艉燈-P', WORK_MAIN,  35, 62 - dy_probe, 27, 'light-1'),
        ('艉燈-S', WORK_MAIN,  35, 85 + dy_probe, 27, 'light-2'),
        ('廊燈-P', WORK_UPPER, 141, 55 - dy_probe, 49, 'light-3'),
        ('廊燈-S', WORK_UPPER, 141, 92 + dy_probe, 49, 'light-4'),
    ):
        items.append((nm, host, 'kiara-gozabune-01m-lantern', (x, y, z), (4, 4, 9), '0,0,0', '0.25', '0,0,0',
                      {'id': mid, 'kind': 'light', 'light': 'amber'}))

    # 5) 碰撞與落腳檢查（每件盒子內採樣 vs ship_occ，並確認腳下地板實心）
    occ_hits = 0
    unsupported = 0
    boxes = []
    pair_overlaps = 0
    for nm, host, src, (ax, ay, az), (sx, sy, sz), piv, sc, rot, meta in items:
        for dx in range(sx):
            for dy in range(sy):
                for dz in range(sz):
                    wx, wy, wz = ax + dx, ay + dy, az + dz
                    if not (0 <= wx < 300 and 0 <= wy < 151 and 0 <= wz < 210) or occ[wx, wy, wz]:
                        occ_hits += 1
        # 檢查底面中心下方 1 格是否有支撐（船殼或甲板）
        cx, cy = ax + sx // 2, ay + sy // 2
        if not (0 <= cx < 300 and 0 <= cy < 151 and az > 0 and occ[cx, cy, az - 1]):
            unsupported += 1
        b = (ax, ax + sx, ay, ay + sy, az, az + sz)
        for ob in boxes:
            if b[0] < ob[1] and ob[0] < b[1] and b[2] < ob[3] and ob[2] < b[3] and b[4] < ob[5] and ob[4] < b[5]:
                pair_overlaps += 1
        boxes.append(b)

    R = {
        'model_count': len(items),
        'occ_sample_hits': occ_hits,
        'unsupported': unsupported,
        'pair_overlaps': pair_overlaps,
    }
    if probe:
        print(json.dumps({'probe': probe, **R}, ensure_ascii=False))
        return

    with open(os.path.join(HERE, 'verify_fittings.json'), 'w', encoding='utf-8') as f:
        json.dump(R, f, ensure_ascii=False, indent=2)
    print('STATIC_CHECK:', json.dumps(R, ensure_ascii=False))
    if not apply_mode:
        return

    for nm, host, src, (ax, ay, az), _, piv, sc, rot, meta in items:
        scmd.call('work', sub='model', work=host, name=nm, source_work=src,
                  at=f'{ax},{ay},{az}', pivot=piv, scale=sc, rotate=rot, meta=meta, overwrite=1)
    for host in (WORK_HOLD, WORK_MAIN, WORK_UPPER):
        print(host, scmd.call('work', sub='models', work=host).splitlines()[0])
    print('STEP10_OK')


if __name__ == '__main__':
    main()
