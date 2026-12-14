# 海岸堡壘（TASK-1562；Tim 2026-12-14「先雕堡壘 然後可以找一些參考資料」「0.2 m 一格」）：產生程式。
#   照 build.py 的介面：一支函式回傳 { key, title, use, lot, M, style, mpv, layers, layer_meta, layer_anchors, layer_models, flags }。
# 座標（BUILDING_SPEC §1，0.2 m／格）：x ＝ 臨岸寬（從陸上面向堡壘看，左 → 右）、y ＝ 進深（y 0 ＝ 海的那一邊，往 +y 是陸）、z ＝ 往上（z 0 ＝ 地塊整平面）。
#   ⚠ 跟一般建築不同：y 0 不是臨路，是臨海（砲口朝 −y）；門在陸側（+y）。擺法交給 TASK-1563。
# 考據（references/README.md）：St Mawes 水邊的半圓 blockhouse（1540s）、Malta 的半圓砲台（Saint Mary's、Pinto）、Havana 的 Cojímar／Chorrera 塔（1640s：外掛石梯、門上銘文石板）。
#   尺寸與細節是「合成規格」（設計決定），不是復刻某一座。
# 決定論：⛔ random；雜色用 h01。
import math
from quay import *                                                     # noqa: F401,F403  Model、調色盤、h01 ＋ 港口套件的全部
from forts import gun_model                                            # noqa: E402
from public import flag_sail                                           # noqa: E402

# ── 調色盤（RGB332）：珊瑚灰岩（Havana、San Juan 一帶的砌石）＋修整石收邊 ──
LIME_A, LIME_B, LIME_C = 182, 218, 214      # 主牆三色雜點：淺灰米（主）、奶油、粉米（珊瑚灰岩）
DRESS = 218                                 # 修整石（米白）：線腳、砲眼頰、門框、胸牆壓頂
ROCK_A, ROCK_B = 73, 109                    # 岩盤（深灰兩色）
ALGAE = 72                                  # 水線藻帶
FLAG_A, FLAG_B = 177, 182                   # 平台的石板：灰縫（暖褐）、石板（淺灰米）
DOOR_W = 68                                 # 門（深色木）
DARK_IN = 36                                # 室內暗處（彈藥室裡面的內襯）
POLE = 104                                  # 旗杆（木）

GUN12 = 'summit-stormkaap-01m-gun-12l'      # 風暴角號 12 磅長砲（0.05 m；砲口朝 +y、框 19 × 62 × 21）⇒ 這件 0.2 m ⇒ 自動 scale 0.25
GUN12_PIVOT = [9.5, 31.0, 0]
POWDER = 'basecamp-frigate-constitution-01m-powder-barrel'   # 0.02 m ⇒ 這件 0.2 m ⇒ scale 0.1（forts.powder_keg 寫死 0.2 是給 0.1 m 的作品）


def lime(x, y, z, salt=0):
    """主牆的雜點：一塊石 ≈ 0.6 × 0.4 m（3 × 2 格），每皮錯開半塊。"""
    course = z // 2
    blk = (x + y + (course % 2) * 2) // 3
    h = h01('lime', blk, course, salt)
    return LIME_A if h < 0.8 else LIME_B                           # 兩色就好（粉米 LIME_C 在渲染裡太搶眼，只留給銘文石板的字）


def coastal_fort():
    """海岸堡壘（D 形砲塔＋短幕牆；約 1650 年代、加勒比海與南歐港口通用）。
    - 塔：前半圓（半徑 7 m）＋後直段 3 m、平的 gorge 牆朝陸；岩盤上 1 m 石砌基座；牆身 batter 1:6；平台 6 m 高、外緣一圈線腳（cordon）。
    - 平台：開放砲台、石板地；胸牆高 1.2 m、厚 1.8 m；五個外張砲眼（海側 180° 每 36°；裡 0.6 m 外 1.6 m、底比平台高 0.8 m）、五門 12 磅砲。
    - 塔裡：拱頂彈藥室（火藥桶 4），陸側正中一道拱門（1.4 × 2.4 m，門上銘文石板）、門前石階。
    - 上平台：陸側外掛石梯（同 Cojímar）從地面沿塔背升到平台。
    - 幕牆：塔右邊接出 11 m、厚 1.2 m、高 5 m；牆後步道（4 m 高）、牆頂胸牆開四個步槍孔；盡頭凸角一座圓柱崗亭（garita，穹頂）。
    - 旗杆：平台後角，高出胸牆約 6 m，布旗。"""
    X, Y, Z = 130, 75, 72
    M = Model((X, Y, Z))
    cx, cy, R = 40, 37, 35            # 塔心、平台高度的外半徑（格）
    BACK = 52                         # 塔背（gorge 牆外面）y
    ZB, ZP = 5, 30                    # 基座頂、平台地板上第一層空氣
    PAR_T, PAR_H = 9, 9               # 胸牆厚 1.8 m、高 1.8 m（Hutton 1795：砲眼底比平台高 2.5～3 呎；胸牆要遮得住砲手）
    SILL = 4                          # 砲眼底比平台高幾格
    PHI = (-72, -36, 0, 36, 72)       # 砲眼方向（度，從 −y 往 +x 量）

    def r_out(z):                     # 塔外緣半徑：平台以下照 1:6 往外斜（z ＝ 格的高度）
        return R + max(0.0, (ZP - z - 0.5) / 6.0)

    def in_tower(x, y, z, extra=0.0):  # (x, y) 在塔的平面裡？（前半圓＋後直段）
        px, py = x + 0.5, y + 0.5
        rr = r_out(z) + extra
        if py <= cy:
            return (px - cx) ** 2 + (py - cy) ** 2 <= rr * rr
        return abs(px - cx) <= rr and py <= BACK + extra

    # ── 岩盤與基座（z 0..ZB）：岩盤比塔寬一圈、不規則；基座外緣藻帶 ──
    for x in range(X):
        for y in range(Y):
            for z in range(0, ZB):
                px, py = x + 0.5, y + 0.5
                jag = 2.5 + 3.0 * h01('rock', x // 3, y // 3)
                if in_tower(x, y, z, extra=jag - (z * 0.5)):
                    sea_side = py < cy + 4
                    if z >= ZB - 2 and sea_side and not in_tower(x, y, z, extra=0.5):
                        c = ALGAE
                    else:
                        c = ROCK_A if h01('rk', x, y, z) < 0.6 else ROCK_B
                    M.put('body', x, y, z, c)
    # ── 塔身（z ZB..ZP−4）：實心砌石（砲擊是打實心牆；彈藥室另外挖）──
    for z in range(ZB, ZP - 4):
        for x in range(X):
            for y in range(Y):
                if in_tower(x, y, z):
                    M.put('body', x, y, z, lime(x, y, z))
    # ── 線腳（cordon）：平台底下兩格、往外凸一格，修整石 ──
    for z in range(ZP - 3, ZP - 1):
        for x in range(X):
            for y in range(Y):
                if in_tower(x, y, z, extra=1.0) and not (y + 0.5 > BACK - 0.01 and abs(x + 0.5 - cx) < R - 9):
                    M.put('body', x, y, z, DRESS)
    # ── 平台（z ZP−4..ZP，甲板 rampart）：石板地；最上面一層兩色方格 ──
    for z in range(ZP - 4, ZP):
        for x in range(X):
            for y in range(Y):
                if in_tower(x, y, z):
                    top = z == ZP - 1
                    c = (FLAG_A if (x % 4 == 0 or y % 4 == 0) else FLAG_B) if top else lime(x, y, z, 1)   # 石板：同色、四格一道灰縫
                    M.put('rampart', x, y, z, c, force=True)
    # ── 胸牆（z ZP..ZP+PAR_H）：前半圓與兩側直段；壓頂往外斜一格 ──
    for z in range(ZP, ZP + PAR_H):
        for x in range(X):
            for y in range(Y):
                px, py = x + 0.5, y + 0.5
                if py <= cy:
                    d = math.hypot(px - cx, py - cy)
                    inside = R - PAR_T <= d <= R
                    edge = R - d
                else:
                    if py > BACK:
                        continue
                    d = abs(px - cx)
                    inside = R - PAR_T <= d <= R and py <= BACK - 6   # 兩側直段到塔背前 1.2 m 收（後面留給石梯上來的開口）
                    edge = R - d
                if not inside:
                    continue
                top = z == ZP + PAR_H - 1
                if top and edge < 3:                                   # 壓頂往外斜：最外三格少一層
                    continue
                M.put('rampart', x, y, z, DRESS if top or z == ZP + PAR_H - 2 and edge < 3 else lime(x, y, z, 2), force=True)
    # 塔背（gorge）的矮牆：1 m 高、0.6 m 厚，右後角留石梯的開口
    for z in range(ZP, ZP + 5):
        for x in range(cx - R, cx + R):
            for y in range(BACK - 3, BACK):
                if x >= cx + R - 10:
                    continue                                           # 石梯上來的開口（右後角 2 m）
                M.put('rampart', x, y, z, DRESS if z == ZP + 4 else lime(x, y, z, 3), force=True)
    # ── 砲眼：沿砲口方向挖，裡窄外寬；底在 ZP+SILL ──
    for ph in PHI:
        a = math.radians(ph)
        dx, dy = math.sin(a), -math.cos(a)                             # 往外（海）
        for z in range(ZP + SILL, ZP + PAR_H):
            for x in range(X):
                for y in range(Y):
                    k = (x, y, z)
                    if k not in M.cells:
                        continue
                    px, py = x + 0.5 - cx, y + 0.5 - cy
                    along = px * dx + py * dy                          # 離塔心多遠（沿砲口方向）
                    perp = abs(-px * dy + py * dx)
                    if along < R - PAR_T - 0.5:
                        continue
                    t = min(1.0, max(0.0, (along - (R - PAR_T)) / PAR_T))
                    half = 1.5 + t * 3.5                               # 裡 0.6 m、外 2.0 m（Hutton：內口 2～3 呎、外口 6～9 呎）
                    if perp < half:
                        del M.cells[k]
        # 砲眼頰與底：修整石（挖完之後，緊貼開口的那一圈換色）
    for k, (ly, c) in list(M.cells.items()):
        if ly != 'rampart' or k[2] < ZP or k[2] >= ZP + PAR_H - 1:
            continue
        x, y, z = k
        if any((x + ex, y + ey, z) not in M.cells and in_tower(x + ex, y + ey, ZP) and math.hypot(x + ex + 0.5 - cx, y + ey + 0.5 - cy) > R - PAR_T - 0.5 and (y + ey + 0.5) <= cy + 1
               for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            M.cells[k] = (ly, DRESS)
    # ── 砲：五門 12 磅長砲，砲架後端離胸牆裡面約 1.6 m ──
    guns_m = []
    for i, ph in enumerate(PHI):
        a = math.radians(ph)
        dx, dy = math.sin(a), -math.cos(a)
        rr = R - PAR_T - 5
        gx, gy = cx + dx * rr, cy + dy * rr
        guns_m.append(gun_model('砲%d' % (i + 1), round(gx, 1), round(gy, 1), ZP, dx, dy, '12l', src=GUN12, pivot=GUN12_PIVOT))
    # ── 彈藥室（塔背裡，拱頂）＋ 陸側拱門 ──
    mx0, mx1, my0, my1 = 22, 58, 38, BACK - 6                          # 室內 7.2 × 1.6 m（牆 1.2 m 厚、門在正中）
    vz0, vz1 = ZB, ZB + 12                                             # 地板 z 5、拱頂最高 2.4 m
    for x in range(mx0 - 1, mx1 + 1):
        for y in range(my0 - 1, my1 + 1):
            for z in range(vz0 - 1, vz1 + 2):
                if not (mx0 <= x < mx1 and my0 <= y < my1 and vz0 <= z):
                    continue
                yc = (my0 + my1) / 2.0
                arch = vz1 - 3 + math.sqrt(max(0.0, 9.0 - ((y + 0.5 - yc) * 3.0 / ((my1 - my0) / 2.0)) ** 2))   # 半圓拱：牆腳 vz1−3、頂 vz1
                if z + 0.5 < arch:
                    M.cells.pop((x, y, z), None)
    # 內襯（magazine 那一層）：室內四壁、地板、拱頂的第一層
    room = set()
    for x in range(mx0, mx1):
        for y in range(my0, my1):
            for z in range(vz0, vz1 + 1):
                if (x, y, z) not in M.cells:
                    room.add((x, y, z))
    for (x, y, z) in room:
        for ex, ey, ez in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            k = (x + ex, y + ey, z + ez)
            if k in M.cells and k not in room:
                M.cells[k] = ('magazine', FLAG_A if ez == -1 else DARK_IN)
    # 拱門：gorge 牆正中，1.4 × 2.4 m；門框修整石、雙扇木門（關著，退進牆裡 2 格）
    gx0, gx1 = cx - 4, cx + 4                                          # 8 格（1.6 m）
    for y in range(my1, BACK + 1):
        for x in range(gx0, gx1):
            for z in range(ZB, ZB + 14):
                arch = ZB + 10 + math.sqrt(max(0.0, 16.0 - (x + 0.5 - cx) ** 2))
                if z + 0.5 < arch:
                    M.cells.pop((x, y, z), None)
    for x in range(gx0 - 1, gx1 + 1):                                  # 門框
        for z in range(ZB, ZB + 15):
            k = (x, BACK - 1, z)
            if k in M.cells:
                M.cells[k] = ('body', DRESS)
    for x in range(gx0, gx1):                                          # 門（退進牆裡）
        for z in range(ZB, ZB + 14):
            arch = ZB + 10 + math.sqrt(max(0.0, 16.0 - (x + 0.5 - cx) ** 2))
            if z + 0.5 < arch:
                M.put('body', x, BACK - 3, z, DOOR_W if (x - gx0) != 4 else DARK_IN, force=True)
    M.box('body', cx - 6, BACK - 1, ZB + 16, cx + 6, BACK, ZB + 21, DRESS, force=True)   # 門上的銘文石板（2.4 × 1.0 m；Chorrera）
    for x in range(cx - 5, cx + 5):
        if x % 2 == 0:
            M.put('body', x, BACK - 1, ZB + 18, LIME_C, force=True)
    # 門前：石砌平台（1 m 高）＋ 往陸側下的台階
    M.box('body', gx0 - 3, BACK, 0, gx1 + 3, BACK + 4, ZB, LIME_B)
    for i in range(ZB):
        M.box('body', gx0 - 3, BACK + 4 + i * 2, 0, gx1 + 3, BACK + 6 + i * 2, ZB - 1 - i, LIME_B)
    # ── 外掛石梯：塔背右後角上平台（從地面沿 +x 那邊往 −x 升；一階 0.2 m 高、0.33 m 深 ⇒ 3 格 5 階）──
    sy0, sy1 = BACK, BACK + 6                                          # 梯寬 1.2 m
    top_x = cx + R - 10                                                # 上到平台的開口（gorge 矮牆的缺口）
    rise = ZP                                                          # 從 z 0 升到 ZP
    run = rise * 5 // 3                                                # 50 格
    for i in range(rise):
        x0 = top_x + (rise - 1 - i) * 5 // 3
        x1 = top_x + (rise - i) * 5 // 3 if i else top_x + run
        x1 = max(x1, x0 + 1)
        M.box('body', x0, sy0, 0, min(x1 + 1, X), sy1, i + 1, LIME_A)
    M.box('body', top_x - 1, sy0, 0, top_x + 10, BACK, ZP - 4, LIME_A)   # 梯頂接塔背的那一段（實心）
    for x in range(top_x, top_x + run + 1):                            # 外側扶牆（矮）
        zt = min(ZP, max(1, rise - (x - top_x) * 3 // 5))
        M.box('body', x, sy1 - 1, zt, min(x + 1, X), sy1, zt + 3, DRESS)
    # ── 幕牆：塔右邊（海側切線附近）接出，到框的右邊 ──
    wx0, wx1 = cx + R - 4, X                                           # 從塔裡 0.8 m 接出（接縫藏在塔身裡）
    wy0, wy1 = cy - 7, cy - 1                                          # 牆厚 1.2 m（海側面在 y 30）
    WZ, WALK = 25, 20                                                  # 牆頂、步道上第一層空氣
    for x in range(wx0, wx1):
        for y in range(wy0, wy1):
            for z in range(0, WZ):
                if in_tower(x, y, z):
                    continue
                c = (ROCK_A if h01('wr', x, y) < 0.6 else ROCK_B) if z < 2 else (DRESS if z == WZ - 1 else lime(x, y, z, 4))
                M.put('curtain' if z >= WALK else 'body', x, y, z, c)
        for y in range(wy1, wy1 + 5):                                  # 牆後步道（土石墊高，頂面石板）
            for z in range(0, WALK):
                if in_tower(x, y, z):
                    continue
                M.put('curtain' if z == WALK - 1 else 'body', x, y, z, (FLAG_A if x % 4 == 0 else FLAG_B) if z == WALK - 1 else lime(x, y, z, 5))
    for lx in (88, 100, 112):                                          # 步槍孔：0.2 m 寬、0.6 m 高
        for z in range(WALK + 2, WALK + 5):
            for y in range(wy0, wy1):
                M.cells.pop((lx, y, z), None)
    # 步道從地面上去：右端一段台階（沿 +y 往陸側下）
    for i in range(WALK):
        y0s = wy1 + 5 + i
        if y0s >= sy0 - 1:
            break
        M.box('body', X - 7, y0s, 0, X - 1, y0s + 1, WALK - 1 - i, LIME_B)
    # ── 崗亭（garita）：幕牆右端海側凸角，圓柱＋穹頂＋頂飾；下面一圈托石 ──
    gcx, gcy, gr = X - 6, wy0 + 1, 4.8                                 # 外徑約 2 m（HABS 的 garita 照片估）
    for z in range(WZ - 5, WZ + 17):
        for x in range(X - 10, X):
            for y in range(wy0 - 5, wy1):
                d = math.hypot(x + 0.5 - gcx, y + 0.5 - gcy)
                if z < WZ:                                             # 托石：往下收
                    if d <= gr - (WZ - z) * 0.8 and (x, y, z) not in M.cells:
                        M.put('body', x, y, z, DRESS if z in (WZ - 1, WZ - 3) else lime(x, y, z, 8))
                    continue
                if z < WZ + 11:                                       # 身：2.2 m、中空、壁厚 1 格
                    if gr - 1.2 < d <= gr:
                        M.put('curtain', x, y, z, lime(x, y, z, 6))
                    elif d <= gr - 1.2:
                        M.cells.pop((x, y, z), None)
                    continue
                dome = gr * math.sqrt(max(0.0, 1 - ((z - (WZ + 11) + 0.5) / 5.0) ** 2))
                if d <= dome:
                    M.put('curtain', x, y, z, DRESS if z == WZ + 11 else lime(x, y, z, 7))
    M.box('curtain', gcx - 1, gcy - 1, WZ + 16, gcx + 1, gcy + 1, WZ + 18, DRESS)   # 頂飾（球）
    for z in range(WZ, WZ + 9):                                        # 崗亭的門（朝步道）與兩個瞭望縫（朝海、朝港）
        for y in range(gcy + 1, gcy + 5):
            for x in (gcx - 1, gcx):
                if z < WZ + 9:
                    M.cells.pop((x, y, z), None)
    for z in range(WZ + 5, WZ + 8):                                    # 瞭望縫 0.2 × 0.6 m（朝海、朝港、朝外）
        M.cells.pop((gcx, gcy - 5, z), None)
        M.cells.pop((gcx - 5, gcy, z), None)
        M.cells.pop((gcx + 4, gcy, z), None)
    # ── 旗杆：平台左後角，木、0.2 m 粗、高出平台 6.4 m ──
    fx, fy = cx - R + 12, BACK - 6
    M.box('body', fx - 1, fy - 1, ZP, fx + 2, fy + 2, ZP + 2, DRESS, force=True)   # 杆座
    for z in range(ZP, ZP + 32):
        M.put('body', fx, fy, z, POLE, force=True)
    M.put('body', fx, fy, ZP + 32, DRESS, force=True)
    ft, fb = (fx + 1, fy, ZP + 31), (fx + 1, fy, ZP + 24)
    M.anchor('flag', fx, fy, ZP + 32)
    M.anchor('flag-top', *ft)
    M.anchor('flag-bottom', *fb)
    flags = [flag_sail('flag', ft, fb, 16, toward=1)]
    # ── 火藥桶：彈藥室裡四桶 ──
    kegs = [{'name': '火藥桶-%d' % (i + 1), 'source': POWDER, 'at': [x, my0 + 2, vz0], 'pivot': [11, 11, 0], 'scale': [0.1, 0.1, 0.1],
             'meta': {'kind': 'powder', 'powder_lb': 100}} for i, x in enumerate((25, 29, 51, 55))]
    M.anchor('door', cx, BACK + 1, ZB)
    M.anchor('lot-0', 0, 0, 0)
    return {'key': 'fort', 'mpv': 0.2,
            'title': '海岸堡壘（D 形砲塔：五個砲眼與五門 12 磅砲、拱頂彈藥室、外掛石梯；短幕牆、崗亭、旗杆；0.2 m／格）',
            'use': 'coastal-fort', 'lot': (26, 15), 'M': M, 'style': 'common', 'flags': flags,
            # 水上擺法（TASK-1563；Tim 2026-12-14「樓梯應該對著海堤(連接上)」）：堡壘站在海堤外的水裡、城門與石梯那一面（+y）朝堤；
            #   wall back ＝ 接堤的是模型 +y 那一面（遊戲轉 180°）、wallin ＝ +y 那一頭有幾公尺落在堤面上（gorge 牆以外的門前平台、石階、石梯腳：Y − BACK 格）、deckz 0 ＝ 模型 z 0 對齊堤面
            'meta': {'deckz': 0, 'wall': 'back', 'wallin': round((Y - BACK) * 0.2, 1)},
            'layers': {'body': '塔身、基座、幕牆、石梯、旗杆', 'rampart': '砲台平台與胸牆（甲板）', 'curtain': '幕牆步道與崗亭（甲板）', 'magazine': '彈藥室'},
            'layer_meta': {'rampart': {'kind': 'deck', 'deck': 'battery', 'level': 1, 'name': '砲台', 'floor': '%d:%d,%d:%d' % (cx - R, ZP, cx + R, ZP), 'thick': 4, 'material': 'stone'},
                           'curtain': {'kind': 'deck', 'deck': 'wall', 'level': 1, 'name': '幕牆步道', 'floor': '%d:%d,%d:%d' % (wx0, WALK, X - 1, WALK), 'thick': 1, 'material': 'stone'},
                           'magazine': {'kind': 'magazine', 'pos': 'mid', 'powder_lb': 100 * len(kegs), 'material': 'stone'}},
            'layer_anchors': {'magazine': {'blast': ((mx0 + mx1) // 2, (my0 + my1) // 2, vz0 + 5), 'door': (cx, BACK, ZB)}},
            'layer_models': {'rampart': guns_m, 'magazine': kegs}}


ALL = [coastal_fort]
