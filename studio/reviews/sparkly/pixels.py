"""Pass lines measured on the grey pictures (colours of the grey video).   python3 studio/reviews/sparkly/pixels.py"""
import glob
import os
import numpy as np
from PIL import Image
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../bounce/clips/sparkly_footprints/grey/segs/%02d/frames/*.png")
NUMS = [n for n in range(1, 27) if n != 21]


def fr(n):
    return [np.array(Image.open(p).convert("RGB")).astype(float) for p in sorted(glob.glob(G % NUMS.index(n)))]


def masks(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return dict(moko=(g > r * 1.18) & (g > b * 1.02) & (g > 60), tavi=(r > g * 1.18) & (g > b * 1.12) & (r < g * 1.45) & (r > 90) & (b > 60), lolo=(r > g * 1.12) & (b > g * 1.02) & (r > 90),
                gold=(r > b * 1.9) & (g > b * 1.45) & (r > 110))


def gap(a, left, right, rows):
    """smallest free width between two friends in the rows of their heads, % of the picture"""
    m, best = masks(a), 99
    for y in range(*rows):
        l, r = np.where(m[left][y, :200])[0], 160 + np.where(m[right][y, 160:])[0]      # (his red-brown eyes count as fox colour)
        if len(l) > 3 and len(r) > 3:
            best = min(best, 100 * (r.min() - l.max()) / a.shape[1])
    return best


if __name__ == "__main__":
    F = fr(3)
    print("3  nose to face, smallest gap: %.1f %% of the width (want 4)" % min(gap(a, "moko", "tavi", (255, 420)) for a in F))
    F = fr(20)
    g = [masks(a)["gold"].mean() * 100 for a in F]
    k0 = next(k for k, v in enumerate(g) if v > 0.4)
    print("20 snow before the first landing (%d pictures): %d pictures with anything gold or violet" % (k0, sum(v > 0.05 for v in g[:k0 - 1])))
    a = fr(24)[-1]
    gm = masks(a)["gold"]
    ys, xs = np.where(gm[:520])
    cols = np.where(gm[:520].sum(0) > 0)[0]
    q = {}
    H, W = a.shape[:2]
    sat = (a.max(2) - a.min(2))
    med = np.median(a.reshape(-1, 3), 0)
    diff = np.abs(a - med).max(2) > 9
    # the crown: everything that is not snow, connected to the middle
    from collections import deque
    seen, dq = np.zeros((H, W), bool), deque([(H // 2, W // 2)])
    diff = diff & ~gm
    while dq:
        y, x = dq.popleft()
        if 0 <= y < H and 0 <= x < W and not seen[y, x] and diff[y, x]:
            seen[y, x] = True
            dq.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
    yy, xx = np.mgrid[:H, :W]
    seen &= np.hypot(yy - np.median(np.where(seen)[0]), xx - np.median(np.where(seen)[1])) < 66      # thin outlines of prints that touch it do not count
    cy, cx = np.where(seen)
    print("24 crown centre %.1f, %.1f; petals' centre %.1f, %.1f" % ((cx.min() + cx.max()) / 2, (cy.min() + cy.max()) / 2, (xs.min() + xs.max()) / 2, 0), end=" ")
    c = np.array([(cx.min() + cx.max()) / 2, (cy.min() + cy.max()) / 2])
    gy, gx = np.where(gm)
    crown = np.c_[cx, cy]
    edge = crown[::7]
    for nm, sx, sy in (("up left", -1, -1), ("up right", 1, -1), ("low left", -1, 1), ("low right", 1, 1)):
        s_ = ((gx - c[0]) * sx > 12) & ((gy - c[1]) * sy > 0) & (np.abs(gy - c[1]) < 175)
        P = np.c_[gx[s_], gy[s_]]
        q[nm] = (np.sqrt(((P[:, None] - edge[None]) ** 2).sum(2)).min(), P[:, 1].min(), P[:, 1].max())
    ty, by = min(v[1] for v in q.values()), max(v[2] for v in q.values())
    print("-> off by %.1f %% of the height (want 2); gaps %s %% of the height" % (100 * abs((ty + by) / 2 - c[1]) / H, {k: round(100 * v[0] / H, 1) for k, v in q.items()}))
    F = fr(26)
    b = F[-1]
    on = masks(b)["gold"]
    v = (F[30][..., 2] > F[30][..., 0] * 1.12) & (F[30][..., 2] > F[30][..., 1] * 1.12) & (np.arange(640)[:, None] > 410) & (np.arange(640)[:, None] < 480) & (np.arange(360)[None] > 230) & (np.arange(360)[None] < 300)
    ys, xs = np.where(v)
    if len(ys):
        box = on[ys.min() - 2:ys.max() + 3, xs.min() - 2:xs.max() + 3]
        print("26 last print: %.1f %% wide, lowest point %.1f %% of the height, gold at the end %.0f %% of its box" % (100 * (xs.max() - xs.min() + 1) / 360, 100 * ys.max() / 640, 100 * box.mean()))
