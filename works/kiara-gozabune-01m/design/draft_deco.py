# 高松藩御座船 步驟 6：屋形障子窗玻璃（material=glass）與可隱藏御座裝飾（deco=1）
#   產生：
#   - masks/deco/glass.vox.txt       (kiara-gozabune-01m-glass, 關聯 material=glass)
#   - masks/deco/crest.vox.txt       (kiara-gozabune-01m-crest, 外部模型 deco=1)
#   - masks/deco/ridge_finial.vox.txt(kiara-gozabune-01m-ridge-finial, 外部模型 deco=1)
#   - masks/deco/miyoshi_cap.vox.txt (kiara-gozabune-01m-miyoshi-cap, 外部模型 deco=1)
#   - masks/deco/manmaku.vox.txt     (kiara-gozabune-01m-manmaku, 外部模型 deco=1)
#   - verify_deco.json
import os, sys, json, hashlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lines as HL

sys.stdout.reconfigure(encoding='utf-8')


def pal(hex_value):
    r, g, b = (int(hex_value[i:i + 2], 16) for i in (1, 3, 5))
    return round(r * 7 / 255) * 32 + round(g * 7 / 255) * 4 + round(b * 3 / 255)


C_GLASS  = pal('#dcebf0')   # 淡藍白和紙／玻璃窗格（material=glass 時半透明顯色）
C_GOLD   = pal('#e2b128')   # 金箔紋飾
C_LACQ   = pal('#241c18')   # 黑漆底框
C_PURPLE = pal('#6b3b8c')   # 古代紫幔幕（高松藩御召御座船幔幕）
C_WHITE  = pal('#ebe5d5')   # 白絹紋帶
C_VERM   = pal('#b62418')   # 朱漆飾邊


def load_masks(sx, sy, sz):
    occ = np.zeros((sx, sy, sz), bool)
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


def write_mask(arr, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    xs, ys, zs = np.nonzero(arr)
    lines = [f'# {os.path.basename(path)} (x,y,z,color_idx)']
    lines.extend(f'{int(x)},{int(y)},{int(z)},{int(arr[x, y, z])}' for x, y, z in zip(xs, ys, zs))
    data = ('\n'.join(lines) + '\n').encode('utf-8')
    with open(path, 'wb') as f:
        f.write(data)
    return int(len(xs)), hashlib.sha256(data).hexdigest().upper()


def build(plan, probe=None):
    SX, SY, SZ = plan['space']['hull']
    yc = plan['space']['yc']
    ship_occ = load_masks(SX, SY, SZ)

    # ── 1. 障子窗玻璃（精確填入一層與二層屋形窗洞，1 格厚且 0 重疊） ──
    glass = np.zeros((SX, SY, SZ), np.uint8)
    # 一層屋形窗洞：x0=56, x1=148, y0=53, y1=97, z=35..42
    for x in range(56, 149):
        for y in range(53, 98):
            on_x = x in (56, 148)
            on_y = y in (53, 97)
            if not (on_x or on_y):
                continue
            if on_x and x == 148 and 70 <= y <= 80:
                continue
            if on_x and x == 56 and 71 <= y <= 79:
                continue
            if on_y and 126 <= x <= 134:
                continue
            if (on_y and (x - 56) % 12 in range(4, 9)) or (on_x and abs(y - yc) in range(9, 15)):
                for z in range(35, 43):
                    if not ship_occ[x, y, z]:
                        glass[x, y, z] = C_GLASS
    # 二層御座の間窗洞：x0=66, x1=136, y0=58, y1=92, z=56..63
    for x in range(66, 137):
        for y in range(58, 93):
            on_x = x in (66, 136)
            on_y = y in (58, 92)
            if not (on_x or on_y):
                continue
            if (on_x and x == 136 and 71 <= y <= 79) or (on_y and 98 <= x <= 104):
                continue
            if (on_y and (x - 66) % 14 in range(4, 10)) or (on_x and abs(y - yc) in range(6, 12)):
                for z in range(56, 64):
                    if not ship_occ[x, y, z]:
                        glass[x, y, z] = C_GLASS

    # ── 2. 藩紋牌匾模型（9x3x9，0.1 m/格，掛於上層正門上方與船尾門上方，deco=1） ──
    crest = np.zeros((3, 9, 9), np.uint8)
    for y in range(9):
        for z in range(9):
            dy, dz = y - 4, z - 4
            r2 = dy * dy + dz * dz
            if r2 <= 18:
                if abs(dy) == 4 or abs(dz) == 4 or 12 <= r2 <= 18:
                    crest[1, y, z] = C_GOLD
                else:
                    crest[1, y, z] = C_LACQ
                # 三葉葵紋抽象星瓣
                if (dy == 0 and dz in (1, 2)) or (dz == -1 and dy in (-2, 2)) or (dy == 0 and dz == 0):
                    crest[2, y, z] = C_GOLD
                    crest[0, y, z] = C_GOLD
            elif y in (0, 8) and z in (0, 8):
                crest[1, y, z] = C_GOLD

    # ── 3. 大棟鬼瓦／金龍飾冠（7x5x7，置於屋頂前後脊端，deco=1） ──
    finial = np.zeros((7, 5, 7), np.uint8)
    for z in range(4):
        for x in range(1, 6):
            for y in range(1, 4):
                finial[x, y, z] = C_LACQ if z < 2 else C_GOLD
    # 捲曲尾冠
    for z in range(4, 7):
        finial[3, 2, z] = C_GOLD
        finial[2, 2, z] = C_GOLD if z == 4 else C_VERM
    finial[4, 2, 5] = C_GOLD

    # ── 4. 水押（miyoshi）金箔包頭冠（5x5x6，套於船首水押頂端 x=275,y=75,z=49，deco=1） ──
    mcap = np.zeros((5, 5, 6), np.uint8)
    for x in range(1, 4):
        for y in range(1, 4):
            mcap[x, y, 0] = C_LACQ
            mcap[x, y, 1] = C_GOLD
    for x in range(2, 4):
        mcap[x, 2, 2] = C_GOLD
        mcap[x, 2, 3] = C_GOLD
    mcap[3, 2, 4] = C_GOLD
    mcap[4, 2, 5] = C_GOLD

    # ── 5. 古代紫白條幔幕（單幅 12x1x4，懸於二層屋形上簷兩側窗上緣下方或下簷邊，deco=1） ──
    manmaku = np.zeros((12, 1, 4), np.uint8)
    for x in range(12):
        for z in range(4):
            if z == 3:
                manmaku[x, 0, z] = C_WHITE
            elif z == 0 and x % 2 == 0:
                continue  # 下緣波浪垂簾
            else:
                manmaku[x, 0, z] = C_WHITE if (x % 6 == 3 and z == 2) else C_PURPLE

    # 檢查裝飾在組裝體位置與船體/甲板的重疊
    # placements in assembly space (at = 0-indexed anchor offset matching model pivot)
    shift_in = int(probe.get('shift_in', 0)) if probe else 0
    placements = [
        ('紋章-上屋前', crest,  (137 - shift_in, 71, 65)),  # 上屋正門上方門楣處（x=137..139 靠門額外側）
        ('紋章-上屋後', crest,  (63 + shift_in, 71, 65)),   # 上屋後方（x=63..65）
        ('大棟飾-前',   finial, (135, 73, 79 - shift_in)),
        ('大棟飾-後',   finial, (60,  73, 79 - shift_in)),
        ('水押金冠',    mcap,   (274 - shift_in, 73, 50)),
    ]
    # 兩舷二層簷下幔幕（避開門與窗框，掛在 y=57 靠外側與 y=93 靠外側，z=64..67 屋簷正下方）
    for idx, x0 in enumerate((70, 84, 108, 122), 1):
        placements.append((f'幔幕-P{idx}', manmaku, (x0, 57 + shift_in, 64)))
        placements.append((f'幔幕-S{idx}', manmaku, (x0, 93 - shift_in, 64)))

    deco_occ = np.zeros((SX, SY, SZ), bool)
    deco_hits = 0
    for pname, mod, (ax, ay, az) in placements:
        xs, ys, zs = np.nonzero(mod)
        for mx, my, mz in zip(xs, ys, zs):
            wx, wy, wz = ax + int(mx), ay + int(my), az + int(mz)
            if 0 <= wx < SX and 0 <= wy < SY and 0 <= wz < SZ:
                if ship_occ[wx, wy, wz]:
                    deco_hits += 1
                deco_occ[wx, wy, wz] = True

    glass_hits = int(((glass > 0) & ship_occ).sum())
    return {
        'glass': glass,
        'crest': crest,
        'finial': finial,
        'mcap': mcap,
        'manmaku': manmaku,
        'placements': placements,
        'glass_cells': int((glass > 0).sum()),
        'glass_hits': glass_hits,
        'deco_hits': deco_hits,
        'deco_cells_total': int(deco_occ.sum()),
    }


def main():
    plan = HL.load_plan()
    res = build(plan)
    neg = build(plan, probe={'shift_in': 2})
    paths = {}
    for nm in ('glass', 'crest', 'finial', 'mcap', 'manmaku'):
        cnt, sha = write_mask(res[nm], os.path.join(HERE, 'masks', 'deco', f'{nm}.vox.txt'))
        paths[nm] = {'cells': cnt, 'sha256': sha}
    out = {
        'masks': paths,
        'glass_hits': res['glass_hits'],
        'deco_hits': res['deco_hits'],
        'deco_cells_total': res['deco_cells_total'],
        'negative_probe_shift_in_2_deco_hits': neg['deco_hits'],
    }
    with open(os.path.join(HERE, 'verify_deco.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
