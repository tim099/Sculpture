# 高松藩御座船 步驟 7：單根和船帆柱（kiara-gozabune-01m-mast）與沿用帆桁檢查
#   產生：masks/masts/mast.vox.txt、verify_masts.json
import os, sys, json, hashlib, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lines as HL

sys.stdout.reconfigure(encoding='utf-8')


def pal(hex_value):
    r, g, b = (int(hex_value[i:i + 2], 16) for i in (1, 3, 5))
    return round(r * 7 / 255) * 32 + round(g * 7 / 255) * 4 + round(b * 3 / 255)


C_MAST_DARK  = pal('#5a3a25')  # 帆柱深檜木／鐵箍
C_MAST_LIGHT = pal('#9a693d')  # 帆柱本體木色
C_GOLD       = pal('#daa520')  # 帆柱頂端金箍飾
C_LACQ       = pal('#241c18')  # 黑漆柱箍／滑車頭（semi）


def load_existing(sx, sy, sz):
    occ = np.zeros((sx, sy, sz), bool)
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


def build(plan, probe=None):
    SX, SY, SZ = plan['space']['assembly']  # 300, 151, 210
    yc = plan['space']['yc']                # 75
    mx = plan['layout']['mast']['v']['x']   # 182
    z0 = plan['layout']['mast']['v']['z_step']  # 6 (踩在貨艙地板 z=5 之上)
    z1 = plan['layout']['mast']['v']['z_top']   # 192
    if probe:
        mx += int(probe.get('mast_dx', 0))

    mast = np.zeros((SX, SY, SZ), np.uint8)
    for z in range(z0, z1 + 1):
        if z <= 145:
            # 下段方柱切角（3x3，x=mx-1..mx+1, y=yc-1..yc+1），每隔 24 格設黑漆鐵箍
            is_band = (z in (27, 28, 60, 90, 120, 145))
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    if is_band:
                        mast[mx + dx, yc + dy, z] = C_LACQ
                    else:
                        mast[mx + dx, yc + dy, z] = C_MAST_DARK if (dx == 1) else C_MAST_LIGHT
        elif z <= 178:
            # 中上段略收窄成十字／3x1 柱身
            for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                mast[mx + dx, yc + dy, z] = C_LACQ if z == 165 else C_MAST_LIGHT
        elif z <= 187:
            # 桅首段與和船滑車頭（semi）
            if 185 <= z <= 187:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        mast[mx + dx, yc + dy, z] = C_LACQ
            else:
                mast[mx, yc, z] = C_MAST_LIGHT
                mast[mx - 1, yc, z] = C_MAST_DARK
        else:
            # 金頂帽
            mast[mx, yc, z] = C_GOLD if z >= 191 else C_LACQ

    # 檢查與現有船體／甲板／屋形的重疊
    ship_occ = load_existing(SX, SY, SZ)
    overlap_ship = int(((mast > 0) & ship_occ).sum())

    # 檢查沿用之帆桁（sirius-bezaisen-01m-yard: 4x110x6, pivot=1,54,2, ear-p=1,8,2, ear-s=1,100,2）
    # 以 scale=1.15 掛於 at=(186, 75, 180)（桅前方 4 格），繞 Z 軸 ±40° 擺動檢查與桅、屋頂碰撞
    yard_at = (186.0, 75.0, 180.0)
    scale = 1.15
    yard_hits_ship_or_mast = 0
    for deg in range(-40, 41, 5):
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        for y_local in range(5, 104):
            dy_l = (y_local - 54.0) * scale
            for dx_l in (-1.0 * scale, 0.0, 1.0 * scale):
                wx = int(round(yard_at[0] + dx_l * ca - dy_l * sa))
                wy = int(round(yard_at[1] + dx_l * sa + dy_l * ca))
                for dz_l in (0.0, 1.0):
                    wz = int(round(yard_at[2] + dz_l * scale))
                    if 0 <= wx < SX and 0 <= wy < SY and 0 <= wz < SZ:
                        if ship_occ[wx, wy, wz] or mast[wx, wy, wz] > 0:
                            yard_hits_ship_or_mast += 1

    return {
        'mast': mast,
        'cells': int((mast > 0).sum()),
        'overlap_ship': overlap_ship,
        'yard_swing_hits': yard_hits_ship_or_mast,
        'mast_x': mx,
    }


def write_mask(arr, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    xs, ys, zs = np.nonzero(arr)
    lines = ['# kiara-gozabune-01m-mast (x,y,z,color_idx)']
    lines.extend(f'{int(x)},{int(y)},{int(z)},{int(arr[x, y, z])}' for x, y, z in zip(xs, ys, zs))
    data = ('\n'.join(lines) + '\n').encode('utf-8')
    with open(path, 'wb') as f:
        f.write(data)
    return hashlib.sha256(data).hexdigest().upper()


def main():
    plan = HL.load_plan()
    res = build(plan)
    neg = build(plan, probe={'mast_dx': 3})  # 往 +X 移 3 格應撞進 main deck 桅孔邊緣
    sha = write_mask(res['mast'], os.path.join(HERE, 'masks', 'masts', 'mast.vox.txt'))
    out = {
        'cells': res['cells'],
        'sha256': sha,
        'overlap_ship': res['overlap_ship'],
        'yard_swing_hits': res['yard_swing_hits'],
        'negative_probe_dx3_overlap_ship': neg['overlap_ship'],
    }
    with open(os.path.join(HERE, 'verify_masts.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
