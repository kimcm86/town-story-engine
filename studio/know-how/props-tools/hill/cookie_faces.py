"""Draw the giant cookie's chips FLAT (no Blender) from bounce/core/cookie_chips.py: every prop, both faces, turned
in 30 degree steps. Look for faces on this sheet BEFORE rendering anything; someone who did not place the chips
judges it. Also prints the face rule (cookie_chips.face_risks) for every drawn chip set: all must be [].

    python3 studio/know-how/props-tools/hill/cookie_faces.py out.jpg
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "bounce", "core"))
import cookie_chips as C  # noqa: E402

STEP = int(os.environ.get('STEP', '10'))      # degrees between turns (30 missed a faint pair of eyes once: VP)
T, SS = (112 if STEP < 30 else 168), 3        # tile size, oversampling
DOUGH, EDGE, CRUMB, CHIP, GRASS = "#e3b06c", "#d9a25e", "#f3d9a4", "#5a3320", "#8fd27f"
KIND = ((1.0, 0.86), (1.25, 0.72), (0.75, 0.675))      # half sizes in chip radii (as built)


def tile(chips, R, bites, outline, ang, mirror, grains):
    n = T * SS
    im = Image.new("RGB", (n, n), GRASS)
    d = ImageDraw.Draw(im)
    k = n * 0.46 / R
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(x, y):
        if mirror:
            x = -x
        return (n / 2 + (x * ca - y * sa) * k, n / 2 - (x * sa + y * ca) * k)

    def rho(a):
        r = R * (outline(a) if outline else 1.0)
        for (cx, cy, b) in bites:
            c = math.hypot(cx, cy)
            phi = a - math.atan2(cy, cx)
            sn = c * math.sin(phi)
            if abs(sn) < b and math.cos(phi) > 0:
                r = min(r, c * math.cos(phi) - math.sqrt(b * b - sn * sn))
        return r
    for f, col in ((1.0, EDGE), (0.80, DOUGH)):
        d.polygon([P(min(rho(a), f * R * (outline(a) if outline else 1.0)) * math.cos(a),
                     min(rho(a), f * R * (outline(a) if outline else 1.0)) * math.sin(a))
                   for a in [2 * math.pi * i / 360 for i in range(360)]], fill=col)
    for (x, y, r) in grains:
        if math.hypot(x, y) * R < rho(math.atan2(y, x)) - 0.05 * R:
            px, py = P(x * R, y * R)
            d.ellipse((px - r * R * k, py - r * R * k, px + r * R * k, py + r * R * k), fill="#eec486")
    for (x, y, s, kind, spin) in chips:
        hx, hy = KIND[kind][0] * s * R, KIND[kind][1] * s * R
        cs, sn = math.cos(math.radians(spin)), math.sin(math.radians(spin))
        if kind == 2:
            pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        else:
            pts = [(hx * math.cos(t), hy * math.sin(t)) for t in [2 * math.pi * i / 28 for i in range(28)]]
        d.polygon([P(x * R + px * cs - py * sn, y * R + px * sn + py * cs) for px, py in pts], fill=CHIP)
    return im.resize((T, T), Image.LANCZOS)


def main(out):
    Rb = 3.3
    shared = C.bite(0.0, **C.MELLOW_BITE) + C.bite(100.0, 0.8, 0.9) + C.bite(182.0, 0.8, 1.1) + C.bite(265.0, 0.8, 0.9)
    pr = 0.66
    rows = [("giant_cookie front", C.BIG_FRONT, Rb, (), None, False, C.grains(31, 16)),
            ("giant_cookie back", C.BIG_BACK, Rb, (), None, True, C.grains(32, 16)),
            ("giant_cookie_bitten front", C.BIG_FRONT, Rb, C.bite(C.BITTEN_ANG, **C.MELLOW_BITE), None, False, C.grains(31, 16)),
            ("giant_cookie_bitten back", C.BIG_BACK, Rb, C.bite(C.BITTEN_ANG, **C.MELLOW_BITE), None, True, C.grains(32, 16)),
            ("giant_cookie_shared (top only)", C.BIG_FRONT, Rb, shared, None, False, C.grains(31, 16)),
            ("giant_cookie_piece (top only)", C.PIECE_FRONT, pr, [(pr * 1.15, 0.0, pr * 0.5), (-pr * 1.2, pr * 0.3, pr * 0.55)],
             C.piece_outline(), False, C.grains(33, 5, 0.5))]
    NT = 360 // STEP
    S = Image.new("RGB", (NT * T, len(rows) * (T + 16)), "white")
    d = ImageDraw.Draw(S)
    for ri, (name, chips, R, bites, outline, mirror, gr) in enumerate(rows):
        left = C.kept(chips, R, bites, outline)
        ok = C.JUDGED_OK.get("BIG_FRONT", ()) if chips is C.BIG_FRONT and len(left) == len(chips) else ()
        risks = C.face_risks(left)
        print("%-32s chips %2d  face rule: %s  judged and passed on the sheet: %s" % (
            name, len(left), [r for r in risks if r not in ok], [r for r in risks if r in ok]))
        d.text((4, ri * (T + 16) + 2), "%s, turned in steps of %d degrees" % (name, STEP), fill="black")
        for ci in range(NT):
            S.paste(tile(left, R, bites, outline, ci * STEP, mirror, gr), (ci * T, ri * (T + 16) + 16))
    S.save(out, quality=92)
    print(out, S.size)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "cookie_faces.jpg")
