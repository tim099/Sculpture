# 高松藩御座船 甲板・二層屋形・梯子（TASK-1414 步驟 5）
#   產生：
#   - masks/decks/hold.vox.txt   (kiara-gozabune-01m-deck-hold, level=0)
#   - masks/decks/main.vox.txt   (kiara-gozabune-01m-deck-main, level=1, 含櫓床走道與一層屋形)
#   - masks/decks/upper.vox.txt  (kiara-gozabune-01m-deck-upper, level=2, 含二層御座の間與入母屋屋頂)
#   - masks/decks/ladders.vox.txt (kiara-gozabune-01m-ladders, hold-ladder 與 upper-ladder)
#   - verify_decks.json, sheet02_decks_v1.png
import os, sys, json, hashlib
import numpy as np
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lines as HL

sys.stdout.reconfigure(encoding='utf-8')


def V(d):
    return d['v'] if isinstance(d, dict) and 'v' in d else d


def pal(hex_value):
    r, g, b = (int(hex_value[i:i + 2], 16) for i in (1, 3, 5))
    return round(r * 7 / 255) * 32 + round(g * 7 / 255) * 4 + round(b * 3 / 255)


def rgb(i):
    return ((i >> 5 & 7) * 255 // 7, (i >> 2 & 7) * 255 // 7, (i & 3) * 255 // 3)


def font(sz):
    for f in ('C:/Windows/Fonts/msjh.ttc', 'C:/Windows/Fonts/msyh.ttc', 'C:/Windows/Fonts/arial.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


# 調色盤（RGB332）
C_DECK_A = pal('#c59a64')   # 主甲板／櫓床木紋 A
C_DECK_B = pal('#b68b56')   # 主甲板／櫓床木紋 B
C_BEAM   = pal('#6e4828')   # 橫樑深木
C_HOLD   = pal('#a67c49')   # 貨艙鋪板
C_TATAMI = pal('#9cb06d')   # 御座の間疊蓆（青綠藺草）
C_EDGE   = pal('#2a201b')   # 疊邊／黑漆柱樑
C_WALL_W = pal('#eae2cf')   # 屋形白灰壁／障子格框
C_WALL_V = pal('#b62418')   # 朱漆柱／欄干
C_GOLD   = pal('#daa520')   # 金箔飾條
C_ROOF_A = pal('#333840')   # 入母屋銅瓦／檜皮葺深青灰
C_ROOF_B = pal('#464c54')   # 屋瓦脊線亮面
C_LADDER = pal('#8a572c')   # 梯級木色
C_RAIL   = pal('#241c18')   # 扶手黑漆


def load_hull_occ(sx, sy, sz):
    p = os.path.join(HERE, 'masks', 'hull', 'hull.vox.txt')
    arr = np.loadtxt(p, delimiter=',', comments='#', dtype=np.int32, ndmin=2, encoding='utf-8')
    occ = np.zeros((sx, sy, sz), bool)
    occ[arr[:, 0], arr[:, 1], arr[:, 2]] = True
    return occ


def plank_color(x, y):
    return C_DECK_A if ((y // 2 + x // 12) % 2 == 0) else C_DECK_B


def build(plan, probe=None):
    SX, SY, SZ = plan['space']['hull']  # 300, 151, 90 (屋形頂 z<=80 在 hull 框 90 內，完全兼容)
    L = HL.Lines(plan)
    yc = L.YC
    hull_occ = load_hull_occ(SX, SY, SZ)

    hold = np.zeros((SX, SY, SZ), np.uint8)
    main = np.zeros((SX, SY, SZ), np.uint8)
    upper = np.zeros((SX, SY, SZ), np.uint8)
    ladders = np.zeros((SX, SY, SZ), np.uint8)

    # ── 1. 下層貨艙甲板 (level=0, walk_z=6, z=5 鋪板, z=4 橫樑) ──
    for x in range(54, 207):
        # 留 x=54..55 與 205..206 邊縫或排水槽不封死底部空腔
        hb5 = int(np.floor(float(L.hb(x + 0.5, 5.5))))
        hb4 = int(np.floor(float(L.hb(x + 0.5, 4.5))))
        for y in range(yc - hb5 + 1, yc + hb5):
            if not hull_occ[x, y, 5]:
                # 中線 x%20==0 留 1 格排水孔防閉氣空腔
                if y == yc and x % 20 == 0:
                    continue
                hold[x, y, 5] = C_HOLD if (y % 3) else C_BEAM
        if x % 8 == 0:
            for y in range(yc - hb4 + 1, yc + hb4):
                if not hull_occ[x, y, 4] and y != yc:
                    hold[x, y, 4] = C_BEAM

    # ── 2. 主甲板＋外伸櫓床＋一層屋形 (level=1, walk_z=27, z=26 鋪板, z=25 橫樑) ──
    rd = V(plan['hull_build']['rodoko'])
    mast_x = V(plan['layout']['mast'])['x']  # 182
    for x in range(32, 257):
        # 船殼內側鋪板
        z_sh = float(L.zs(x + 0.5))
        # 主甲板水平在 z=26（若船殼底已高於 24 的極端前部則止於內緣）
        zb = float(L.zb(x + 0.5))
        if zb >= 24:
            continue
        hb26 = int(np.floor(float(L.hb(x + 0.5, 26.5))))
        hb25 = int(np.floor(float(L.hb(x + 0.5, 25.5))))
        # 貨艙梯井開孔 x=152..172, y=72..78（z=25,26 留空）；桅孔 x=180..184, y=73..77
        for y in range(yc - hb26, yc + hb26 + 1):
            if 152 <= x <= 172 and 72 <= y <= 78:
                continue
            if mast_x - 2 <= x <= mast_x + 2 and yc - 2 <= y <= yc + 2:
                continue
            if not hull_occ[x, y, 26]:
                main[x, y, 26] = plank_color(x, y)
        # 貨艙梯井圍板（兩側與前緣 z=27，後緣 x=152..153 留口上梯）
        if 152 <= x <= 173:
            for y in (71, 79):
                if not hull_occ[x, y, 27]:
                    main[x, y, 27] = C_BEAM
        if x == 173:
            for y in range(71, 80):
                if not hull_occ[x, y, 27]:
                    main[x, y, 27] = C_BEAM
        # 橫樑 z=25
        if x % 6 == 0:
            for y in range(yc - hb25, yc + hb25 + 1):
                if 152 <= x <= 172 and 72 <= y <= 78:
                    continue
                if mast_x - 2 <= x <= mast_x + 2 and yc - 2 <= y <= yc + 2:
                    continue
                if not hull_occ[x, y, 25]:
                    main[x, y, 25] = C_BEAM
        # 外伸櫓床走道鋪滿（x=56..150，從船殼內側到垣立內側 y_out-1）
        if rd['x0'] <= x <= rd['x1']:
            hb_top = int(round(float(L.Bs(x + 0.5))))
            y_out = hb_top + rd['overhang']
            for sgn in (-1, 1):
                for d in range(hb_top - 1, y_out):
                    yy = yc + sgn * d
                    if not hull_occ[x, yy, 26]:
                        main[x, yy, 26] = plank_color(x, yy)

    # 一層屋形（x=56..148, y=53..97, z=27..46）
    # 四壁：黑漆柱（每 12 格一根）＋白壁／紅腰板，保留前後通廊與兩側櫓床門
    y0_1, y1_1 = 53, 97
    x0_1, x1_1 = 56, 148
    for x in range(x0_1, x1_1 + 1):
        for y in range(y0_1, y1_1 + 1):
            on_x = x in (x0_1, x1_1)
            on_y = y in (y0_1, y1_1)
            if not (on_x or on_y):
                continue
            is_door = False
            # 前正門 (x=148, y=70..80) 與 後操舵門 (x=56, y=71..79)
            if on_x and x == x1_1 and 70 <= y <= 80:
                is_door = True
            if on_x and x == x0_1 and 71 <= y <= 79:
                is_door = True
            # 兩側登櫓床邊門 (x=126..134)
            if on_y and 126 <= x <= 134:
                is_door = True
            # 柱與牆高 z=27..46
            is_pillar = (x in (x0_1, x1_1) or (x - x0_1) % 12 == 0) and (y in (y0_1, y1_1) or (y - y0_1) % 11 == 0)
            for z in range(27, 47):
                if is_door and z <= 42:
                    continue
                if hull_occ[x, y, z]:
                    continue
                if is_pillar or z in (27, 45, 46):
                    main[x, y, z] = C_EDGE
                elif z <= 31:
                    main[x, y, z] = C_WALL_V
                elif 35 <= z <= 42 and not is_door:
                    # 障子窗格空位（留給步驟 6 放玻璃，先挖空或留框格）
                    if ((on_y and (x - x0_1) % 12 in range(4, 9)) or (on_x and abs(y - yc) in range(9, 15))):
                        continue
                    main[x, y, z] = C_WALL_W
                else:
                    main[x, y, z] = C_WALL_W

    # 一層屋形內部地板鋪疊蓆（御座隨從廳 x=58..146, y=55..95, z=26）與隔間障子柱（保留寬敞走廊）
    for x in range(58, 147):
        for y in range(55, 96):
            if 108 <= x <= 136 and 72 <= y <= 78:
                continue  # 上二層樓梯腳區域保留木地板
            if abs(y - yc) <= 5:
                continue  # 中央木通廊
            if main[x, y, 26] in (C_DECK_A, C_DECK_B):
                if (x - 58) % 18 == 0 or (y - 55) % 10 == 0:
                    main[x, y, 26] = C_EDGE
                else:
                    main[x, y, 26] = C_TATAMI

    # ── 3. 二層屋形「御座の間」＋迴廊＋入母屋屋頂 (level=2, walk_z=49, z=48 地板, z=47 樑) ──
    # 下層屋頂/二層地板平台延伸至 x=56..148, y=53..97（前後與一層屋形外牆 x0_1..x1_1 完全切齊，消除前後頂端縫隙）
    # 樓梯井（upper-ladder 貫穿處）：x=114..135, y=72..78
    ux0, ux1 = (60, 146) if (probe and probe.get('upper_shrink_test')) else (x0_1, x1_1)
    for x in range(ux0, ux1 + 1):
        for y in range(y0_1, y1_1 + 1):
            if 114 <= x <= 135 and 72 <= y <= 78:
                continue
            upper[x, y, 48] = C_TATAMI if (68 <= x <= 134 and 60 <= y <= 90 and abs(y - yc) > 4) else plank_color(x, y)
            if x % 6 == 0 or x in (ux0, ux1) or y in (y0_1, y1_1):
                upper[x, y, 47] = C_BEAM
    # 二層迴廊黑漆欄干（y=53, 97 與前後緣 x=ux0, ux1）
    for x in range(ux0, ux1 + 1):
        for y in range(y0_1, y1_1 + 1):
            if x in (ux0, ux1) or y in (y0_1, y1_1):
                for z in (49, 50, 51):
                    if z == 50 and (x + y) % 3 != 0:
                        continue
                    upper[x, y, z] = C_WALL_V if z == 50 else C_EDGE

    # 二層御座の間壁體（x=66..136, y=58..92, z=49..68）
    x0_2, x1_2 = 66, 136
    y0_2, y1_2 = 58, 92
    for x in range(x0_2, x1_2 + 1):
        for y in range(y0_2, y1_2 + 1):
            on_x = x in (x0_2, x1_2)
            on_y = y in (y0_2, y1_2)
            if not (on_x or on_y):
                continue
            # 前門出前陽台 (x=136, y=71..79) ＋ 兩側廊道門 (y=58/92, x=98..104)
            is_door = (on_x and x == x1_2 and 71 <= y <= 79) or (on_y and 98 <= x <= 104)
            is_pillar = (x in (x0_2, x1_2) or (x - x0_2) % 14 == 0) and (y in (y0_2, y1_2) or (y - y0_2) % 17 == 0)
            for z in range(49, 69):
                if is_door and z <= 64:
                    continue
                if is_pillar or z in (49, 67, 68):
                    upper[x, y, z] = C_EDGE
                elif z <= 53:
                    upper[x, y, z] = C_WALL_V
                elif 56 <= z <= 63:
                    # 障子窗格（步驟 6 裝玻璃）
                    if (on_y and (x - x0_2) % 14 in range(4, 10)) or (on_x and abs(y - yc) in range(6, 12)):
                        continue
                    upper[x, y, z] = C_WALL_W
                else:
                    upper[x, y, z] = C_WALL_W

    # 入母屋式大屋頂（x=58..144, y=52..98, z=68..78；簷口微揚、中央高脊）
    for x in range(58, 145):
        for y in range(52, 99):
            dy = abs(y - yc)
            dx_end = min(x - 58, 144 - x)
            # 兩坡主頂（依 dy 升高）與前後切妻收斂（依 dx_end 限制頂高）
            z_eave = 68 if dy <= 21 else 69
            z_ridge = min(77, 68 + max(0, (23 - dy) // 2))
            if dx_end < 10:
                z_ridge = min(z_ridge, 68 + dx_end)
            for z in range(z_eave, z_ridge + 1):
                on_wall_line = (x in (x0_2, x1_2) and y0_2 <= y <= y1_2) or (y in (y0_2, y1_2) and x0_2 <= x <= x1_2)
                if z == z_ridge or (z == z_ridge - 1 and z_ridge > z_eave) or dy >= 22 or dx_end <= 1 or on_wall_line:
                    is_rib = (x % 6 == 0)
                    upper[x, y, z] = C_ROOF_B if (z == 77 or is_rib) else C_ROOF_A
            # 大棟金箔棟飾
            if dy <= 1 and 66 <= x <= 136:
                upper[x, y, 78] = C_GOLD if (x in (66, 67, 135, 136) or x % 10 == 0) else C_EDGE

    # ── 4. 兩座樓梯 (kiara-gozabune-01m-ladders) ──
    # A) hold-ladder: hold(walk_z=6) -> main(walk_z=27)
    #    foot=(174,75,6), lo=(172,75,7), hi=(152,75,27), head=(150,75,27)
    #    從 x=172 (z=7) 往 -X 升至 x=152 (z=27)，每步 1 格高、寬 y=73..77，兩側扶手 y=72,78
    for i in range(21):
        x = 172 - i
        z = 7 + i
        for y in range(73, 78):
            ladders[x, y, z - 1] = C_LADDER
            ladders[x, y, z] = C_LADDER
        for y in (72, 78):
            ladders[x, y, z + 1] = C_RAIL
            ladders[x, y, z + 2] = C_RAIL

    # B) upper-ladder: main(walk_z=27) -> upper(walk_z=49)
    #    foot=(112,75,27), lo=(114,75,28), hi=(135,75,49), head=(137,75,49)
    #    --probe=no_upper_ladder=1 時不放階梯（用於 walkback 反向對照）
    if not (probe and probe.get('no_upper_ladder')):
        for i in range(22):
            x = 114 + i
            z = 28 + i
            for y in range(73, 78):
                ladders[x, y, z - 1] = C_LADDER
                ladders[x, y, z] = C_LADDER
            for y in (72, 78):
                ladders[x, y, z + 1] = C_RAIL
                ladders[x, y, z + 2] = C_RAIL

    return hull_occ, hold, main, upper, ladders


def check_walkback(hull_occ, hold, main, upper, ladders, drop_upper=False):
    SX, SY, SZ = hull_occ.shape
    S = hull_occ | (hold > 0) | (main > 0) | (upper > 0) | (ladders > 0)
    HEAD, UP, DOWN = 12, 6, 8  # 比 81_fps 更嚴：頭上 1.2 m (12 格) 全空
    st = np.zeros_like(S)
    st[:, :, 1:] = S[:, :, :-1] & ~S[:, :, 1:]
    for h in range(1, HEAD):
        st[:, :, 1:-h] &= ~S[:, :, 1 + h:]
    st[:, :, -HEAD:] = False
    idx = -np.ones(S.shape, np.int64)
    P = np.argwhere(st)
    n = len(P)
    idx[tuple(P.T)] = np.arange(n)

    offs = sorted(range(-DOWN, UP + 1), key=lambda o: (abs(o), -o))
    rows, cols = [], []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = P[:, 0] + dx, P[:, 1] + dy
        ok = (nx >= 0) & (nx < SX) & (ny >= 0) & (ny < SY)
        todo = np.nonzero(ok)[0]
        for o in offs:
            if not len(todo):
                break
            z = P[todo, 2] + o
            zin = (z >= 0) & (z < SZ)
            t = todo[zin]
            j = idx[nx[t], ny[t], z[zin]]
            hit = j >= 0
            rows.append(t[hit]); cols.append(j[hit])
            done = np.zeros(n, bool); done[t[hit]] = True
            todo = todo[~done[todo]]

    def snap(pt):
        x, y, z = pt
        for dz in (0, 1, -1, 2, -2):
            for dx in (0, 1, -1):
                for dy in (0, 1, -1):
                    q = (x + dx, y + dy, z + dz)
                    if 0 <= q[0] < SX and 0 <= q[1] < SY and 0 <= q[2] < SZ and idx[q] >= 0:
                        return int(idx[q])
        return -1

    lad_pts = [
        ('hold-ladder', (174, 75, 6), (150, 75, 27)),
        ('upper-ladder', (112, 75, 27), (137, 75, 49)),
    ]
    for name, fpt, hpt in lad_pts:
        if drop_upper and name == 'upper-ladder':
            continue
        ia, ib = snap(fpt), snap(hpt)
        if ia >= 0 and ib >= 0:
            rows.append(np.array([ia, ib])); cols.append(np.array([ib, ia]))

    M = csr_matrix((np.ones(sum(len(r) for r in rows), np.int8),
                    (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    # 起點：登船口主甲板（x=156, y=49, z=27 — 鄰近 P 舷登船口 x=151..163）
    s_gangway = snap((156, 49, 27))
    s_hold = snap((120, 75, 6))
    s_lower_yakata = snap((95, 75, 27))
    s_upper_goza = snap((100, 75, 49))
    s_upper_verandah = snap((141, 75, 49))

    fwd = np.zeros(n, bool)
    back = np.zeros(n, bool)
    if s_gangway >= 0:
        fwd[breadth_first_order(M, s_gangway, directed=True, return_predecessors=False)] = True
        back[breadth_first_order(M.T.tocsr(), s_gangway, directed=True, return_predecessors=False)] = True

    return {
        'standable_cells': int(n),
        'gangway_to_hold': bool(s_hold >= 0 and fwd[s_hold] and back[s_hold]),
        'gangway_to_lower_yakata': bool(s_lower_yakata >= 0 and fwd[s_lower_yakata] and back[s_lower_yakata]),
        'gangway_to_upper_goza': bool(s_upper_goza >= 0 and fwd[s_upper_goza] and back[s_upper_goza]),
        'gangway_to_upper_verandah': bool(s_upper_verandah >= 0 and fwd[s_upper_verandah] and back[s_upper_verandah]),
        'trapped_cells_from_gangway': int((fwd & ~back).sum()),
    }


def check_yakata_enclosure(hull_occ, hold, main, upper, ladders):
    """檢查一層與二層屋形頂板／屋簷與牆頂接縫，確保前後左右皆無垂直或水平透天縫隙。"""
    S = hull_occ | (hold > 0) | (main > 0) | (upper > 0) | (ladders > 0)

    # 一層屋形：x=56..148, y=53..97, 牆高 z=27..46, 頂板／樑 z=47..48（扣除外梯井 114..135, 72..78）
    ceil_1f_gaps = []
    for x in range(56, 149):
        for y in range(53, 98):
            if 114 <= x <= 135 and 72 <= y <= 78:
                continue
            if not S[x, y, 47:50].any():
                ceil_1f_gaps.append((x, y))

    perim_1f_holes = {}
    for z in range(44, 49):
        holes = 0
        for x in range(56, 149):
            for y in range(53, 98):
                if (x in (56, 148) or y in (53, 97)) and not S[x, y, z]:
                    holes += 1
        perim_1f_holes[f'z{z}'] = holes

    # 二層屋形：x=66..136, y=58..92, 牆高 z=49..68, 大屋頂 z=68..78
    roof_2f_gaps = 0
    for x in range(66, 137):
        for y in range(58, 93):
            if not S[x, y, 67:80].any():
                roof_2f_gaps += 1

    perim_2f_holes = {}
    for z in range(65, 70):
        holes = 0
        for x in range(66, 137):
            for y in range(58, 93):
                if (x in (66, 136) or y in (58, 92)) and not S[x, y, z]:
                    holes += 1
        perim_2f_holes[f'z{z}'] = holes

    # 6-連通外天洪泛測試
    # A) 一層頂部：暫封合法樓梯井開口 (114..135, 72..78 @ z=48)，檢查 z=44..80 外天是否能滲入一層頂部室內 x=57..147,y=54..96,z=44..47
    sky_1f = S[:, :, 44:81].copy()
    sky_1f[114:136, 72:79, 48 - 44] = True
    free_1f = ~sky_1f
    seed_1f = np.zeros_like(free_1f)
    seed_1f[:, :, -1] = free_1f[:, :, -1]
    seed_1f[0, :, :] |= free_1f[0, :, :]
    seed_1f[-1, :, :] |= free_1f[-1, :, :]
    seed_1f[:, 0, :] |= free_1f[:, 0, :]
    seed_1f[:, -1, :] |= free_1f[:, -1, :]
    reach_1f = ndimage.binary_propagation(seed_1f, mask=free_1f)
    leak_1f_top = reach_1f[57:148, 54:97, 0:4]   # world z 44..47

    # B) 二層屋頂：於門楣之上 (z=65..80) 檢查外天是否能穿過屋頂滲入二層天花室內 x=67..135,y=59..91,z=65..67（簷口 z=68 以下）
    sky_2f = S[:, :, 65:81]
    free_2f = ~sky_2f
    seed_2f = np.zeros_like(free_2f)
    seed_2f[:, :, -1] = free_2f[:, :, -1]
    seed_2f[0, :, :] |= free_2f[0, :, :]
    seed_2f[-1, :, :] |= free_2f[-1, :, :]
    seed_2f[:, 0, :] |= free_2f[:, 0, :]
    seed_2f[:, -1, :] |= free_2f[:, -1, :]
    reach_2f = ndimage.binary_propagation(seed_2f, mask=free_2f)
    leak_2f_top = reach_2f[67:136, 59:92, 0:3]   # world z 65..67

    aft_gaps = [p for p in ceil_1f_gaps if p[0] < 60]
    front_gaps = [p for p in ceil_1f_gaps if p[0] > 146]
    return {
        '1f_ceiling_gaps_total': len(ceil_1f_gaps),
        '1f_ceiling_gaps_aft': len(aft_gaps),
        '1f_ceiling_gaps_front': len(front_gaps),
        '1f_top_perimeter_holes': perim_1f_holes,
        '1f_top_sky_leak_cells': int(leak_1f_top.sum()),
        '2f_roof_gaps_total': int(roof_2f_gaps),
        '2f_top_perimeter_holes': perim_2f_holes,
        '2f_top_sky_leak_cells': int(leak_2f_top.sum()),
        'ok': (
            len(ceil_1f_gaps) == 0
            and sum(perim_1f_holes.values()) == 0
            and int(leak_1f_top.sum()) == 0
            and roof_2f_gaps == 0
            and sum(perim_2f_holes.values()) == 0
            and int(leak_2f_top.sum()) == 0
        ),
    }


def write_mask(G, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    xs, ys, zs = np.nonzero(G)
    lines = [f'# {os.path.basename(path)} (x,y,z,color_idx)']
    lines.extend(f'{int(x)},{int(y)},{int(z)},{int(G[x, y, z])}' for x, y, z in zip(xs, ys, zs))
    data = ('\n'.join(lines) + '\n').encode('utf-8')
    with open(path, 'wb') as f:
        f.write(data)
    return int(len(xs)), hashlib.sha256(data).hexdigest().upper()


def render_sheet(hull_occ, hold, main, upper, ladders, path):
    SX, SY, SZ = hull_occ.shape
    comb = np.zeros((SX, SY, SZ), np.uint8)
    comb[hull_occ] = pal('#6e5338')
    for arr in (hold, main, upper, ladders):
        m = arr > 0
        comb[m] = arr[m]
    sc = 4
    W = SX * sc + 40
    H = 60 + SZ * sc + 30 + SY * sc + 40
    im = Image.new('RGB', (W, H), (246, 240, 226))
    d = ImageDraw.Draw(im)
    f, fs = font(22), font(14)
    d.text((20, 10), '高松藩御座船 圖紙 02：三層甲板・二層御座屋形（入母屋頂）・雙梯道', fill=(40, 30, 20), font=f)
    # 中線縱剖面 y=75（看清 hold/main/upper 層高與兩座樓梯）
    oy = 50
    for x in range(SX):
        for z in range(SZ):
            c = int(comb[x, 75, z])
            if c:
                d.rectangle([20 + x * sc, oy + (SZ - 1 - z) * sc, 20 + x * sc + sc - 1, oy + (SZ - z) * sc - 1], fill=rgb(c))
    for zz, lbl in ((6, 'hold z=6'), (27, 'main z=27'), (49, 'upper z=49')):
        d.line([20, oy + (SZ - zz) * sc, 20 + SX * sc, oy + (SZ - zz) * sc], fill=(60, 110, 200), width=1)
        d.text((24, oy + (SZ - zz) * sc - 16), lbl, fill=(30, 70, 160), font=fs)
    # 俯視層次圖（main+upper）
    oy2 = oy + SZ * sc + 30
    for x in range(SX):
        for y in range(SY):
            nz = np.nonzero(comb[x, y, :])[0]
            if len(nz):
                d.rectangle([20 + x * sc, oy2 + y * sc, 20 + x * sc + sc - 1, oy2 + (y + 1) * sc - 1], fill=rgb(int(comb[x, y, nz[-1]])))
    im.save(path)


def main():
    plan = HL.load_plan()
    hull_occ, hold, main, upper, ladders = build(plan)
    names = ('hold', 'main', 'upper', 'ladders')
    arrays = (hold, main, upper, ladders)
    overlaps = {}
    for n1, a1 in zip(names, arrays):
        overlaps[f'{n1}_vs_hull'] = int(((a1 > 0) & hull_occ).sum())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            overlaps[f'{names[i]}_vs_{names[j]}'] = int(((arrays[i] > 0) & (arrays[j] > 0)).sum())

    comb = hull_occ | (hold > 0) | (main > 0) | (upper > 0) | (ladders > 0)
    la, na = ndimage.label(~comb)
    border = set(np.unique(np.r_[la[0].ravel(), la[-1].ravel(), la[:, 0].ravel(), la[:, -1].ravel(), la[:, :, 0].ravel(), la[:, :, -1].ravel()]))
    cavities = len([i for i in range(1, na + 1) if i not in border])

    walk_ok = check_walkback(hull_occ, hold, main, upper, ladders, drop_upper=False)
    _, _, _, _, lad_probe = build(plan, probe={'no_upper_ladder': 1})
    walk_neg = check_walkback(hull_occ, hold, main, upper, lad_probe, drop_upper=True)

    enclosure_ok = check_yakata_enclosure(hull_occ, hold, main, upper, ladders)
    _, _, main_old, upper_old, lad_old = build(plan, probe={'upper_shrink_test': 1})
    enclosure_neg = check_yakata_enclosure(hull_occ, hold, main_old, upper_old, lad_old)

    counts = {}
    for nm, arr in zip(names, arrays):
        cnt, sha = write_mask(arr, os.path.join(HERE, 'masks', 'decks', f'{nm}.vox.txt'))
        counts[nm] = {'cells': cnt, 'sha256': sha}

    render_sheet(hull_occ, hold, main, upper, ladders, os.path.join(HERE, 'sheet02_decks_v1.png'))
    out = {
        'counts': counts,
        'overlaps': overlaps,
        'combined_cavities': cavities,
        'walk_positive': walk_ok,
        'walk_negative_no_upper_ladder': walk_neg,
        'enclosure_positive': enclosure_ok,
        'enclosure_negative_old_x60_146': enclosure_neg,
    }
    with open(os.path.join(HERE, 'verify_decks.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
