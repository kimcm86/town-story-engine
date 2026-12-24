"""Fast colour look at a kids3d design without Blender (numpy, about 15 s a friend): the builder's own shapes on a
coarse grid, real colours, paints, jumper, eyes, mouth line, flower. For throwing ideas away, not for judging finish.

    KIDS3D_EXTRA=kids_3d_mellow_cute python3 tools/mellow_prev.py <out.png> name[,name...] [--vox 0.035] [--ppu 70]
        [--views front,tq,side] [--face]     (--face: the head only, twice as large)

Rows = views, columns = friends, same scale, feet on one line. Not here: lids' real shape, fur shading, weights.
"""
import math
import os
import sys

import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("KIDS3D_EXTRA", "kids_3d_toon,kids_3d_mellow_cute")
import body_field as bf  # noqa: E402

k = bf.K()
ss = k.smoothstep


def eye_rgb(u, v, iris, RI):
    c = k.lin(iris)
    rho = np.hypot(u, v)
    k_ = RI / 0.66
    RP = 0.36 * k_
    img = np.array([0.93, 0.93, 0.95]) * (1 - 0.25 * ss(0.1, 1.0, v))[:, None]
    glow = ss(0.75, -0.9, v / RI)
    t = rho / RI
    ir = c[None] * (0.28 + 1.25 * glow)[:, None] + 0.10 * (glow ** 3)[:, None]
    ir *= (1 - 0.72 * ss(0.80, 1.0, t))[:, None]
    ir = ir * (1 - 0.55 * ss(-0.1, 0.9, v / RI))[:, None]
    m = (1 - ss(RI - 0.03, RI + 0.03, rho))[:, None]
    img = img * (1 - m) + ir * m
    m = (1 - ss(RP - 0.03, RP + 0.03, rho))[:, None]
    img = img * (1 - m) + c * 0.03 * m
    uu, vv = u / k_, v / k_
    hl = 1 - ss(0.17, 0.2, np.hypot(uu + 0.24, vv - 0.27))
    hl = np.maximum(hl, 1 - ss(0.065, 0.085, np.hypot(uu - 0.22, vv + 0.25)))
    return img * (1 - hl[:, None]) + hl[:, None], hl


class Scene:
    def __init__(self, name, vox):
        os.environ["K3D_BODY"] = "1"
        k.set_frame(name)
        spec = k.CAST[name]()
        if os.environ.get("PREV_NAKED"):                      # without clothes and flower
            spec["garments"], spec["rigid"] = [], []
        k.fit_clothes(spec)
        hs, HO, SH = k.grow_head(spec)
        self.spec, self.hs = spec, hs
        hp = lambda p: HO + (np.array(p, float) - HO) * hs + SH                      # noqa: E731
        prims = [q for q in spec["prims"] if q.op in ("add", "sub")]
        self.prims = prims
        self.adds = [q for q in prims if q.op == "add"]
        base_f = lambda p: k.field(prims, p)                                          # noqa: E731
        self.base_f = base_f
        y_far = max(2.2, max(float(q.hi[1]) for q in prims if q.part == "Head" and q.op == "add") + 0.1)
        ys = np.linspace(y_far, -0.2, 961)

        def surf_y(x, z):
            d = base_f(np.stack([np.full_like(ys, x), ys, np.full_like(ys, z)], 1))
            return float(ys[np.argmax(d < 0)])
        self.surf_y = surf_y
        e = dict(spec["eyes"])
        e["x"], e["r"], e["z"] = e["x"] * hs, e["r"] * hs * 1.2, hp((0, 0, e["z"]))[2]
        self.e = e
        EFLAT, EMBED = e.get("flat", 0.22), e.get("embed", 0.8)
        self.eyes, self.efr = {}, {}
        for sx in (-1, 1):
            sp = np.array([sx * e["x"], surf_y(sx * e["x"], e["z"]), e["z"]])
            n = k.grad(base_f, np.array([sp]))[0]
            n /= np.linalg.norm(n)
            n = n * e.get("follow", 1.0) + np.array([0, 1.0, 0]) * (1 - e.get("follow", 1.0))
            self.efr[sx] = k.frame_np(n)
            self.eyes[sx] = sp - self.efr[sx][:, 1] * e["r"] * EFLAT * EMBED
        self.erad = np.array([e["r"], e["r"] * EFLAT, e["r"]])
        mo = dict(spec["mouth"])
        for k_ in ("W", "H", "D", "curve"):
            mo[k_] *= hs
        mo["z"] = hp((0, 0, mo["z"]))[2]
        mo["y0"] = surf_y(0, mo["z"])
        self.mo = mo
        # rigid things: a nose ball, the flower (a flat disc with a yellow middle)
        self.rig = []
        for it in spec.get("rigid", []):
            head_it = it.get("part", "Head") == "Head"
            p = hp(it["pos"]) if head_it else np.array(it["pos"], float)
            if it.get("on_surface"):
                p[1] = surf_y(p[0], p[2]) + it.get("lift", 0.0)
            n = k.grad(base_f, np.array([p]))[0]
            n /= np.linalg.norm(n)
            Lf = k.frame_np(n)
            if it.get("flower"):
                rr = it["flower"] * hs
                self.rig.append((p, Lf, np.array([rr * 1.7, rr * 0.4, rr * 1.7]), k.lin(it["col"]), k.lin(it["col2"]), rr))
            else:
                self.rig.append((p, Lf, np.array(it["r"]) * (hs if head_it else 1.0), k.lin(it["col"]), None, 0))
        # grid
        lo = np.min([q.lo for q in self.adds], 0) - 0.15
        hi = np.max([q.hi for q in self.adds], 0) + 0.15
        D, xs, ys_, zs = k.grid_field(prims, lo, hi, vox)
        P = np.stack(np.meshgrid(xs, ys_, zs, indexing="ij"), -1).reshape(-1, 3)
        self.gar = []
        for g_ in spec.get("garments", []):
            f = self.garment_f(g_)
            D = np.minimum(D, k.chunked(f, P, 200000).reshape(D.shape))
            self.gar.append((g_, f))
        for sx in (-1, 1):
            D = np.minimum(D, self.eye_f(sx)(P).reshape(D.shape))
        for r_ in self.rig:
            D = np.minimum(D, self.rig_f(r_)(P).reshape(D.shape))
        self.D, self.ax = D, (xs, ys_, zs)

    def garment_f(self, g_):
        sub = [q for q in self.adds if q.tag in g_["over"] or q.part in g_["over"]]
        th = g_.get("thick", 0.05)

        def f(p):
            d = k.field(sub, p) - th
            for q in g_.get("extra", []):
                d = k.smin(d, q.fn(p), q.k)
            for q in g_.get("region", []):
                d = k.smax(d, q.fn(p) if q.op == "add" else -q.fn(p), q.k)
            for q in g_.get("extra_after", []):
                d = k.smin(d, q.fn(p), q.k)
            return d
        return f

    def _ell(self, c, Lf, rad):
        def f(p):
            ql = (p - c) @ Lf
            k0 = np.linalg.norm(ql / rad, axis=1)
            k1 = np.linalg.norm(ql / (rad * rad), axis=1)
            return np.where(k1 < 1e-9, -rad.min(), k0 * (k0 - 1.0) / np.maximum(k1, 1e-9))
        return f

    def eye_f(self, sx):
        return self._ell(self.eyes[sx], self.efr[sx], self.erad)

    def rig_f(self, r_):
        return self._ell(r_[0], r_[1], r_[2])

    def colour(self, P):
        spec, hs = self.spec, self.hs
        main = k.lin(spec["main"])
        cols = np.stack([q.col if q.col is not None else main for q in self.adds])
        dd = np.stack([q.fn(P) for q in self.adds], 1)
        cm = np.exp(-(dd - dd.min(1, keepdims=True)) / 0.03)
        cm /= cm.sum(1, keepdims=True)
        C = cm @ cols
        for q in spec.get("paints", []):
            a = ss(q.edge, -q.edge, q.fn(P)) * q.alpha
            C = C * (1 - a[:, None]) + q.col * a[:, None]
        db = self.base_f(P)
        best = db.copy()
        # mouth line (closed smile)
        mo = self.mo
        W, H, zc, cv, bias = mo["W"], mo["H"], mo["z"], mo["curve"], mo.get("bias", 0.45)
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        u = x / W
        lw = mo.get("line_w", 1.1)
        zl = zc + cv * np.minimum(u ** 2, 1.6) + bias * H * np.sqrt(np.maximum(0, 1 - np.minimum(1, np.abs(u)) ** 2))
        zl = zl + 0.75 * 0.13 * (2.2 * np.tanh(u ** 2 / 2.2) - 0.3) * np.exp(-(x / (1.7 * W)) ** 2)
        rad = mo.get("line_r", 0.016) * hs * np.maximum(0.0, 1 - (u / lw) ** 2) ** 0.4 * 1.5
        a = ss(rad + 0.012, rad - 0.012, np.abs(z - zl)) * (np.abs(u) < lw) * (y > mo["y0"] - 0.5 * hs)
        lc = k.lin(spec.get("line_col", spec.get("mouth_col", "#8A1F33"))) * 0.55
        C = C * (1 - a[:, None]) + lc * a[:, None]
        # brows
        bw = dict(spec.get("brow", {}))
        w_, t_ = bw.get("w", 0.19) * hs, bw.get("t", 0.05) * hs
        for sx in (-1, 1):
            Lf, c, r = self.efr[sx], self.eyes[sx], self.e["r"]
            q = (P - (c + Lf[:, 2] * r * bw.get("up", 1.28))) @ Lf
            a = ss(1.0, 0.8, np.hypot(q[:, 0] / w_, (q[:, 2] + 0.32 * q[:, 0] ** 2 / w_) / t_)) * (np.abs(q[:, 1]) < 0.3)
            C = C * (1 - a[:, None]) + k.lin(bw.get("col", "#5A3A28")) * a[:, None]
        spec_hl = np.zeros(len(P))
        for g_, f in self.gar:
            dg = f(P)
            m = dg < best
            Cg = np.tile(k.lin(g_["col"]), (len(P), 1))
            for q in g_.get("paints", []):
                a = ss(q.edge, -q.edge, q.fn(P)) * q.alpha
                Cg = Cg * (1 - a[:, None]) + q.col * a[:, None]
            C[m] = Cg[m]
            best = np.minimum(best, dg)
        for sx in (-1, 1):
            de = self.eye_f(sx)(P)
            m = de < best + 0.01
            if m.any():
                ql = (P[m] - self.eyes[sx]) @ self.efr[sx]
                uu, vv = ql[:, 0] / self.e["r"], ql[:, 2] / self.e["r"]
                rgb, hl = eye_rgb(uu, vv, self.e["iris"], self.e.get("iris_frac", 0.58))
                lash = k.lin(self.e.get("lash", "#2A1A1C"))
                lid = 0.9 - 0.12 * uu ** 2                         # the upper lid of an open, calm eye
                a = ss(lid - 0.05, lid + 0.0, vv)
                rgb = rgb * (1 - a[:, None]) + lash * a[:, None]
                a = ss(lid + 0.06, lid + 0.1, vv)
                rgb = rgb * (1 - a[:, None]) + C[m] * a[:, None]
                hl = hl * (vv < lid)
                C[m] = rgb
                spec_hl[m] = np.where(vv < lid, 1.0 + hl, 0)
            best = np.minimum(best, de)
        for r_ in self.rig:
            dr = self.rig_f(r_)(P)
            m = dr < best + 0.01
            if m.any():
                if r_[4] is not None:
                    ql = (P[m] - r_[0]) @ r_[1]
                    rr = np.hypot(ql[:, 0], ql[:, 2]) / r_[5]
                    th = np.arctan2(ql[:, 2], ql[:, 0])
                    a = ss(0.62, 0.5, rr)
                    C[m] = r_[3] * (0.9 + 0.1 * np.cos(5 * th))[:, None] * (1 - a[:, None]) + r_[4] * a[:, None]
                else:
                    C[m] = r_[3]
            best = np.minimum(best, dr)
        return C, spec_hl


def render(S, az, ppu, half_w, z0, z1):
    xs, ys, zs = S.ax
    a = math.radians(az)
    cam = np.array([math.sin(a), math.cos(a), 0.0])
    right = np.array([-math.cos(a), math.sin(a), 0.0])
    Wp, Hp = int(round(2 * half_w * ppu)), int(round((z1 - z0) * ppu))
    uu = (np.arange(Wp) + 0.5) / ppu - half_w
    vv = z1 - (np.arange(Hp) + 0.5) / ppu
    U, V = np.meshgrid(uu, vv)
    O = U.ravel()[:, None] * right + np.array([0, 0, 1.0]) * V.ravel()[:, None] + cam * 4.0
    n = len(O)
    step = 0.02
    t = np.zeros(n)
    hit = np.zeros(n, bool)
    alive = np.ones(n, bool)
    h = xs[1] - xs[0]

    def samp(P, Dg=None):
        idx = [(P[:, 0] - xs[0]) / h, (P[:, 1] - ys[0]) / h, (P[:, 2] - zs[0]) / h]
        return map_coordinates(S.D if Dg is None else Dg, idx, order=1, mode="constant", cval=1.0)
    for _ in range(260):
        ia = np.where(alive)[0]
        if not len(ia):
            break
        d = samp(O[ia] - cam * t[ia, None])
        hh = d < 0.004
        hit[ia[hh]] = True
        alive[ia[hh]] = False
        t[ia[~hh]] += np.clip(d[~hh] * 0.8, step * 0.5, 0.25)
        alive[ia[~hh & (t[ia] > 8.0)]] = False
    img = np.ones((n, 3)) * np.array([0.93, 0.92, 0.9])
    ih = np.where(hit)[0]
    P = O[ih] - cam * t[ih, None]
    Ds = gaussian_filter(np.minimum(S.D, 0.3), 0.8)
    e = h
    N = np.stack([samp(P + np.eye(3)[i] * e, Ds) - samp(P - np.eye(3)[i] * e, Ds) for i in range(3)], 1)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    C, hl = S.colour(P)
    key = right * 0.45 + cam * 0.62 + np.array([0, 0, 0.62])
    key /= np.linalg.norm(key)
    lam = np.clip(N @ key, 0, 1)
    wrap = np.clip(N @ key * 0.5 + 0.5, 0, 1)
    ao = np.clip(samp(P + N * 0.18) / 0.18, 0.35, 1.0)
    sh = (0.5 + 0.32 * lam + 0.3 * wrap) * (0.75 + 0.25 * ao)
    rim = 0.08 * np.clip(1 - N @ cam, 0, 1) ** 2
    col = C * (sh + rim)[:, None] * np.array([1.0, 0.97, 0.92])
    iseye = hl > 0
    col[iseye] = C[iseye] * 0.95
    col = np.clip(col, 0, 1)
    img[ih] = np.where(col > 0.0031308, 1.055 * col ** (1 / 2.4) - 0.055, 12.92 * col)
    return (img.reshape(Hp, Wp, 3) * 255).astype(np.uint8)


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    a = sys.argv[1:]

    def opt(n, d):
        return type(d)(a[a.index(n) + 1]) if n in a else d
    out, names = a[0], a[1].split(",")
    vox, ppu = opt("--vox", 0.035), opt("--ppu", 70)
    views = opt("--views", "front,tq,side").split(",")
    face = "--face" in a
    AZ = dict(front=0, tq=38, side=90, back=180)
    cols = []
    for nme in names:
        S = Scene(nme, vox)
        zt = max(float(q.hi[2]) for q in S.adds)
        if face:
            zc = S.e["z"] - 0.1 * S.hs
            win = (1.9, zc - 1.6, zc + 1.9)
        else:
            win = (float(os.environ.get("PREV_HW", 2.3)), -0.05, 5.75)
        ims = [render(S, AZ[v], ppu * (2 if face else 1), *win) for v in views]
        col = np.concatenate(ims, 0)
        im = Image.fromarray(col)
        ImageDraw.Draw(im).text((6, 4), "%s  h %.2f" % (nme, zt), fill=(0, 0, 0))
        cols.append(np.array(im))
        print(nme, "height %.2f" % zt, flush=True)
    Image.fromarray(np.concatenate(cols, 1)).save(out)
