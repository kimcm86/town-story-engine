"""Kids-animation style, cast 2 (2026-12-20): four new original friends with a more modern cute look.

    python tools/kids_cast2.py           builds every character below into assets/avatars_classic/<name>/

What is new compared with cast 1 (tools/kids_cast.py, kept for the videos that already use it):
  * big eyes with a white, a coloured iris, a pupil, an upper lid line and several sparkles
  * eyes sit lower on the face (a wide forehead), a small open smile with a tongue
  * a short pear-shaped body, arms with round mitten hands, legs with feet that point forward
  * species details as small soft shapes (spikes, gills, floppy ears, a scarf...)

Characters (all original; names and looks checked by the copyright team, see studio/reviews/character-cast2.md):
  moko   mint baby dinosaur, coral back spikes, short tail   (big-hearted, clumsy)
  lolo   pink axolotl, frilly gills, tail fin                 (curious, giggly)
  mellow caramel capybara, small ears, wide nose, a flower    (calm, wise)
  nubi   cream puppy, floppy ears, red scarf                  (bouncy, brave)

The skeleton (part names, pivots, feet on the ground) matches cast 1, so every verb, camera and check works.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kids_cast as kc  # noqa: E402  (meshes, faces, expressions)

ellipsoid, part, accessory, hexrgb = kc.ellipsoid, kc.part, kc.accessory, kc.hexrgb
S = kc.S
INK = (44, 30, 34, 255)


def merge(*ms):
    return kc.merge(*ms)


def turned(m, deg, about=(0.0, 0.0), axis="z"):
    """Rotate a mesh in the x-y plane (axis z) or y-z plane (axis x) around a point."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for x, y, z in m["verts"]:
        if axis == "z":
            dx, dy = x - about[0], y - about[1]
            out.append((about[0] + dx * ca - dy * sa, about[1] + dx * sa + dy * ca, z))
        else:
            dy, dz = y - about[0], z - about[1]
            out.append((x, about[0] + dy * ca - dz * sa, about[1] + dy * sa + dz * ca))
    return dict(m, verts=out)


# ------------------------------------------------------------------ faces

IRIS = [(120, 80, 60)]          # set per character before drawing


def big_eye(im, cx, cy, w, h, ink=INK):
    """White, coloured iris (dark at the top, glowing at the bottom), pupil, upper lid line, lash flick, sparkles."""
    w, h = w * 1.22, h * 1.2
    left = cx < S / 2
    iris = IRIS[0]
    box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([box[0] - 7, box[1] - 7, box[2] + 7, box[3] + 7], fill=ink)
    d.ellipse(box, fill=(255, 255, 255, 255))
    inner = Image.new("RGBA", im.size, (0, 0, 0, 0))
    di = ImageDraw.Draw(inner)
    iw, ih, icx, icy = w * 0.8, h * 0.84, cx + (w * 0.03 if left else -w * 0.03), cy + h * 0.05
    di.ellipse([icx - iw / 2, icy - ih / 2, icx + iw / 2, icy + ih / 2], fill=iris + (255,))
    dark = tuple(int(c * 0.45) for c in iris) + (255,)
    shade = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shade).ellipse([icx - iw * 0.6, icy - ih * 0.75, icx + iw * 0.6, icy - ih * 0.05], fill=dark)
    inner.alpha_composite(shade.filter(ImageFilter.GaussianBlur(w * 0.08)))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    light = tuple(min(255, int(c * 1.35 + 40)) for c in iris) + (220,)
    ImageDraw.Draw(glow).ellipse([icx - iw * 0.32, icy + ih * 0.12, icx + iw * 0.32, icy + ih * 0.44], fill=light)
    inner.alpha_composite(glow.filter(ImageFilter.GaussianBlur(w * 0.07)))
    ImageDraw.Draw(inner).ellipse([icx - iw * 0.27, icy - ih * 0.3, icx + iw * 0.27, icy + ih * 0.2], fill=ink)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse([iw_ for iw_ in box], fill=255)
    lay.alpha_composite(Image.composite(inner, Image.new("RGBA", im.size, (0, 0, 0, 0)), mask))
    d = ImageDraw.Draw(lay)
    # upper lid: a thick line over the top of the eye and a little flick at the outer corner
    d.arc([box[0] - 8, box[1] - 9, box[2] + 8, box[3] + 4], 198, 342, fill=ink, width=20)
    ox = box[0] + 4 if left else box[2] - 4
    sx = -1 if left else 1
    d.line([(ox, cy - h * 0.22), (ox + sx * 20, cy - h * 0.34)], fill=ink, width=12)
    # sparkles
    d.ellipse([icx + iw * 0.02, icy - ih * 0.42, icx + iw * 0.4, icy - ih * 0.06], fill=(255, 255, 255, 255))
    d.ellipse([icx - iw * 0.36, icy + ih * 0.1, icx - iw * 0.14, icy + ih * 0.3], fill=(255, 255, 255, 240))
    d.ellipse([icx + iw * 0.16, icy + ih * 0.24, icx + iw * 0.28, icy + ih * 0.34], fill=(255, 255, 255, 210))
    im.alpha_composite(lay)


_orig_mouth = kc._mouth


def cute_mouth(d, kind, beak=False, ink=(38, 30, 36, 255)):
    """Cast-2 mouths sit a little lower; 'smile' becomes a small open smile with a tongue."""
    base = d._image
    tmp = Image.new("RGBA", base.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    if kind == "smile":
        cx, cy = S / 2, 650
        td.chord([cx - 40, cy - 26, cx + 40, cy + 40], 0, 180, fill=(150, 46, 62, 255), outline=INK, width=10)
        td.chord([cx - 22, cy + 10, cx + 22, cy + 48], 180, 360, fill=(255, 128, 146, 255))
        td.arc([cx - 40, cy - 26, cx + 40, cy + 40], 0, 180, fill=INK, width=10)
        td.line([cx - 40, cy + 7, cx + 40, cy + 7], fill=INK, width=10)
    else:
        _orig_mouth(td, kind, beak, ink)
    base.alpha_composite(tmp, (0, 40))


# ------------------------------------------------------------------ body

HEAD_R = (1.28, 1.12, 1.12)


def build(name, role, main, belly, iris, legs=None, hands=None, extras=(), head_r=HEAD_R, ey=565):
    legs = legs or main
    d = os.path.join(kc.OUT, name)
    os.makedirs(os.path.join(d, "faces"), exist_ok=True)
    Image.new("RGB", (64, 64), tuple(int(c * 255) for c in hexrgb(main))).save(os.path.join(d, "body.png"))
    Image.new("RGB", (8, 8), tuple(int(c * 255) for c in hexrgb(legs))).save(os.path.join(d, "limb_legs.png"))

    torso = ellipsoid((0, -1.45, 0), (0.82, 0.85, 0.72), nu=36, nv=24)
    head = ellipsoid((0, 0, 0), head_r, nu=44, nv=30, uv_fn=kc.head_uv(head_r))

    def arm(sx):
        m = merge(ellipsoid((0, 0.06, 0), (0.2, 0.36, 0.21)), ellipsoid((0, -0.32, -0.04), (0.24, 0.23, 0.24)))
        return turned(m, 18 * sx, (0, 0.42))

    leg = merge(ellipsoid((0, 0.05, 0), (0.27, 0.3, 0.27)), ellipsoid((0, -0.3, -0.12), (0.3, 0.17, 0.38)))
    parts = {
        "Torso": part((0, 0, 0), (0, 0, 0), None, torso, "body.png"),
        "Head": part((0, 0.26, 0), (0, -0.45, 0), "Torso", head, "face.png", hexrgb(main)),
        "Left Arm": part((-0.86, -1.22, 0), (-0.68, -0.8, 0), "Torso", arm(-1), "body.png"),
        "Right Arm": part((0.86, -1.22, 0), (0.68, -0.8, 0), "Torso", arm(1), "body.png"),
        "Left Leg": part((-0.42, -2.5, 0), (-0.42, -2.2, 0), "Torso", leg, "limb_legs.png"),
        "Right Leg": part((0.42, -2.5, 0), (0.42, -2.2, 0), "Torso", leg, "limb_legs.png"),
    }
    accs = [accessory("belly", "Torso", ellipsoid((0, -1.5, -0.26), (0.63, 0.64, 0.52), nu=36, nv=24), hexrgb(belly))]
    for k, (pname, mesh, col) in enumerate(extras):
        accs.append(accessory("%s_%d" % (name, k), pname, mesh, hexrgb(col)))
    av = dict(name=name, rig="R6", height=1.0, style="kids", parts=parts, accessories=accs)
    json.dump(av, open(os.path.join(d, "avatar.json"), "w"))

    IRIS[0] = tuple(int(c * 255) for c in hexrgb(iris))
    kc.glossy_eye, kc._mouth = big_eye, cute_mouth
    try:
        for e in kc.EXPRESSIONS:
            kc.draw_face(e, False, ex=196, ey=ey).save(os.path.join(d, "faces", e + ".png"))
        kc.draw_face("neutral", False, ex=196, ey=ey).save(os.path.join(d, "face.png"))
    finally:
        kc._mouth = _orig_mouth
    json.dump(dict(name=name, role=role, style="kids", height=1.0),
              open(os.path.join(kc.SPECS, name + ".json"), "w"), indent=2)
    print("built", name, "-", role)


# ------------------------------------------------------------------ the four friends (species details)

def moko():
    sp = "#FF8F7A"
    ex = [("Head", ellipsoid((0, 1.1, -0.05), (0.12, 0.2, 0.16)), sp),
          ("Head", ellipsoid((0, 1.0, 0.45), (0.11, 0.22, 0.17)), sp),
          ("Head", ellipsoid((0, 0.72, 0.9), (0.11, 0.2, 0.17)), sp),
          ("Torso", ellipsoid((0, -0.95, 0.62), (0.1, 0.17, 0.15)), sp),
          ("Torso", ellipsoid((0, -1.4, 0.72), (0.09, 0.15, 0.13)), sp),
          ("Torso", ellipsoid((0, -2.0, 0.62), (0.34, 0.28, 0.38)), "#7ED9B5"),
          ("Torso", ellipsoid((0, -2.12, 1.02), (0.22, 0.19, 0.3)), "#7ED9B5"),
          ("Torso", ellipsoid((0, -2.18, 1.34), (0.13, 0.11, 0.18)), "#7ED9B5")]
    build("moko", "kids cast 2: mint baby dinosaur (big-hearted, clumsy)", "#7ED9B5", "#FFE6C9", "#E39A2D",
          extras=ex)


def lolo():
    g = "#FF6FA8"
    ex = []
    for sx in (-1, 1):
        for k, ang in enumerate((-30, 5, 40)):
            m = ellipsoid((sx * 1.5, 0.2, 0.1), (0.4, 0.17, 0.07))           # soft flat frond
            ex.append(("Head", turned(m, ang * sx, (sx * 1.12, 0.2)), g))
    ex.append(("Torso", ellipsoid((0, -1.85, 0.72), (0.1, 0.5, 0.52)), "#FF9CC6"))
    build("lolo", "kids cast 2: pink axolotl (curious, giggly)", "#FFB3D1", "#FFF0F6", "#8E6BD8", extras=ex)


def mellow():
    ex = []
    for sx in (-1, 1):
        ex.append(("Head", ellipsoid((sx * 0.98, 0.72, 0.42), (0.17, 0.15, 0.11)), "#9C6E42"))
        ex.append(("Head", ellipsoid((sx * 0.12, -0.16, -1.13), (0.06, 0.04, 0.03)), "#2E1C12"))
    ex.append(("Head", ellipsoid((0, -0.18, -1.0), (0.3, 0.17, 0.14)), "#6E4429"))
    for k in range(5):                              # a little yellow flower over the right ear
        a = k * 2 * math.pi / 5
        ex.append(("Head", ellipsoid((0.7 + 0.16 * math.cos(a), 0.78 + 0.16 * math.sin(a), -0.42), (0.12, 0.12, 0.06)),
                   "#FFD84D"))
    ex.append(("Head", ellipsoid((0.7, 0.78, -0.47), (0.06, 0.06, 0.04)), "#FF8A3C"))
    build("mellow", "kids cast 2: caramel capybara (calm, wise)", "#C8955F", "#E8C69E", "#6B4A2B",
          head_r=(1.38, 1.04, 1.14), ey=548, extras=ex)


def nubi():
    ex = []
    for sx in (-1, 1):
        ex.append(("Head", turned(ellipsoid((sx * 1.2, 0.05, 0.12), (0.3, 0.62, 0.2)), 12 * sx, (sx * 1.1, 0.6)),
                   "#E5A066"))
    ex.append(("Head", ellipsoid((0, -0.3, -1.08), (0.15, 0.1, 0.08)), "#3A2622"))
    ex.append(("Torso", ellipsoid((0, -0.66, 0), (0.74, 0.15, 0.66)), "#FF5C6C"))
    ex.append(("Torso", ellipsoid((0, -0.86, -0.58), (0.28, 0.24, 0.1)), "#FF5C6C"))
    ex.append(("Torso", turned(ellipsoid((0, -1.75, 0.82), (0.15, 0.3, 0.15)), -35, (-1.75, 0.7), "x"), "#E5A066"))
    build("nubi", "kids cast 2: cream puppy (bouncy, brave)", "#FFF4E2", "#FFFFFF", "#3F8EDB", hands=None, extras=ex)


CAST2 = {"moko": moko, "lolo": lolo, "mellow": mellow, "nubi": nubi}

if __name__ == "__main__":
    for n in (sys.argv[1:] or CAST2):
        CAST2[n]()
