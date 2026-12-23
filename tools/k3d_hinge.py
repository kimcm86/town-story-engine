"""The hinged mouth of a kids3d friend (2026-12-23), as plain numbers (numpy only, no Blender).

The old mouth is a bowl cut into the front of the OPEN face: the lower lip keeps the place it has on the shut
face, and from the side it stands out as a thin shelf. Here the SHUT head is the truth:

  * the head is torn along the lip surface S (z = the smile line, running back into the head);
  * everything under S turns about a hinge (an x axis near the ears) by  s * th0 * w(q):  w is 1 at the middle
    of the lower lip, falls to 0 at the mouth corners and at the back of the mouth, and deeper under the lip it
    widens into the whole chin; s = 0 shut, 1 open (the engine's close = 0), 1.5 wide open;
  * a pocket (palate above S, floor and tongue under S) is hollowed out behind lips of thickness `lip`.

So an open pose is a warp T_s of the shut head, and every vertex of the open mesh knows its shut place q:
any pose (shut, open, wide) is T_s(q) exactly. The shut face is the old face, point for point.

    hm = Hinge(F, mo, par, hs)          F = the shut head field (eye sockets cut), mo = the builder's mouth numbers
    d = hm.field(p, s)                  the head with the mouth open by s
    q, low, tongue = hm.shut_of(p, s)   shut place of surface points of that pose, which side of the tear
    p2 = hm.pose(q, low, s2)            the same points in another pose
"""
import numpy as np

BIAS = 0.45          # the lip line lies this far up the old bowl (kids_3d.py: zline)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


DEFAULT = dict(
    hinge=(0.0, 3.3),         # y, z of the hinge axis in design units (before the head grows): under the ear root
    drop=None,                # how far the middle of the lower lip goes down at s = 1 (None: as the old bowl)
    lip=0.045,                # thickness of the lips in front of the pocket
    k_lip=0.055,              # roundness of the lower lip's edge
    k_up=0.12,                # ... and of the upper lip's (rounder: seen from the side it must not be a beak)
    ext=1.3,                  # the mouth corner runs back along the muzzle to this x (x W): a thin slit, the
    tail=0.12,                # ... lower side of which opens by this share of the middle's drop
    tuck=0.10,                # at the corners the lower side also goes BACK under the upper lip by this much (like
    tuck_d=0.28,              # a dog's flews), fading over this depth: from the side the open mouth is a dark wedge
    back=0.34,                # the tear and the pocket reach this far behind the lips
    ramp=0.22,                # the floor of the mouth rises to the back over this length
    up=0.085, down=0.10,      # height of the palate / depth of the floor at the middle of the pocket
    chin=0.2,                 # under the lip line the weight widens into the whole chin over this depth
    chin_w=1.25,               # half width of the chin's weight (x W)
    y_fade=(0.3, 0.95),       # the chin's weight fades from the muzzle back to the neck between these y
    z_fade=(0.5, 0.85),       # ... and from this depth under the lip line down (the chest never moves)
    fan=1.0,                  # past the corners the two sides of the tear overlap in a fan of this slope
    tongue=(0.52, 0.15, 0.05) ,   # half sizes: x W, along y, thick
)


class Hinge:
    def __init__(self, F, mo, par, hs=1.0, hp=None):
        p = dict(DEFAULT)
        p.update(par or {})
        self.F, self.hs = F, hs
        self.W, self.H, self.cv, self.zc, self.y0 = mo["W"], mo["H"], mo["curve"], mo["z"], mo["y0"]
        hy, hz = p["hinge"]
        h_ = hp((0, hy, hz)) if hp else (0, hy, hz)
        self.yh, self.zh = float(h_[1]), float(h_[2])
        self.drop = (p["drop"] * hs) if p["drop"] else (1 + BIAS) * self.H
        self.th0 = self.drop / (self.y0 - self.yh)
        for k_ in ("lip", "k_lip", "k_up", "tuck", "tuck_d", "back", "ramp", "up", "down", "chin"):
            setattr(self, k_, p[k_] * hs)
        self.a_chin = p["chin_w"] * self.W
        self.yf = (p["y_fade"][0] * hs, p["y_fade"][1] * hs)
        self.zf = (p["z_fade"][0] * hs, p["z_fade"][1] * hs)
        self.fan, self.ext, self.tail = p["fan"], p["ext"], p["tail"]
        self.yb = self.y0 - self.lip - self.back                  # the back end of the tear
        self.tg = (p["tongue"][0] * self.W, p["tongue"][1] * hs, p["tongue"][2] * hs)
        m = 0.06
        self.lo = np.array([-2.25 * self.a_chin - m, self.yf[0] - 0.5 * hs, self.zc - self.zf[1] - 0.6 * hs])
        self.hi = np.array([2.25 * self.a_chin + m, self.y0 + 0.2 * hs, self.zc + self.cv * 1.6 + 0.25 * hs])

    # ---- the lip surface and the weights (all in the shut head's space)
    def zline(self, x):
        """The lip line: one smooth arc, the old height in the middle and at the corners, rising gently past
        them (the old line had a square-root drop at the corner: a hook at each end of the shut smile)."""
        u2 = np.minimum((x / self.W) ** 2, 2.6)
        return self.zc + BIAS * self.H + (self.cv - BIAS * self.H) * u2

    def lobe(self, x):
        """How much of the jaw's turn the lower lip takes across the mouth: 1 in the middle, the old ellipse to
        the front corners (x = W), then a thin tail back along the muzzle to x = ext * W."""
        un = np.abs(x) / self.W
        t_ = np.clip((un - 1) / (self.ext - 1), 0.0, 1.0)
        return np.maximum(np.sqrt(np.maximum(0.0, 1 - un ** 2)), self.tail * (1 - t_ * t_) * (un < self.ext))

    def weights(self, q):
        """(w of the lower side, w of the upper side). They are the same wherever there is no tear."""
        x, y, z = q[:, 0], q[:, 1], q[:, 2]
        depth = np.maximum(self.zline(x) - z, 0.0)
        A = self.lobe(x) * ss(self.yb, self.yb + self.ramp, y)
        ax = np.abs(x) / self.a_chin
        B = np.exp(-ax ** 2) * (1 - ss(1.6, 2.2, ax)) * ss(self.yf[0], self.yf[1], y)
        t = ss(0.0, self.chin, depth)
        fall = 1 - ss(self.zf[0], self.zf[1], depth)
        return (A + (B - A) * t) * fall, B * t * fall

    def tuck_of(self, q):
        """How far the lower side goes back at s = 1 (0 in the middle of the lip, most at the front corners)."""
        x, y, z = q[:, 0], q[:, 1], q[:, 2]
        un = np.abs(x) / self.W
        depth = np.maximum(self.zline(x) - z, 0.0)
        return (self.tuck * ss(0.65, 1.0, un) * (1 - ss(1.0, self.ext, un)) * (1 - ss(0.0, self.tuck_d, depth))
                * ss(self.yb, self.yb + self.ramp, y))

    def turn(self, q, w, s):
        ang = s * self.th0 * w
        ry, rz = q[:, 1] - self.yh, q[:, 2] - self.zh
        c, sn = np.cos(ang), np.sin(ang)
        return np.stack([q[:, 0], self.yh + c * ry + sn * rz, self.zh - sn * ry + c * rz], 1)

    def pose(self, q, low, s):
        wl, wu = self.weights(q)
        p = self.turn(q, np.where(low, wl, wu), s)
        p[:, 1] -= min(s, 1.5) * self.tuck_of(q) * low
        return p

    def unpose(self, p, s, lower, iters=60, alpha=0.45):
        q = p.copy()
        for _ in range(iters):
            w = self.weights(q)[0 if lower else 1]
            t = self.turn(q, w, s)
            if lower:
                t[:, 1] -= min(s, 1.5) * self.tuck_of(q)
            q = q - alpha * (t - p)
        return q

    # ---- the two sides of the tear, as solids in the shut head's space
    def _ex(self, q):
        return np.maximum(np.maximum(np.abs(q[:, 0]) - self.ext * self.W, self.yb - q[:, 1]), 0.0)

    def pocket(self, q, f0):
        x, z = q[:, 0], q[:, 2]
        dz = z - self.zline(x)
        r = np.array([0.93 * self.W, 0.5 * self.back + 0.02 * self.hs, 1.0])
        yc = self.y0 - self.lip - 0.5 * self.back + 0.02 * self.hs
        u = np.stack([x / r[0], (q[:, 1] - yc) / r[1], dz / np.where(dz > 0, self.up, self.down)], 1)
        k0 = np.linalg.norm(u, axis=1)
        d = (k0 - 1.0) * min(self.up, self.down)                 # rough distance: good enough near the wall
        return smax(d, f0 + self.lip, 0.02 * self.hs)             # never nearer to the skin than the lip is thick

    def tongue(self, q):
        c = np.array([0.0, self.y0 - self.lip - 0.03 * self.hs - self.tg[1], self.zline(0.0) - self.down * 0.62])
        u = (q - c) / np.array(self.tg)
        k0 = np.linalg.norm(u, axis=1)
        k1 = np.linalg.norm(u / np.array(self.tg), axis=1)
        return np.where(k1 < 1e-6, -self.tg[2], k0 * (k0 - 1.0) / np.maximum(k1, 1e-6))

    def sides(self, p, s):
        """Both sides of the tear at points p of pose s: (field, shut place) of the upper and of the lower side."""
        inb = np.all((p > self.lo) & (p < self.hi), 1)
        fU, fL = np.empty(len(p)), np.empty(len(p))
        qU, qL = p.copy(), p.copy()
        if (~inb).any():
            fU[~inb] = fL[~inb] = self.F(p[~inb])
        tg = np.full(len(p), 1.0)
        if inb.any():
            pi = p[inb]
            a, b = self.unpose(pi, s, False), self.unpose(pi, s, True)
            qU[inb], qL[inb] = a, b
            f0a = self.F(a)
            same = np.abs(a - b).max(1) < 1e-6
            f0b = f0a.copy()
            if (~same).any():
                f0b[~same] = self.F(b[~same])
            ua = smax(smax(f0a, -self.pocket(a, f0a), 0.045 * self.hs),
                      -(a[:, 2] - self.zline(a[:, 0])) - self.fan * self._ex(a), self.k_up)
            lb = smax(smax(f0b, -self.pocket(b, f0b), 0.045 * self.hs),
                      (b[:, 2] - self.zline(b[:, 0])) - self.fan * self._ex(b), self.k_lip)
            t_ = self.tongue(b)
            tg[inb] = t_
            fU[inb], fL[inb] = ua, smin(lb, t_, 0.04 * self.hs)
        return fU, qU, fL, qL, tg

    def field(self, p, s):
        fU, _, fL, _, _ = self.sides(p, s)
        return np.minimum(fU, fL)

    def shut_of(self, p, s):
        """For surface points of pose s: their place on the shut head, whether they belong to the lower side, and
        the tongue's distance there."""
        fU, qU, fL, qL, tg = self.sides(p, s)
        low = fL < fU
        return np.where(low[:, None], qL, qU), low, tg
