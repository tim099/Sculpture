# 高松藩御座船 新圖紙 01（TASK-1414 步驟 3）：關船系平底海御座船殼＋水押＋外伸櫓床垣立
#   出處：kiara-tunis-sandal-01m/design/draft_lines.py（改寫為 25 m 海御座船）
#   用法：python -I -X utf8 draft_lines.py [--probe=half_beam=+3]
import sys, os, json, hashlib
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lines as HL

sys.stdout.reconfigure(encoding='utf-8')
EXTRA = 25
WOOD_T_PER_M3 = 0.58  # 檜木/杉木複合和船殼估計密度 0.58 t/m^3 [設計估]


def V(d):
    return d['v'] if isinstance(d, dict) and 'v' in d else d


def font(sz):
    for f in ('C:/Windows/Fonts/msjh.ttc', 'C:/Windows/Fonts/msyh.ttc', 'C:/Windows/Fonts/arial.ttf'):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def rgb(i):
    return ((i >> 5 & 7) * 255 // 7, (i >> 2 & 7) * 255 // 7, (i & 3) * 255 // 3)


def build(plan, probe=None):
    SX, SY, SZ = plan['space']['hull']
    X0, X1, ZMAX = 0, SX - 1, SZ - 1
    L = HL.Lines(plan, probe)
    hb = plan['hull_build']
    C = {k: V(v) for k, v in hb['colors'].items()}
    wall = V(hb['wall'])
    wl = plan['waterline']['z']
    yc = L.YC

    S = L.solid(X0, X1, ZMAX, 0)
    Sx = np.pad(L.solid(X0, X1, ZMAX, EXTRA), 1)
    core = Sx
    for _ in range(wall):
        core = ndimage.binary_erosion(core, structure=np.ones((3, 3, 3), bool))
    shell = S & ~core[1:-1, 1:-1, 1:-1]

    G = np.zeros((SX, SY, SZ), np.uint8)
    G[shell] = C['hull']

    touch_out = ndimage.binary_dilation(~Sx, structure=ndimage.generate_binary_structure(3, 1))[1:-1, 1:-1, 1:-1]
    zz = np.arange(SZ)[None, None, :]
    G[shell & ~touch_out] = C['inner']
    G[shell & touch_out & (zz < wl)] = C['below']

    up_hollow = np.zeros_like(shell)
    up_hollow[:, :, :-1] = (S & ~shell)[:, :, 1:]
    G[shell & up_hollow] = C['inner']

    xs = np.arange(X0, X1 + 1) + 0.5
    ztop = np.floor(L.zs(xs) - 0.5).astype(int)
    for x in range(X0, X1 + 1):
        if L.xa <= x + 0.5 <= L.xf and 0 <= ztop[x] <= ZMAX:
            zt = int(ztop[x])
            # 水線上三格與舷緣飾帶（朱漆與黑漆壓條）
            if zt - 2 >= wl:
                sub = G[x, :, zt - 2]
                mask_ext = (sub > 0) & touch_out[x, :, zt - 2]
                sub[mask_ext] = C['vermilion']
            if zt - 1 >= wl:
                sub = G[x, :, zt - 1]
                mask_ext = (sub > 0) & touch_out[x, :, zt - 1]
                sub[mask_ext] = C['gold']
            col = G[x, :, zt]
            col[col > 0] = C['lacquer']

    if probe is None:
        # 1) 艫部敞口（tomo 舵棒通道）：x=28..35, y=73..77, z=31..SZ 開口容舵棒轉動，z≤30 與艫舷同高保持水密
        for x in range(int(L.xa), int(L.xa) + 7):
            for y in range(yc - 2, yc + 3):
                for z in range(31, SZ):
                    G[x, y, z] = 0

        # 2) 外伸櫓床托樑基座與垣立（kakitatsu）護板（x=56..150 與前緣至 x=186 欄杆）
        rd = V(hb['rodoko'])
        x0_r, x1_r = rd['x0'], rd['x1']
        z_fl = rd['z_floor']
        z_top_k = rd['kakitatsu_top']
        oar_xs = set(rd['oar_xs'])
        for x in range(x0_r, x1_r + 1):
            hb_top = int(round(float(L.Bs(x + 0.5))))
            y_out = hb_top + rd['overhang']
            # 橫向櫓床托樑（每 4 格一根從船殼外殼延伸到 y_out，支撐外伸櫓床）
            if x % 4 == 0:
                for sgn in (-1, 1):
                    for d in range(hb_top - 1, y_out + 1):
                        yy = yc + sgn * d
                        if 0 <= yy < SY:
                            G[x, yy, z_fl - 1] = C['lacquer']
                            G[x, yy, z_fl] = C['hull']
            # 縱向櫓床邊緣縱樑與垣立護板（z=26..35；在 oar_xs ±1 開櫓缺口 z=31..35）
            is_oar_port = any(abs(x - ox) <= 1 for ox in oar_xs)
            for sgn in (-1, 1):
                yy = yc + sgn * y_out
                if 0 <= yy < SY:
                    G[x, yy, z_fl] = C['lacquer']
                    for z in range(z_fl + 1, z_top_k + 1):
                        if is_oar_port and z >= z_fl + 5:
                            continue
                        if z == z_top_k:
                            G[x, yy, z] = C['lacquer']
                        elif z == z_fl + 2:
                            G[x, yy, z] = C['gold']
                        elif z >= z_fl + 3:
                            G[x, yy, z] = C['vermilion']
                        else:
                            G[x, yy, z] = C['lacquer']

        # 3) 前段低矮舷牆與登船口（x=151..163 保持敞口低緣僅至船殼頂，x=164..236 加兩格低欄）
        for x in range(164, 237):
            zt = int(ztop[x])
            hb_top = int(round(float(L.Bs(x + 0.5))))
            for sgn in (-1, 1):
                for dy_off in (0, -1):
                    yy = yc + sgn * (hb_top + dy_off)
                    if 0 <= yy < SY and G[x, yy, zt] > 0:
                        G[x, yy, zt + 1] = C['vermilion']
                        G[x, yy, zt + 2] = C['lacquer']
                        break

        # 4) 艫側尾翼飾欄（x=36..55 兩側低欄接垣立）
        for x in range(36, 56):
            zt = int(ztop[x])
            hb_top = int(round(float(L.Bs(x + 0.5))))
            for sgn in (-1, 1):
                for d in range(hb_top - 2, hb_top + 1):
                    yy = yc + sgn * d
                    if 0 <= yy < SY and G[x, yy, zt] > 0:
                        for z in range(zt + 1, zt + 5):
                            G[x, yy, z] = C['lacquer'] if z in (zt + 1, zt + 4) else C['vermilion']
                        break

        # 5) 標誌性高翹水押（miyoshi：從 x=258 船首龍骨端起斜向上前伸至 x=277, z=49）
        my = V(hb['miyoshi'])
        for z in range(16, my['z_top'] + 1):
            t = (z - 16) / float(my['z_top'] - 16)
            x_front = int(round(264 + (my['x_tip'] - 264) * (t ** 0.85)))
            thick = 4 if z < 34 else 3
            for x in range(max(0, x_front - thick + 1), min(SX, x_front + 1)):
                for yy in (yc - 1, yc, yc + 1):
                    if abs(yy - yc) == 1 and z > 42:
                        continue
                    if x == x_front and z >= 28:
                        G[x, yy, z] = C['gold'] if (z >= 45 or z in (33, 39)) else C['lacquer']
                    elif abs(yy - yc) == 1:
                        G[x, yy, z] = C['vermilion'] if 33 <= z <= 42 else C['lacquer']
                    else:
                        G[x, yy, z] = C['hull'] if z < 28 else C['lacquer']
        # 確保水押基座與船殼前段實心相連（1 元件）
        for z in range(16, 33):
            xf_z = int(round(float(L.xf_at(z + 0.5))))
            for x in range(max(254, xf_z - 2), 266):
                G[x, yc, z] = C['lacquer'] if z >= 28 else C['hull']

    return L, G, S


def readings(L, G, S, plan):
    wl = plan['waterline']['z']
    occ = G > 0
    R = {}
    lay = S[:, :, wl - 1]
    xs = np.where(lay.any(axis=1))[0]
    R['lwl_cells'] = int(xs.max() - xs.min() + 1) if len(xs) else 0
    R['bwl_cells'] = int(lay.any(axis=0).sum())
    R['beam_cells'] = int(occ.any(axis=(0, 2)).sum())
    R['hull_beam_cells'] = int(S.any(axis=(0, 2)).sum())
    xo = np.where(occ.any(axis=(1, 2)))[0]
    R['loa_cells'] = int(xo.max() - xo.min() + 1)
    R['loa_x'] = [int(xo.min()), int(xo.max())]
    R['z_max'] = int(np.where(occ.any(axis=(0, 1)))[0].max())
    R['bow_tip_x'] = int(xo.max())
    R['cells'] = int(occ.sum())
    R['color_counts'] = {str(int(c)): int((G == c).sum()) for c in np.unique(G[occ])}
    lab, n = ndimage.label(occ)
    R['components'] = int(n)
    la, na = ndimage.label(~occ)
    border = set(np.unique(np.r_[la[0].ravel(), la[-1].ravel(), la[:, 0].ravel(), la[:, -1].ravel(), la[:, :, 0].ravel(), la[:, :, -1].ravel()]))
    R['cavities'] = len([i for i in range(1, na + 1) if i not in border])
    R['mirror_diff'] = int((occ != occ[:, ::-1, :]).sum())
    R['hull_mass_t'] = round(R['cells'] * 0.001 * WOOD_T_PER_M3, 2)
    R['displacement_t'] = round(float(S[:, :, :wl].sum()) * 0.001 * 1.025, 2)
    R['free_payload_t'] = round(R['displacement_t'] - R['hull_mass_t'], 2)
    R['midship'] = {'x': int(L.xm), 'sheer_z': round(float(L.zs(L.xm)), 2), 'half_beam_at_sheer': round(float(L.Bs(L.xm)), 2)}
    return R


def sheet(L, G, plan, R, path):
    SX, SY, SZ = plan['space']['hull']
    sc = 4
    W = SX * sc + 40
    H = 60 + SZ * sc + 30 + SY * sc + 40 + 60 * sc + 80
    im = Image.new('RGB', (W, H), (246, 240, 226))
    d = ImageDraw.Draw(im)
    f, fs = font(22), font(14)
    d.text((20, 10), '高松藩御座船（飛龍丸原型）新圖紙 01：關船系平底船殼・水押・櫓床垣立（0.1 m/格）', fill=(40, 30, 20), font=f)

    # 側面圖
    oy = 50
    for x in range(SX):
        for z in range(SZ):
            nz = np.nonzero(G[x, :, z])[0]
            if len(nz):
                d.rectangle([20 + x * sc, oy + (SZ - 1 - z) * sc, 20 + x * sc + sc - 1, oy + (SZ - z) * sc - 1], fill=rgb(int(G[x, nz[0], z])))
    wl = plan['waterline']['z']
    d.line([20, oy + (SZ - wl) * sc, 20 + SX * sc, oy + (SZ - wl) * sc], fill=(30, 90, 200), width=2)
    d.text((24, oy + (SZ - wl) * sc + 4), f'DWL z={wl} (1.30 m)', fill=(30, 90, 200), font=fs)
    for x in range(0, SX, 20):
        d.text((20 + x * sc, oy + SZ * sc + 2), str(x), fill=(90, 80, 70), font=fs)

    # 俯視圖
    oy2 = oy + SZ * sc + 30
    for x in range(SX):
        for y in range(SY):
            nz = np.nonzero(G[x, y, :])[0]
            if len(nz):
                d.rectangle([20 + x * sc, oy2 + y * sc, 20 + x * sc + sc - 1, oy2 + (y + 1) * sc - 1], fill=rgb(int(G[x, y, nz[-1]])))
    d.text((24, oy2 + SY * sc + 2), f'LOA={R["loa_cells"]/10:.1f}m, Beam={R["beam_cells"]/10:.1f}m (hull {R["hull_beam_cells"]/10:.1f}m), Disp={R["displacement_t"]}t', fill=(50, 40, 30), font=fs)

    # 三站剖面
    oy3 = oy2 + SY * sc + 40 + 55 * sc
    s2 = sc
    stations = ((40, '艫段 x=40'), (int(L.xm), f'舯櫓床 x={int(L.xm)}'), (216, '前段 x=216'))
    for k, (x, lab) in enumerate(stations):
        ox = 20 + k * 90 * s2
        for y in range(SY):
            for z in range(min(SZ, 55)):
                c = int(G[x, y, z])
                if c:
                    d.rectangle([ox + (y - 30) * s2, oy3 - (z + 1) * s2, ox + (y - 30 + 1) * s2 - 1, oy3 - z * s2 - 1], fill=rgb(c))
        d.text((ox + 20 * s2, oy3 + 6), lab, fill=(40, 30, 20), font=fs)

    im.save(path)


def write_mask(G, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    xs, ys, zs = np.nonzero(G)
    lines = ['# kiara-gozabune-01m hull (x,y,z,color_idx)']
    lines.extend(f'{int(x)},{int(y)},{int(z)},{int(G[x, y, z])}' for x, y, z in zip(xs, ys, zs))
    data = ('\n'.join(lines) + '\n').encode('utf-8')
    with open(path, 'wb') as f:
        f.write(data)
    return hashlib.sha256(data).hexdigest().upper()


def main():
    probe = {}
    for a in sys.argv[1:]:
        if a.startswith('--probe='):
            for kv in a.split('=', 1)[1].split(','):
                k, v = kv.split('=')
                probe[k] = float(v)
    plan = HL.load_plan()
    L, G, S = build(plan, probe or None)
    R = readings(L, G, S, plan)
    if probe:
        print('PROBE', probe, json.dumps(R, ensure_ascii=False))
        return
    mask_path = os.path.join(HERE, 'masks', 'hull', 'hull.vox.txt')
    sha = write_mask(G, mask_path)
    R['hull_sha256'] = sha
    sheet(L, G, plan, R, os.path.join(HERE, 'sheet01_lines_v1.png'))
    with open(os.path.join(HERE, 'verify_lines.json'), 'w', encoding='utf-8') as f:
        json.dump(R, f, ensure_ascii=False, indent=2)
    print(json.dumps(R, ensure_ascii=False))


if __name__ == '__main__':
    main()
