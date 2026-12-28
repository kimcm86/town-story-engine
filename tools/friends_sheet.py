"""Writes the Korean names on the pictures of bounce/scenes/all_friends.py:

    KIDS_AVATARS=<dir> python3 tools/friends_sheet.py group <bake.json> <picture> <out.jpg>
    KIDS_AVATARS=<dir> python3 tools/friends_sheet.py faces <frames dir> <out stem>          3 sheets of 5"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "bounce", "core"), os.path.join(ROOT, "bounce", "scenes")]
import all_friends as A  # noqa: E402
import heights as HT  # noqa: E402

KO = dict(sori=("소리", "토끼"), pado=("파도", "개구리"), duru=("두루", "거북이"), lolo=("로로", "우파루파"), tali=("탈리", "기린"), somi=("소미", "양"),
          miso=("미소", "고양이"), pipo=("피포", "병아리"), tori=("토리", "고슴도치"), nubi=("누비", "강아지"), mellow=("멜로우", "카피바라"),
          moko=("모코", "아기 공룡"), tavi=("타비", "여우"), wobi=("워비", "부엉이"), bomi=("보미", "코끼리"))
FONT = os.environ.get("KO_FONT", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")          # has every Korean letter


UP = dict(tavi=10, tali=34, sori=36, bomi=2, moko=24, somi=26, miso=16, mellow=6, wobi=4, lolo=4)      # pixels at 1920: ears, horns, crest, bow stay free
SIDE = dict(somi=62, miso=-62)                              # and the cheeks of the one behind


def pill(im, cx, bottom, n, size):
    """name dark, animal softer, on a small white plate; bottom middle at (cx, bottom)"""
    k = 3                                                   # drawn large, then made small: smooth edges
    f = ImageFont.truetype(FONT, size * k)
    a, b = KO[n]
    wa, wb, gap, px, py = f.getlength(a), f.getlength(b), size * k * 0.35, size * k * 0.5, size * k * 0.22
    w, h = int(wa + gap + wb + 2 * px), int(size * k * 1.15 + 2 * py)
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255, 255, 255, 236))
    d.text((px, h / 2), a, font=f, fill=(35, 35, 45), anchor="lm", stroke_width=k, stroke_fill=(35, 35, 45))
    d.text((px + wa + gap, h / 2), b, font=f, fill=(95, 95, 110), anchor="lm")
    p = p.resize((w // k, h // k), Image.LANCZOS)
    im.paste(p, (int(cx - p.width / 2), int(bottom - p.height)), p)


def project(c, q, W, H):
    sub = lambda a, b: [x - y for x, y in zip(a, b)]              # noqa: E731
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))           # noqa: E731
    f = sub(c["target"], c["pos"])
    f = [v / math.sqrt(dot(f, f)) for v in f]
    r = [f[1], -f[0], 0.0]
    r = [v / math.hypot(*r[:2]) for v in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = sub(q, c["pos"])
    k = H / 2 / math.tan(math.radians(c["fov"]) / 2) / dot(d, f)
    return W / 2 + dot(d, r) * k, H / 2 - dot(d, u) * k


if sys.argv[1] == "group":
    cam = json.load(open(sys.argv[2]))["frames"][0]["cam"]
    im = Image.open(sys.argv[3]).convert("RGB")
    for y, dx, row in A.ROWS:
        for i, n in enumerate(row):
            front = y == A.ROWS[-1][0]                       # front row: under the feet; the others: over the head
            x, v = project(cam, ((i - 2) * A.W + dx, y, 0.0 if front else HT.head_box(n, HT.size_of(n))[1][2]), *im.size)
            pill(im, x + SIDE.get(n, 0), v + 62 if front else v - 8 - UP[n], n, 23)
    im.save(sys.argv[4], quality=92)
else:
    T, G = 800, 12
    for s in range(3):
        W = Image.new("RGB", (3 * T + 4 * G, 2 * T + 3 * G), "white")
        for k, n in enumerate(A.FACES[s * 5:s * 5 + 5]):
            f = Image.open(os.path.join(sys.argv[2], "%04d.png" % (s * 5 + k + 1))).convert("RGB")
            pill(f, T // 2, T - 22, n, 44)
            x = G + (k % 3) * (T + G) + ((T + G) // 2 if k > 2 else 0)
            W.paste(f, (x, G + (k // 3) * (T + G)))
        W.resize((W.width * 3 // 4, W.height * 3 // 4), Image.LANCZOS).save("%s-%d.jpg" % (sys.argv[3], s + 1), quality=91)
