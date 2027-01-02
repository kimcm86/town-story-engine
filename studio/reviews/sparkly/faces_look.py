"""Film 6: a face for every line. Small colour pictures of each line before, during and after the words, old plan beside new.
  python3 studio/reviews/sparkly/faces_look.py draw <plan.json> <folder> [lines]     the pictures (360x640, 6 samples; in short holds of the shared lock)
  python3 studio/reviews/sparkly/faces_look.py sheets <old folder> <new folder> <sheet stem>   contact sheets, and one at phone size
Never writes into the clip's segs folder."""
import fcntl
import os
import shutil
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont
W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
os.environ.setdefault("KIDS_AVATARS", os.path.join(W, "assets", "avatars_film6"))
SC = os.environ.get("STUDIO_SCRATCH", "/tmp/claude-0/s/391583893702/scratchpad")
CLIP = os.path.join(W, "bounce", "clips", "sparkly_footprints")
NUMS = [n for n in range(1, 27) if n != 21]
# line: (who, words, [(shot, second of the film, moment)])
LINES = {
    2: ("Tavi", "Ooh! Sparkly footprints!", [(1, 2.15, "before"), (1, 2.34, "Ooh!"), (1, 2.98, "Sparkly"), (1, 3.80, "after")]),
    3: ("Tavi", "Moko! Lolo! Look!", [(2, 3.95, "before"), (2, 4.30, "Moko!"), (2, 5.76, "Look!"), (2, 5.98, "after")]),
    4: ("Moko", "Me? Haha!", [(3, 6.80, "before"), (3, 7.30, "Me?"), (3, 8.20, "turn"), (3, 8.56, "Haha!"), (3, 8.78, "after")]),
    5: ("Lolo", "(Mine has no) toes.", [(5, 11.12, "before"), (5, 11.44, "toes"), (5, 11.88, "after")]),
    6: ("Tavi", "Three toes... who is it?", [(6, 11.97, "before"), (6, 12.42, "toes"), (6, 13.20, "who"), (6, 13.46, "after")]),
    7: ("Tavi", "I found it!", [(8, 14.43, "before"), (8, 14.62, "I"), (8, 15.05, "found"), (8, 15.62, "after")]),
    8: ("Moko", "Tavi... that's your foot.", [(9, 15.85, "before"), (9, 16.30, "Tavi"), (9, 17.38, "foot"), (9, 17.74, "after")]),
    9: ("Tavi", "Oh. This way!", [(10, 17.90, "before"), (10, 18.24, "Oh."), (10, 18.52, "turn"), (10, 18.95, "way!"), (10, 19.45, "after")]),
    10: ("Tavi", "Where did it go?", [(11, 20.25, "before"), (11, 20.56, "Where"), (11, 21.05, "go"), (11, 21.34, "after")]),
    11: ("Lolo", "Maybe... up?", [(12, 21.72, "before"), (12, 22.15, "Maybe"), (12, 22.98, "up?"), (12, 23.26, "after")]),
    12: ("Wobi", "Oh dear! Don't look!", [(13, 24.20, "Oh"), (13, 24.55, "dear!"), (13, 24.95, "turn"), (13, 25.70, "look!")]),
    13: ("Tavi", "Wobi! It's you!", [(14, 25.94, "before"), (14, 26.20, "Wobi!"), (14, 26.80, "you!"), (14, 27.30, "after")]),
    14: ("Moko", "The bag has a hole!", [(15, 27.52, "The"), (15, 27.85, "bag"), (15, 28.70, "hole!"), (15, 29.40, "after")]),
    15: ("Wobi", "Ah. That's why.", [(16, 29.72, "before"), (16, 30.05, "Ah."), (16, 30.85, "why"), (16, 31.12, "after")]),
    16: ("Wobi", "The tree was a surprise...", [(17, 31.35, "before"), (17, 31.90, "tree"), (17, 32.75, "surprise"), (17, 33.45, "after")]),
    17: ("Lolo", "I am VERY surprised.", [(18, 33.56, "before"), (18, 33.90, "am"), (18, 34.20, "VERY"), (18, 34.75, "surprised"), (18, 35.18, "after")]),
    18: ("Tavi", "Can we help?", [(19, 35.27, "before"), (19, 35.55, "we"), (19, 35.78, "help?"), (19, 36.10, "after")]),
    20: ("Moko", "Wobi! Light it up!", [(22, 39.00, "before"), (22, 39.60, "Wobi!"), (22, 40.85, "up!"), (22, 41.20, "after")]),
    22: ("Tavi", "A flower? Where?", [(24, 44.10, "hears"), (24, 44.90, "flower?"), (25, 45.12, "before"), (25, 45.60, "Where?"), (25, 46.10, "after")]),
    23: ("Wobi", "You made it prettier!", [(26, 46.22, "before"), (26, 46.52, "made"), (26, 47.05, "prettier"), (26, 47.45, "after"), (26, 48.35, "end")]),
}

# middle of the speaker's head and half the cut, as parts of the picture's width and height
CROP = {1: (0.42, 0.16, 0.42), 2: (0.55, 0.55, 0.20), 3: (0.45, 0.56, 0.45), 5: (0.50, 0.58, 0.34), 6: (0.50, 0.15, 0.24), 8: (0.48, 0.42, 0.30), 9: (0.50, 0.57, 0.50), 10: (0.40, 0.50, 0.28), 11: (0.53, 0.50, 0.15),
        12: (0.50, 0.58, 0.34), 13: (0.58, 0.35, 0.32), 14: (0.50, 0.66, 0.17), 15: (0.50, 0.50, 0.50), 16: (0.50, 0.50, 0.32), 17: (0.50, 0.55, 0.34), 18: (0.50, 0.60, 0.50), 19: (0.50, 0.55, 0.45),
        22: (0.50, 0.60, 0.50), 24: (0.16, 0.56, 0.12), 25: (0.50, 0.50, 0.28), 26: (0.50, 0.55, 0.48)}


def draw(plan, out, lines):
    import anim
    import plan_story
    clip = os.path.join(out, "clip")                          # the clip's own files as links, with the wanted plan
    os.makedirs(clip, exist_ok=True)
    for q in os.listdir(CLIP):
        if q not in ("plan.json", "segs", "grey") and not os.path.lexists(os.path.join(clip, q)):
            os.symlink(os.path.join(CLIP, q), os.path.join(clip, q))
    shutil.copy(plan, os.path.join(clip, "plan.json"))
    P = plan_story.Plan(clip)
    T = plan_story.load(CLIP)[1]
    want = {}
    for ln in lines:
        for n, t, _ in LINES[ln][2]:
            want.setdefault(n, set()).add(int((t - T[NUMS.index(n)][1]) * 24 + 0.5) + 1)
    todo = []
    for n, fr in want.items():
        data = plan_story.build_beat(P, NUMS.index(n)).bake(24)
        o = os.path.join(out, "S%02d" % n)
        os.makedirs(o, exist_ok=True)
        fr = sorted(min(len(data["frames"]), max(1, f)) for f in fr)
        for f in fr:
            if os.path.exists("%s/%04d.png" % (o, f)):
                os.remove("%s/%04d.png" % (o, f))
        anim.save(data, o + "/bake.json")
        todo.append((n, o, fr))
    while todo:
        with open(os.path.join(SC, "asset_blender.lock"), "a") as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            t0 = time.time()
            while todo and time.time() - t0 < 200:
                n, o, fr = todo.pop(0)
                t1 = time.time()
                r = subprocess.run(["timeout", "480", "nice", "-n", "10", "blender", "-b", "--python-exit-code", "3", "--python", os.path.join(W, "bounce/render/blender_render.py"), "--", o + "/bake.json", o,
                                    "--res", "360x640", "--samples", "6", "--blur", "0", "--dof", "0", "--quality", "preview", "--pick", ",".join(map(str, fr))], capture_output=True, text=True)
                open(o + "/log.txt", "w").write(r.stdout + r.stderr)
                print("S%02d %d pictures %.0f s exit %d" % (n, len(fr), time.time() - t1, r.returncode), flush=True)
        time.sleep(3)


def sheets(old, new, stem):
    import plan_story
    T = plan_story.load(CLIP)[1]
    ft = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)      # noqa: E731
    get = lambda d, n, t: os.path.join(d, "S%02d" % n, "%04d.png" % max(1, int((t - T[NUMS.index(n)][1]) * 24 + 0.5) + 1))      # noqa: E731

    def sheet(lines, name, w, per):
        h = w * 16 // 9
        rows = [lines[i:i + per] for i in range(0, len(lines), per)]
        im = Image.new("RGB", (5 * (w + 4) * per + 10 * per, len(rows) * (2 * h + 48)), "white")
        D = ImageDraw.Draw(im)
        for j, row in enumerate(rows):
            for c, ln in enumerate(row):
                who, words, ms = LINES[ln]
                x0, y0 = c * (5 * (w + 4) + 10), j * (2 * h + 48)
                D.text((x0 + 2, y0 + 1), "%d %s: %s" % (ln, who, words), fill=(0, 0, 0), font=ft(13))
                for i, (n, t, what) in enumerate(ms):
                    for k, d in enumerate((old, new)):
                        p = get(d, n, t)
                        if os.path.exists(p):
                            im.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (x0 + i * (w + 4), y0 + 32 + k * (h + 4)))
                    D.text((x0 + i * (w + 4) + 2, y0 + 17), "S%d %s" % (n, what), fill=(160, 0, 0), font=ft(11))
        im.save("%s%s.jpg" % (stem, name), quality=84)

    def near(lines, name):                                     # the heads only, cut out of the same pictures
        w = 190
        rows = [(ln, [x for x in LINES[ln][2]]) for ln in lines]
        im = Image.new("RGB", (2 * (5 * (w + 3) + 12), -(-len(rows) // 2) * (2 * w + 42)), "white")
        D = ImageDraw.Draw(im)
        for q, (ln, ms) in enumerate(rows):
            x0, y0 = q % 2 * (5 * (w + 3) + 12), q // 2 * (2 * w + 42)
            D.text((x0 + 2, y0 + 1), "%d %s: %s" % (ln, LINES[ln][0], LINES[ln][1]), fill=(0, 0, 0), font=ft(13))
            for i, (n, t, what) in enumerate(ms):
                for k, d in enumerate((old, new)):
                    p = get(d, n, t)
                    if os.path.exists(p):
                        x, y, r_ = CROP[n]
                        c = Image.open(p).convert("RGB")
                        im.paste(c.crop((int(360 * (x - r_)), int(640 * y - 360 * r_), int(360 * (x + r_)), int(640 * y + 360 * r_))).resize((w, w), Image.LANCZOS), (x0 + i * (w + 3), y0 + 32 + k * (w + 3)))
                D.text((x0 + i * (w + 3) + 2, y0 + 17), "S%d %s" % (n, what), fill=(160, 0, 0), font=ft(11))
        im.save("%s%s.jpg" % (stem, name), quality=86)
    ls = list(LINES)
    for q in range(0, len(ls), 4):
        sheet(ls[q:q + 4], "%d-lines-%d-%d" % (q // 4 + 1, ls[q], ls[min(len(ls), q + 4) - 1]), 250, 2)
    sheet(ls, "6-phone-size", 120, 4)
    near(ls[:10], "7-heads-2-11")
    near(ls[10:], "8-heads-12-23")


if __name__ == "__main__":
    if sys.argv[1] == "draw":
        draw(sys.argv[2], sys.argv[3], [int(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else list(LINES))
    else:
        sheets(*sys.argv[2:5])
