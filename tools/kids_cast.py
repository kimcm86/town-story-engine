"""Kids-animation style: build the original round animal friends as engine avatars.

    python tools/kids_cast.py            builds every character below into assets/avatars_classic/<name>/

Each character is a normal engine avatar (same R6 part names, so every verb, camera and check works), but with soft
round bodies (big head, short legs), plain pastel colours and its own hand-drawn faces in <name>/faces/<expr>.png
(the renderer uses an avatar's own faces folder before the shared Roblox faces).

Characters (all original):
  bibi   pink bunny, long ears                (curious, brave)
  toto   brown bear cub, round ears            (gentle, hungry)
  sunny  yellow chick, a feather tuft, beak    (tiny, loud, cheerful)
  moss   green turtle with a shell             (slow, wise, kind)
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "avatars_classic")
SPECS = os.path.join(ROOT, "avatars_classic")

EXPRESSIONS = ["neutral", "happy", "joy", "grin", "talk", "sad", "cry", "sob", "teary", "shock", "scream", "terror",
               "worried", "angry", "furious", "smug", "sus", "love", "blushing", "sleep", "dizzy", "pain", "evil",
               "blank", "confused"]


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ------------------------------------------------------------------ meshes (Roblox space: x right, y up, -z forward)

def ellipsoid(c, r, nu=28, nv=18, uv_fn=None):
    """Closed ellipsoid around c with radii r. -> dict(verts, uvs, faces)."""
    verts, uvs, faces = [], [], []
    verts.append((c[0], c[1] + r[1], c[2]))
    for i in range(1, nv):
        th = math.pi * i / nv
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            verts.append((c[0] + r[0] * math.sin(th) * math.cos(ph), c[1] + r[1] * math.cos(th),
                          c[2] + r[2] * math.sin(th) * math.sin(ph)))
    verts.append((c[0], c[1] - r[1], c[2]))
    last = len(verts) - 1

    def ring(i, j):
        return 1 + (i - 1) * nu + (j % nu)
    for j in range(nu):
        faces.append([0, ring(1, j + 1), ring(1, j)])
    for i in range(1, nv - 1):
        for j in range(nu):
            a, b, c2, d = ring(i, j), ring(i, j + 1), ring(i + 1, j + 1), ring(i + 1, j)
            faces += [[a, b, c2], [a, c2, d]]
    for j in range(nu):
        faces.append([last, ring(nv - 1, j), ring(nv - 1, j + 1)])
    uvs = [uv_fn(v) if uv_fn else (0.5, 0.25) for v in verts]
    return dict(verts=verts, uvs=uvs, faces=faces)


def merge(*ms):
    out = dict(verts=[], uvs=[], faces=[])
    for m in ms:
        n = len(out["verts"])
        out["verts"] += m["verts"]
        out["uvs"] += m["uvs"]
        out["faces"] += [[i + n for i in f] for f in m["faces"]]
    return out


def body_uv(belly_front=-0.35, belly_y=(-9, 9)):
    """Main colour (top half of body.png) everywhere, belly colour (bottom half) on the front of the belly."""
    def f(v):
        front = v[2] < belly_front and belly_y[0] < v[1] < belly_y[1]
        return (0.5, 0.75) if front else (0.5, 0.25)
    return f


def head_uv(r):
    """Planar front projection: the face picture covers the front of the head; the back clips to skin colour."""
    def f(v):
        u, w = 0.5 + v[0] / (2.0 * r[0]) * 0.98, 0.5 - (v[1] + 0.06) / (2.0 * r[1]) * 0.98
        if v[2] > -0.15 * r[2]:
            # back of the head: push the point straight outward past the picture's edge (R&D 2026-12-19).
            # A triangle across the border then only samples the clear rim of the face picture: no crack line.
            dx, dy = u - 0.5, w - 0.5
            n = math.hypot(dx, dy) or 1.0
            return (0.5 + dx / n * 0.8, 0.5 + dy / n * 0.8)
        return (u, w)
    return f


def part(center, pivot, parent, mesh, texture, color=None):
    p = dict(center=list(center), pivot=list(pivot), parent=parent, texture=texture,
             verts=[list(v) for v in mesh["verts"]], normals=[], uvs=[list(u) for u in mesh["uvs"]], faces=mesh["faces"])
    if color is not None:
        p["color"] = list(color)
    return p


def accessory(name, part_name, mesh, tint):
    return dict(id=0, name=name, part=part_name, texture=None, tint=list(tint),
                verts=[list(v) for v in mesh["verts"]], normals=[], uvs=[list(u) for u in mesh["uvs"]],
                faces=mesh["faces"])


# ------------------------------------------------------------------ faces (1024x1024, transparent, drawn on the head front)

S = 1024


IRIS = (112, 70, 58)        # warm brown that shows in the lower half of the glossy eyes


def glossy_eye(im, cx, cy, w, h, ink=(38, 30, 36, 255)):
    """Big shiny eye (R&D 2026-12-19): dark outline, warm iris glow at the bottom, two big highlights + a sparkle."""
    box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse(box, fill=ink)
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - w * 0.34, cy - h * 0.02, cx + w * 0.34, cy + h * 0.42], fill=IRIS + (255,))
    glow = glow.filter(ImageFilter.GaussianBlur(w * 0.12))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse([b + (6 if i < 2 else -6) for i, b in enumerate(box)], fill=255)
    lay.alpha_composite(Image.composite(glow, Image.new("RGBA", im.size, (0, 0, 0, 0)), mask))
    d = ImageDraw.Draw(lay)
    d.ellipse([cx - w * 0.08, cy - h * 0.40, cx + w * 0.34, cy - h * 0.06], fill=(255, 255, 255, 255))
    d.ellipse([cx - w * 0.34, cy + h * 0.10, cx - w * 0.12, cy + h * 0.27], fill=(255, 255, 255, 235))
    d.ellipse([cx + w * 0.12, cy + h * 0.20, cx + w * 0.22, cy + h * 0.28], fill=(255, 255, 255, 200))
    im.alpha_composite(lay)


def _eye(d, cx, cy, kind, ink=(38, 30, 36, 255)):
    w, h = 128, 168
    if kind in ("open", "wide", "sus_l", "sus_r"):
        if kind == "wide":
            w, h = 146, 192
        glossy_eye(d._image, cx, cy, w, h, ink)
        if kind in ("sus_l", "sus_r"):                 # heavy lid
            d.rectangle([cx - w, cy - h, cx + w, cy - h * 0.1], fill=(0, 0, 0, 0))
            d.line([cx - w / 2 - 6, cy - h * 0.1, cx + w / 2 + 6, cy - h * 0.1], fill=ink, width=14)
    elif kind == "happy":                              # ^ arcs
        d.arc([cx - 46, cy - 30, cx + 46, cy + 50], 200, 340, fill=ink, width=26)
    elif kind == "closed":                             # sleeping / content: soft downward arc
        d.arc([cx - 50, cy - 44, cx + 50, cy + 20], 20, 160, fill=ink, width=24)
    elif kind == "x":
        d.line([cx - 32, cy - 32, cx + 32, cy + 32], fill=ink, width=18)
        d.line([cx - 32, cy + 32, cx + 32, cy - 32], fill=ink, width=18)
    elif kind == "heart":
        r = 30
        d.ellipse([cx - 2 * r, cy - r * 1.6, cx, cy + r * 0.4], fill=(236, 72, 112, 255))
        d.ellipse([cx, cy - r * 1.6, cx + 2 * r, cy + r * 0.4], fill=(236, 72, 112, 255))
        d.polygon([(cx - 2 * r + 3, cy - r * 0.3), (cx + 2 * r - 3, cy - r * 0.3), (cx, cy + r * 1.9)],
                  fill=(236, 72, 112, 255))
    elif kind == "spiral":
        for k in range(4):
            d.arc([cx - 12 - 12 * k, cy - 12 - 12 * k, cx + 12 + 12 * k, cy + 12 + 12 * k], 90 * k, 90 * k + 270,
                  fill=ink, width=10)
    elif kind == "dot":
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=ink)


def _mouth(d, kind, beak=False, ink=(38, 30, 36, 255)):
    cx, cy = S / 2, 650
    if beak:                                           # chick: an orange beak, open or closed
        op = kind in ("open", "big", "scream", "o")
        d.polygon([(cx - 50, cy - 30), (cx + 50, cy - 30), (cx, cy + (10 if op else 30))], fill=(255, 150, 40, 255))
        if op:
            d.polygon([(cx - 42, cy + 8), (cx + 42, cy + 8), (cx, cy + 62)], fill=(240, 120, 30, 255))
        return
    mouth_red = (196, 72, 86, 255)
    if kind == "smile":
        d.arc([cx - 46, cy - 44, cx + 46, cy + 26], 20, 160, fill=ink, width=14)
    elif kind == "big":
        d.chord([cx - 62, cy - 40, cx + 62, cy + 62], 0, 180, fill=mouth_red, outline=ink, width=10)
    elif kind == "o":
        d.ellipse([cx - 26, cy - 20, cx + 26, cy + 40], fill=mouth_red, outline=ink, width=10)
    elif kind == "scream":
        d.ellipse([cx - 44, cy - 30, cx + 44, cy + 70], fill=mouth_red, outline=ink, width=10)
    elif kind == "sad":
        d.arc([cx - 44, cy + 4, cx + 44, cy + 64], 200, 340, fill=ink, width=14)
    elif kind == "flat":
        d.line([cx - 34, cy + 10, cx + 34, cy + 10], fill=ink, width=14)
    elif kind == "wavy":
        d.line([(cx - 44, cy + 14), (cx - 22, cy), (cx, cy + 14), (cx + 22, cy), (cx + 44, cy + 14)], fill=ink,
               width=12, joint="curve")
    elif kind == "smirk":
        d.arc([cx - 30, cy - 30, cx + 60, cy + 26], 20, 120, fill=ink, width=14)
    elif kind == "open":
        d.chord([cx - 40, cy - 20, cx + 40, cy + 44], 0, 180, fill=mouth_red, outline=ink, width=10)


FACE_DEF = {   # expression: (left eye, right eye, mouth, extras)
    "neutral": ("open", "open", "smile", ()),
    "happy": ("open", "open", "big", ("blush",)),
    "joy": ("happy", "happy", "big", ("blush",)),
    "grin": ("happy", "happy", "smile", ("blush",)),
    "talk": ("open", "open", "open", ()),
    "sad": ("open", "open", "sad", ("brows_sad",)),
    "cry": ("closed", "closed", "sad", ("tears", "brows_sad")),
    "sob": ("closed", "closed", "scream", ("tears", "brows_sad")),
    "teary": ("open", "open", "wavy", ("tear", "brows_sad")),
    "shock": ("wide", "wide", "o", ()),
    "scream": ("wide", "wide", "scream", ()),
    "terror": ("wide", "wide", "wavy", ("brows_sad", "sweat")),
    "worried": ("open", "open", "wavy", ("brows_sad", "sweat")),
    "angry": ("open", "open", "flat", ("brows_angry",)),
    "furious": ("open", "open", "scream", ("brows_angry", "red")),
    "smug": ("closed", "closed", "smirk", ()),
    "sus": ("sus_l", "sus_r", "flat", ()),
    "love": ("heart", "heart", "big", ("blush",)),
    "blushing": ("closed", "closed", "smile", ("blush", "blush2")),
    "sleep": ("closed", "closed", "flat", ("zz",)),
    "dizzy": ("spiral", "spiral", "wavy", ()),
    "pain": ("x", "x", "wavy", ()),
    "evil": ("sus_l", "sus_r", "smirk", ("brows_angry",)),
    "blank": ("dot", "dot", "flat", ()),
    "confused": ("open", "dot", "wavy", ("brows_q",)),
}


def draw_face(expr, beak=False, ex=215, ey=455):
    le, re, mo, extra = FACE_DEF[expr]
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (38, 30, 36, 255)
    if True:                                         # every face gets soft cheeks; stronger when asked
        bl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bl)
        a = 150 if "blush2" in extra or "red" in extra else (110 if "blush" in extra else 62)
        for sx in (-1, 1):
            cx = S / 2 + sx * (ex + 50)
            bd.ellipse([cx - 80, 570, cx + 80, 650], fill=(255, 120, 150, a))
        im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im)
    _eye(d, S / 2 - ex, ey, le, ink)
    _eye(d, S / 2 + ex, ey, re, ink)
    if "brows_sad" in extra:
        d.line([S / 2 - ex - 50, ey - 70, S / 2 - ex + 40, ey - 100], fill=ink, width=14)
        d.line([S / 2 + ex + 50, ey - 70, S / 2 + ex - 40, ey - 100], fill=ink, width=14)
    if "brows_angry" in extra:
        d.line([S / 2 - ex - 50, ey - 110, S / 2 - ex + 50, ey - 74], fill=ink, width=16)
        d.line([S / 2 + ex + 50, ey - 110, S / 2 + ex - 50, ey - 74], fill=ink, width=16)
    if "brows_q" in extra:
        d.arc([S / 2 + ex - 50, ey - 130, S / 2 + ex + 50, ey - 70], 200, 340, fill=ink, width=14)
    if "tears" in extra or "tear" in extra:
        for sx in ((-1, 1) if "tears" in extra else (1,)):
            cx = S / 2 + sx * (ex + 10)
            d.ellipse([cx - 18, ey + 50, cx + 18, ey + 100], fill=(120, 190, 255, 255))
            if "tears" in extra:
                d.ellipse([cx - 14, ey + 110, cx + 14, ey + 150], fill=(120, 190, 255, 230))
    if "sweat" in extra:
        d.ellipse([S / 2 + ex + 70, ey - 90, S / 2 + ex + 100, ey - 40], fill=(120, 190, 255, 255))
    if "zz" in extra:
        d.text((S / 2 + ex + 40, ey - 200), "z", fill=ink, font_size=90)
        d.text((S / 2 + ex + 100, ey - 270), "Z", fill=ink, font_size=120)
    ml = Image.new("RGBA", (S, S), (0, 0, 0, 0))   # mouth drawn on its own layer, then 1.5x around its centre
    _mouth(ImageDraw.Draw(ml), mo, beak, ink)
    k = 1.5
    big = ml.resize((int(S * k), int(S * k)), Image.LANCZOS)
    ox, oy = int(S / 2 * k - S / 2), int(650 * k - 650)
    im.alpha_composite(big.crop((ox, oy, ox + S, oy + S)))
    k = 1.3                                          # the whole face a bit bigger on the head
    big = im.resize((int(S * k), int(S * k)), Image.LANCZOS)
    ox, oy = int(S / 2 * k - S / 2), int(540 * k - 540)
    return big.crop((ox, oy, ox + S, oy + S))


# ------------------------------------------------------------------ characters

def build(name, role, main, belly, legs=None, ears=None, extra=None, beak=False, head_r=(1.08, 0.98, 1.0)):
    legs = legs or main
    d = os.path.join(OUT, name)
    os.makedirs(os.path.join(d, "faces"), exist_ok=True)
    # body.png: top half main colour, bottom half belly colour, a small strip for the legs colour
    tex = Image.new("RGB", (64, 64))
    td = ImageDraw.Draw(tex)
    td.rectangle([0, 0, 63, 31], fill=tuple(int(c * 255) for c in hexrgb(main)))
    td.rectangle([0, 32, 63, 63], fill=tuple(int(c * 255) for c in hexrgb(belly)))
    tex.save(os.path.join(d, "body.png"))
    leg_tex = Image.new("RGB", (8, 8), tuple(int(c * 255) for c in hexrgb(legs)))
    leg_tex.save(os.path.join(d, "limb_legs.png"))
    # torso centre is 3 studs over the feet; the round body sits low (y -2.3 .. -0.5 in torso space)
    torso = ellipsoid((0, -1.35, 0), (0.98, 0.92, 0.84), nu=36, nv=24)
    head = ellipsoid((0, 0, 0), head_r, nu=40, nv=28, uv_fn=head_uv(head_r))
    def arm(sx):
        """Round stubby arm, tipped out at the bottom like a plush toy's (R&D 2026-12-19)."""
        m = ellipsoid((0, 0, 0), (0.3, 0.46, 0.31))
        a, py = math.radians(16) * sx, 0.43            # rotate around the shoulder (pivot is 0.43 above the centre)
        ca, sa = math.cos(a), math.sin(a)
        m["verts"] = [(x * ca - (y - py) * sa, x * sa + (y - py) * ca + py, z) for x, y, z in m["verts"]]
        return m
    leg = ellipsoid((0, 0, -0.06), (0.36, 0.42, 0.42))
    parts = {
        "Torso": part((0, 0, 0), (0, 0, 0), None, torso, "body.png"),
        "Head": part((0, 0.36, 0), (0, -0.45, 0), "Torso", head, "face.png", hexrgb(main)),
        "Left Arm": part((-1.02, -1.15, 0), (-0.82, -0.72, 0), "Torso", arm(-1), "body.png"),
        "Right Arm": part((1.02, -1.15, 0), (0.82, -0.72, 0), "Torso", arm(1), "body.png"),
        "Left Leg": part((-0.46, -2.58, 0), (-0.46, -2.2, 0), "Torso", leg, "limb_legs.png"),
        "Right Leg": part((0.46, -2.58, 0), (0.46, -2.2, 0), "Torso", leg, "limb_legs.png"),
    }
    accs = [
        # R&D 2026-12-19: a smooth oval belly patch (a second ball that just breaks through the front of the body)
        accessory("belly", "Torso", ellipsoid((0, -1.38, -0.3), (0.75, 0.7, 0.6), nu=36, nv=24), hexrgb(belly)),
    ]
    if ears == "bunny":
        for sx in (-1, 1):
            e = ellipsoid((sx * 0.42, 1.55, 0.1), (0.24, 0.85, 0.14))
            inner = ellipsoid((sx * 0.42, 1.5, -0.03), (0.13, 0.68, 0.06))
            accs.append(accessory("ear_%d" % sx, "Head", e, hexrgb(main)))
            accs.append(accessory("ear_in_%d" % sx, "Head", inner, hexrgb(belly)))
    elif ears == "bear":
        for sx in (-1, 1):
            accs.append(accessory("ear_%d" % sx, "Head", ellipsoid((sx * 0.78, 0.82, 0.05), (0.34, 0.32, 0.18)),
                                  hexrgb(main)))
            accs.append(accessory("ear_in_%d" % sx, "Head", ellipsoid((sx * 0.78, 0.8, -0.08), (0.18, 0.17, 0.08)),
                                  hexrgb(belly)))
        accs.append(accessory("snout", "Head", ellipsoid((0, -0.3, -0.86), (0.36, 0.26, 0.2)), hexrgb(belly)))
        accs.append(accessory("nose", "Head", ellipsoid((0, -0.2, -1.05), (0.13, 0.09, 0.07)), hexrgb("#4A2E22")))
    elif ears == "tuft":
        for k, (x, ang) in enumerate(((-0.12, -0.35), (0.0, 0.0), (0.14, 0.4))):
            m = ellipsoid((x + math.sin(ang) * 0.25, 1.12, 0.0), (0.08, 0.3, 0.08))
            accs.append(accessory("tuft_%d" % k, "Head", m, hexrgb(main)))
    if extra == "shell":
        shell = ellipsoid((0, -1.3, 0.55), (1.05, 0.95, 0.62))
        accs.append(accessory("shell", "Torso", shell, hexrgb("#4E9A53")))
        for k, (x, y) in enumerate(((0, -0.9), (-0.45, -1.45), (0.45, -1.45), (0, -1.85))):
            accs.append(accessory("spot_%d" % k, "Torso", ellipsoid((x, y, 1.12), (0.24, 0.2, 0.1)),
                                  hexrgb("#7CC26E")))
    if extra == "tail_bunny":
        accs.append(accessory("tail", "Torso", ellipsoid((0, -1.9, 0.86), (0.26, 0.26, 0.22)), (1, 1, 1)))
    if extra == "tail_bear":
        accs.append(accessory("tail", "Torso", ellipsoid((0, -1.95, 0.82), (0.18, 0.18, 0.16)), hexrgb(main)))
    if extra == "wings":
        for sx in (-1, 1):
            accs.append(accessory("wing_%d" % sx, "Torso", ellipsoid((sx * 0.98, -1.35, 0.15), (0.14, 0.5, 0.4)),
                                  hexrgb(main)))
    av = dict(name=name, rig="R6", height=1.0, style="kids", parts=parts, accessories=accs)
    json.dump(av, open(os.path.join(d, "avatar.json"), "w"))
    for e in EXPRESSIONS:
        draw_face(e, beak).save(os.path.join(d, "faces", e + ".png"))
    draw_face("neutral", beak).save(os.path.join(d, "face.png"))
    json.dump(dict(name=name, role=role, style="kids", height=1.0), open(os.path.join(SPECS, name + ".json"), "w"),
              indent=2)
    print("built", name, "-", role)


CAST = [
    dict(name="bibi", role="kids: pink bunny (curious, brave)", main="#F7B6C9", belly="#FFF1E6", ears="bunny",
         extra="tail_bunny"),
    dict(name="toto", role="kids: brown bear cub (gentle, always hungry)", main="#B9824F", belly="#F3D7B1", ears="bear",
         extra="tail_bear"),
    dict(name="sunny", role="kids: yellow chick (tiny, loud, cheerful)", main="#FFD84D", belly="#FFF3B8",
         legs="#FF9A3C", ears="tuft", extra="wings", beak=True),
    dict(name="moss", role="kids: green turtle (slow, wise, kind)", main="#93CF72", belly="#F1E7B8", extra="shell"),
]

if __name__ == "__main__":
    for c in CAST:
        build(**c)
