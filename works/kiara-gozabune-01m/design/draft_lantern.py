# 高松藩御座船：和式提灯・行燈元件 kiara-gozabune-01m-lantern（0.05 m／格，17×17×36）
#   用途：供高松藩御座船與後續和船共用的立式屋簷和紙燈籠（base/wick/bail 固定點 + kind=light）
#   用法：python -I -X utf8 draft_lantern.py [--apply]
import json, os, sys
import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, 'tools')
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)
import scmd

sys.stdout.reconfigure(encoding='utf-8')

ROOT_WORK = 'kiara-gozabune-01m'
WORK_LANTERN = f'{ROOT_WORK}-lantern'


def pal(hex_value):
    r, g, b = (int(hex_value[i:i + 2], 16) for i in (1, 3, 5))
    return round(r * 7 / 255) * 32 + round(g * 7 / 255) * 4 + round(b * 3 / 255)


C_LACQUER = pal('#241c18')  # 黑漆木框／上下箍／竹骨
C_VERM    = pal('#9e241b')  # 朱漆腳柱／家紋圈
C_GOLD    = pal('#daa520')  # 金銅飾件／釣環
C_PAPER   = pal('#ffe894')  # 和紙暖光紙面
C_PAPER_B = pal('#ffd26a')  # 和紙下陰影／紋帶
C_FLAME   = pal('#ff9820')  # 燈芯暖橘焰
C_ROOF    = pal('#1f4e5f')  # 小青瓦切妻小屋根（呼應本船屋形瓦色）


def build_lantern():
    G = np.zeros((17, 17, 36), np.uint8)
    cx, cy = 8, 8

    # 1) 黑漆十字臺座 + 四角踏腳 (z=0..1，全 6 連通)
    for x in range(4, 13):
        for y in range(4, 13):
            G[x, y, 0] = C_LACQUER
            G[x, y, 1] = C_LACQUER
    for px in (3, 13):
        for py in (3, 13):
            sx = 1 if px == 3 else -1
            sy = 1 if py == 3 else -1
            G[px, py, 0] = C_LACQUER
            G[px + sx, py, 0] = C_LACQUER
            G[px, py + sy, 0] = C_LACQUER
    for px in (4, 12):
        for py in (4, 12):
            G[px, py, 1] = C_GOLD

    # 2) 朱漆四立柱＋橫檔＋中芯柱 (z=2..8)
    for z in range(2, 9):
        for px in (5, 11):
            for py in (5, 11):
                G[px, py, z] = C_GOLD if z == 8 else C_VERM
        if z in (3, 7):
            for d in range(5, 12):
                G[5, d, z] = C_LACQUER
                G[11, d, z] = C_LACQUER
                G[d, 5, z] = C_LACQUER
                G[d, 11, z] = C_LACQUER
        for x in range(7, 10):
            for y in range(7, 10):
                if abs(x - cx) + abs(y - cy) <= 1:
                    G[x, y, z] = C_LACQUER

    # 3) 下曲物箍（燈籠承盤 z=9..10）
    for z in (9, 10):
        for x in range(4, 13):
            for y in range(4, 13):
                if abs(x - cx) == 4 and abs(y - cy) == 4:
                    continue
                G[x, y, z] = C_LACQUER

    # 4) 八角實心和紙燈籠胴體（z=11..25，無封閉空腔）：外層和紙＋四角黑漆縱骨＋竹骨細環＋四面朱點紋，內核以暖橘燈芯實心填滿
    for z in range(11, 26):
        is_rib = z in (14, 18, 22)
        for x in range(3, 14):
            for y in range(3, 14):
                dx, dy = abs(x - cx), abs(y - cy)
                cheb = max(dx, dy)
                manh = dx + dy
                if cheb <= 5 and manh <= 7:
                    if manh <= 4:
                        G[x, y, z] = C_FLAME
                    elif (dx == 4 and dy == 3) or (dx == 3 and dy == 4):
                        G[x, y, z] = C_LACQUER  # 八角折邊黑漆縱骨
                    elif is_rib:
                        G[x, y, z] = C_LACQUER  # 水平細竹骨環
                    elif z in (17, 18, 19) and ((dx == 5 and dy <= 1) or (dy == 5 and dx <= 1)):
                        G[x, y, z] = C_VERM if (z == 18 and (dx == 0 or dy == 0)) else C_PAPER
                    elif z in (11, 25):
                        G[x, y, z] = C_PAPER_B
                    else:
                        G[x, y, z] = C_PAPER

    # 6) 上曲物箍 (z=26..27)
    for z in (26, 27):
        for x in range(4, 13):
            for y in range(4, 13):
                if abs(x - cx) == 4 and abs(y - cy) == 4:
                    continue
                G[x, y, z] = C_LACQUER

    # 7) 切妻反り軒小屋根（z=28..32，全 6 連通，呼應本船青瓦屋頂＋金飾）
    for x in range(2, 15):
        for y in range(2, 15):
            dx, dy = abs(x - cx), abs(y - cy)
            if dx <= 5 and dy <= 5:
                G[x, y, 28] = C_ROOF
            elif (dx == 6 or dy == 6) and not (dx == 6 and dy == 6):
                G[x, y, 28] = C_LACQUER
            if (dx == 5 and dy == 5) or (dx == 6 and dy == 5) or (dx == 5 and dy == 6):
                G[x, y, 29] = C_GOLD if (dx + dy == 11) else C_ROOF
    for x in range(3, 14):
        for y in range(3, 14):
            if abs(x - cx) <= 4 or abs(y - cy) <= 4:
                G[x, y, 29] = C_ROOF
    for x in range(4, 13):
        for y in range(5, 12):
            G[x, y, 30] = C_ROOF
    for x in range(5, 12):
        for y in range(6, 11):
            G[x, y, 31] = C_LACQUER if (abs(y - cy) == 2) else C_ROOF
    # 大棟金棟飾
    for x in range(4, 13):
        G[x, cy, 32] = C_GOLD if x in (4, 8, 12) else C_LACQUER

    # 8) 頂部黃銅釣環 (z=33..35，全 6 連通，bail = (8, 8, 35))
    for dx in (-1, 0, 1):
        G[cx + dx, cy, 33] = C_GOLD
    G[cx - 1, cy, 34] = C_GOLD
    G[cx + 1, cy, 34] = C_GOLD
    for dx in (-1, 0, 1):
        G[cx + dx, cy, 35] = C_GOLD

    return G


def main():
    apply_mode = '--apply' in sys.argv[1:]
    G = build_lantern()
    occ = G > 0
    lab, n = ndimage.label(occ)
    la, na = ndimage.label(~occ)
    border = set(np.unique(np.r_[
        la[0].ravel(), la[-1].ravel(),
        la[:, 0].ravel(), la[:, -1].ravel(),
        la[:, :, 0].ravel(), la[:, :, -1].ravel(),
    ]))
    cav = len([i for i in range(1, na + 1) if i not in border])
    stats = {
        'work': WORK_LANTERN,
        'cells': int(occ.sum()),
        'components': int(n),
        'cavities': cav,
        'bbox': [int(np.where(occ.any(axis=(1, 2)))[0].min()), int(np.where(occ.any(axis=(0, 2)))[0].min()), int(np.where(occ.any(axis=(0, 1)))[0].min()),
                 int(np.where(occ.any(axis=(1, 2)))[0].max()), int(np.where(occ.any(axis=(0, 2)))[0].max()), int(np.where(occ.any(axis=(0, 1)))[0].max())],
    }
    print('STATIC_CHECK:', json.dumps(stats, ensure_ascii=False))
    if not apply_mode:
        return

    mask_path = os.path.join(HERE, 'masks', 'deco', 'lantern.vox.txt')
    os.makedirs(os.path.dirname(mask_path), exist_ok=True)
    xs, ys, zs = np.nonzero(G)
    lines = ['# kiara-gozabune-01m-lantern (x,y,z,color_idx)']
    lines.extend(f'{int(x)},{int(y)},{int(z)},{int(G[x, y, z])}' for x, y, z in zip(xs, ys, zs))
    with open(mask_path, 'wb') as f:
        f.write(('\n'.join(lines) + '\n').encode('utf-8'))

    if not os.path.exists(os.path.join(os.path.dirname(HERE), '..', WORK_LANTERN, 'work.json')):
        print(scmd.call('work', sub='create', work=WORK_LANTERN, title='高松藩御座船 和式提灯（0.05 m／格）',
                        size='17,17,36', parent_work=ROOT_WORK))
    print(scmd.call('work', sub='update', work=WORK_LANTERN, tags='sub', meters_per_voxel='0.05'))
    st = scmd.call('stats', work=WORK_LANTERN)
    if 'total_voxels = 0' in st:
        print(scmd.call('stampvox', work=WORK_LANTERN, voxels=mask_path.replace('\\', '/'),
                        at='0,0,0', expect_pixels=str(stats['cells']), draft='0'))
    for nm, at, note in (
        ('base', '8,8,0', '台座底中心（甲板落地基準）'),
        ('wick', '8,8,18', '燈芯中心：遊戲在此放置暖色點光源'),
        ('bail', '8,8,35', '頂部釣環'),
    ):
        print(scmd.call('work', sub='anchor', work=WORK_LANTERN, name=nm, at=at, note=note, overwrite=1))
    print(scmd.call('work', sub='meta', work=WORK_LANTERN, part='work',
                    meta={'kind': 'light', 'light': 'amber', 'light_color': '#ffb85c'}))
    print('LANTERN_OK')


if __name__ == '__main__':
    main()
