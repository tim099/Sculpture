# 高松藩御座船（kiara-gozabune-01m）線形幾何：plan.json => 半寬 hb(x, z) 與實心船殼
#   出處：kiara-tunis-sandal-01m/design/lines.py（改寫為 500 石級關船系平底海御座船線形）
#   座標：X 船長（船頭 +X）、Y 船寬（中線 YC=75，鏡像 y <-> 150 - y）、Z 高度（z=0 ＝ 平底瓦板底面）。
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load_plan(design=HERE):
    with open(os.path.join(design, 'plan.json'), encoding='utf-8') as f:
        return json.load(f)


def V(d):
    return d['v'] if isinstance(d, dict) and 'v' in d else d


class Lines:
    """將 plan['lines'] 參數轉為連續半寬 hb(x, z) 與實心船型體積 solid()。"""

    def __init__(self, plan, probe=None):
        L = {k: V(v) for k, v in plan['lines'].items()}
        if probe:
            for k, d in probe.items():
                L[k] = L[k] + d
        self.P = L
        self.YC = plan['space']['yc']
        g = lambda k: float(L[k])
        self.xa, self.xf = g('x_aft'), g('x_fwd')
        self.xm = g('x_mid')
        self.B = g('half_beam')
        self.b0 = g('bottom_half')
        self.p = g('section_pow')
        self.D = g('depth_mid')
        self.flat_aft, self.flat_fwd = g('flat_aft'), g('flat_fwd')
        self.rock_aft, self.rock_fwd = g('rocker_pow_aft'), g('rocker_pow_fwd')
        self.zt_aft, self.zt_fwd = g('end_z_aft'), g('end_z_fwd')
        self.sh_aft, self.sh_fwd = g('sheer_z_aft'), g('sheer_z_fwd')
        self.sh_pow_aft, self.sh_pow_fwd = g('sheer_pow_aft'), g('sheer_pow_fwd')
        self.plan_pow_aft, self.plan_pow_fwd = g('plan_pow_aft'), g('plan_pow_fwd')
        self.eh_aft, self.eh_fwd = g('end_half_aft'), g('end_half_fwd')

    def u(self, x):
        x = np.asarray(x, float)
        return np.where(x < self.xm, -(self.xm - x) / (self.xm - self.xa), (x - self.xm) / (self.xf - self.xm))

    def zb(self, x):
        x = np.asarray(x, float)
        ta = np.clip((self.flat_aft - x) / max(self.flat_aft - self.xa, 1e-6), 0, 1)
        tf = np.clip((x - self.flat_fwd) / max(self.xf - self.flat_fwd, 1e-6), 0, 1)
        return self.zt_aft * (ta ** self.rock_aft) + self.zt_fwd * (tf ** self.rock_fwd)

    def zs(self, x):
        u = self.u(x)
        ua, uf = np.clip(-u, 0, 1), np.clip(u, 0, 1)
        return self.D + (self.sh_aft - self.D) * (ua ** self.sh_pow_aft) + (self.sh_fwd - self.D) * (uf ** self.sh_pow_fwd)

    def Bs(self, x):
        u = self.u(x)
        ua, uf = np.clip(-u, 0, 1), np.clip(u, 0, 1)
        fa = self.eh_aft + (self.B - self.eh_aft) * (1 - ua ** self.plan_pow_aft)
        ff = self.eh_fwd + (self.B - self.eh_fwd) * (1 - uf ** self.plan_pow_fwd)
        return np.where(np.asarray(u) < 0, fa, ff)

    def b0x(self, x):
        return np.minimum(self.Bs(x), self.b0 * self.Bs(x) / self.B)

    def xa_at(self, z):
        t = np.clip((z - self.zt_aft) / max(self.sh_aft - self.zt_aft, 1e-6), 0, 1)
        return self.xa + 2.0 * (1.0 - t)

    def xf_at(self, z):
        t = np.clip((z - self.zt_fwd) / max(self.sh_fwd - self.zt_fwd, 1e-6), 0, 1)
        return self.xf - 8.0 * ((1.0 - t) ** 1.25)

    def hb(self, x, z):
        x = np.asarray(x, float)
        z = np.asarray(z, float)
        zb, zs = self.zb(x), self.zs(x)
        t = (z - zb) / np.maximum(zs - zb, 1e-6)
        h = self.b0x(x) + (self.Bs(x) - self.b0x(x)) * (np.clip(t, 0, 1) ** self.p)
        xa_z, xf_z = self.xa_at(z), self.xf_at(z)
        ok = (t >= 0) & (t <= 1) & (x >= xa_z) & (x <= xf_z)
        return np.where(ok, h, -1.0)

    def solid(self, X0, X1, ZMAX, extra=0):
        W = 2 * self.YC + 1
        xs = np.arange(X0, X1 + 1) + 0.5
        zs = np.arange(0, ZMAX + 1) + 0.5
        X, Z = np.meshgrid(xs, zs, indexing='ij')
        if extra:
            Z2 = np.minimum(Z, self.zs(X) - 0.01)
            H = np.where(Z <= self.zs(X) + extra, self.hb(X, np.maximum(Z2, self.zb(X))), -1.0)
            H = np.where(Z < self.zb(X), -1.0, H)
        else:
            H = self.hb(X, Z)
        dy = np.abs(np.arange(W) - self.YC)
        return dy[None, :, None] <= H[:, None, :]
