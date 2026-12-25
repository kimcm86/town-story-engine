"""Fast grey video and storyboard sheet (professional order, steps 1, 2, 4 and 5; CEO approved 2026-12-22).

    python3 make_video.py grey <clip> [--beats a-b] [--size 360x640] [--engine workbench|eevee] [--redo]
    python3 make_video.py board <clip> [--size 360x640]

grey:  the REAL bake of every beat, drawn by Blender Workbench (flat friend colours on a pale set, soft shadow under
       the feet, no textures, light, look or grade), 24 pictures a second, with the voice and the word captions.
       For judging story, timing, staging and motion only. Burned in at the top: beat, shot name, time.
       -> <clip>/grey.mp4 (or grey_a-b.mp4), sheets <clip>/grey/sheet_*.jpg (4 pictures a second).
       A beat whose bake did not change is not drawn again, so a fix costs only the beats it touches.
board: one picture per shot (40 % into the shot, or the shot's "board_at" seconds) on one sheet, with the spoken
       words, the shot size / camera move ("ko") and the reason ("why") under each -> <clip>/board.jpg

One Blender at a time: set BLENDER_LOCK to a lock file to queue behind other Blender jobs (flock).
"""
import glob
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
for p_ in ("core", "moves", "camera", "tools"):
    sys.path.insert(0, os.path.join(B, p_))
import anim  # noqa: E402

FONTS = ["/usr/share/fonts/truetype/nanum/NanumGothic.ttf", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
         "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", "C:/Windows/Fonts/malgun.ttf",
         "/System/Library/Fonts/AppleSDGothicNeo.ttc", os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf")]


def font(px):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


def _story(clip):
    spec = importlib.util.spec_from_file_location("story", os.path.join(clip, "story.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _blender():
    sys.path.insert(0, ROOT)
    import settings
    return [settings.blender_exe()]


class _Lock:
    """One Blender at a time on a shared computer: BLENDER_LOCK=<file> (the same file other jobs flock on)."""

    def __enter__(self):
        self.f = None
        if os.environ.get("BLENDER_LOCK"):
            import fcntl
            self.f = open(os.environ["BLENDER_LOCK"], "a")
            fcntl.flock(self.f, fcntl.LOCK_EX)
        return self

    def __exit__(self, *a):
        if self.f:
            self.f.close()


def _groups(items, frames_of_item, most=560):
    """Short pieces: a few beats (at most ~560 pictures, about 4 minutes) per turn at the lock."""
    out, cur, n = [], [], 0
    for it in items:
        if cur and n + frames_of_item(it) > most:
            out.append(cur)
            cur, n = [], 0
        cur.append(it)
        n += frames_of_item(it)
    return out + ([cur] if cur else [])


def _bake(story, i, out):
    """Bake beat i -> out/bake.json; returns (data, changed)."""
    os.environ["SEG"] = str(i)
    data = story.build(i).bake(story.FPS)
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "bake_new.json")
    anim.save(data, tmp)
    h = hashlib.md5(open(tmp, "rb").read()).hexdigest()
    hp = os.path.join(out, "bake.md5")
    same = os.path.exists(hp) and open(hp).read() == h
    os.replace(tmp, os.path.join(out, "bake.json"))
    return data, h, same


def _draw(out, res, engine, extra):
    cmd = _blender() + ["-b", "--python", os.path.join(B, "render", "blender_render.py"), "--",
                        os.path.join(out, "bake.json"), os.path.join(out, "frames"), "--res", res, "--samples", "1",
                        "--blur", "0", "--dof", "-1", "--grey", engine] + extra
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    if "RENDERED" not in r.stdout and "--pick" not in extra:
        print(r.stdout[-3000:], r.stderr[-2000:])
        sys.exit("grey render failed")
    sec = None
    for ln in r.stdout.splitlines():
        if ln.startswith("RENDER_SECONDS"):
            sec = float(ln.split()[1])
    return sec, time.time() - t0


def shots_of(plan_beat, story, i, data):
    """[(name, ko, why, first frame, last frame + 1, board frame)] for the cuts of beat i (bake 'cut' numbers)."""
    cuts, prev = [], None
    for k, fr in enumerate(data["frames"]):
        if fr.get("cut") != prev:
            cuts.append(k)
            prev = fr.get("cut")
    sh = sorted(plan_beat.get("shots", []), key=lambda s: 0 if s is None else 0)   # plan order = time order
    out = []
    for n, k0 in enumerate(cuts):
        k1 = cuts[n + 1] if n + 1 < len(cuts) else len(data["frames"])
        s = sh[n] if n < len(sh) else {}
        bf = k0 + int((k1 - k0) * 0.4)
        if "board_at" in s:
            bf = min(k1 - 1, k0 + int(round(s["board_at"] * story.FPS)))
        out.append((s.get("name", "b%02d.%d" % (i, n + 1)), s.get("ko", ""), s.get("why", ""), k0, k1, bf))
    return out


def _label(im, text, f):
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    d.rectangle([0, 0, w + 8, f.size + 6], fill=(0, 0, 0))
    d.text((4, 2), text, font=f, fill=(255, 235, 120))


def _caption(im, text, f):
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    x, y = (im.width - w) / 2, im.height * 0.80
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1)):
        d.text((x + dx, y + dy), text, font=f, fill=(0, 0, 0))
    d.text((x, y), text, font=f, fill=(255, 255, 255))


def grey(clip, beats=None, size="360x640", engine="workbench", redo=False):
    clip = os.path.abspath(clip)
    story = _story(clip)
    FPS = story.FPS
    plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
    n = len(story.SEGMENTS)
    a, b = (0, n - 1) if not beats else [int(v) for v in (beats.split("-") + [beats])[:2]]
    gdir = os.path.join(clip, "grey")
    tm = json.load(open(os.path.join(clip, "timings.json")))
    cp = os.path.join(clip, "captions.json")                 # the words as really spoken, when they differ from the
    if os.path.exists(cp):                                   # staging times (as story_render.py does)
        tm = dict(tm, **{k: v for k, v in json.load(open(cp, encoding="utf8")).items() if k in ("words", "times")})
    W, H = [int(v) for v in size.split("x")]
    f_lab, f_cap = font(max(11, H // 46)), font(max(16, H // 22))
    out_frames = os.path.join(gdir, "frames")
    os.makedirs(out_frames, exist_ok=True)
    for f in glob.glob(os.path.join(out_frames, "*.png")):
        os.remove(f)
    drawn = secs = 0.0
    first = None
    baked, todo = {}, []
    for i in range(a, b + 1):
        seg = os.path.join(gdir, "segs", "%02d" % i)
        data, h, same = _bake(story, i, seg)
        f0, f1 = story.frames_of(story.SEGMENTS[i][1], story.SEGMENTS[i][2])
        have = sorted(glob.glob(os.path.join(seg, "frames", "*.png")))
        tag = "%s %s %s" % (h, size, engine)
        dp = os.path.join(seg, "done")
        if redo or len(have) != f1 - f0 or not os.path.exists(dp) or open(dp).read() != tag:
            todo.append(i)
        baked[i] = (seg, data, tag, f0, f1)
    for grp in _groups(todo, lambda i: baked[i][4] - baked[i][3]):
        with _Lock():
            for i in grp:
                seg, data, tag, f0, f1 = baked[i]
                for f in glob.glob(os.path.join(seg, "frames", "*.png")):
                    os.remove(f)
                sec, wall = _draw(seg, size, engine, [])
                open(os.path.join(seg, "bake.md5"), "w").write(tag.split()[0])
                open(os.path.join(seg, "done"), "w").write(tag)
                nfr = len(glob.glob(os.path.join(seg, "frames", "*.png")))
                drawn += nfr
                secs += sec or wall
                print("beat %2d drawn: %d frames, %.2f s per frame (Blender start + set: %.0f s)"
                      % (i, nfr, (sec or wall) / max(1, nfr), wall - (sec or wall)), flush=True)
    for i in range(a, b + 1):
        seg, data, tag, f0, f1 = baked[i]
        have = sorted(glob.glob(os.path.join(seg, "frames", "*.png")))
        sh = shots_of(plan["beats"][i], story, i, data)
        for k, src in enumerate(have[: f1 - f0]):
            t = (f0 + k) / FPS
            im = Image.open(src).convert("RGB")
            name = next((s[0] for s in sh if s[3] <= k < s[4]), "")
            _label(im, "B%02d %s %05.2fs" % (i, name, t), f_lab)
            word = next((w for w, (w0, _w1), nx in zip(tm["words"], tm["times"], tm["times"][1:] + [[tm["duration"], 0]])
                         if w0 <= t + 1e-6 < nx[0]), None)
            if word:
                _caption(im, word.strip('".,!?;:').lower(), f_cap)
            if first is None:
                first = f0
            im.save(os.path.join(out_frames, "%05d.png" % (f0 + k - first + 1)))
    if drawn:
        print("GREY SPEED: %.2f s per frame at %s (%s), %d frames drawn" % (secs / drawn, size, engine, int(drawn)))
    files = sorted(glob.glob(os.path.join(out_frames, "*.png")))
    # sheets: 4 pictures a second, 8 across, for looking at the motion as consecutive frames
    for f in glob.glob(os.path.join(gdir, "sheet_*.jpg")):
        os.remove(f)
    step, cols, tw = max(1, FPS // (8 if os.environ.get("GREY_DENSE") else 4)), 8, 180
    th = tw * H // W
    pick = files[::step]
    for s in range(0, len(pick), cols * 4):
        chunk = pick[s:s + cols * 4]
        sheet = Image.new("RGB", (cols * tw, ((len(chunk) + cols - 1) // cols) * th), (20, 20, 20))
        for k, f in enumerate(chunk):
            sheet.paste(Image.open(f).resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
        sheet.save(os.path.join(gdir, "sheet_%02d.jpg" % (s // (cols * 4) + 1)), quality=85)
    t_first = first / FPS
    out = os.path.join(clip, "grey.mp4" if not beats else "grey_%s.mp4" % beats)
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(out_frames, "%05d.png")]
    vo = os.path.join(clip, "audio", "vo.wav")
    if os.path.exists(vo):
        cmd += ["-ss", "%.3f" % t_first, "-i", vo, "-c:a", "aac", "-b:a", "128k"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-t", "%.3f" % (len(files) / FPS), out]
    subprocess.run(cmd, check=True)
    print("grey video ->", out, "(%d frames, sheets in %s)" % (len(files), gdir))
    return out


def _wrap(d, text, f, width):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=f) > width and cur:
            cut = cur.rfind(" ")
            if ch != " " and cut > len(cur) * 0.5:
                lines.append(cur[:cut])
                cur = cur[cut + 1:] + ch
            else:
                lines.append(cur)
                cur = ch.lstrip()
        else:
            cur += ch
    return lines + ([cur] if cur else [])


def board(clip, size="360x640", engine="workbench"):
    clip = os.path.abspath(clip)
    story = _story(clip)
    FPS = story.FPS
    plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
    tm = json.load(open(os.path.join(clip, "timings.json")))
    gdir = os.path.join(clip, "grey")
    cells = []
    for i in range(len(story.SEGMENTS)):
        seg = os.path.join(gdir, "segs", "%02d" % i)
        data, h, same = _bake(story, i, seg)
        open(os.path.join(seg, "bake.md5"), "w").write(h) if not os.path.exists(os.path.join(seg, "bake.md5")) else None
        sh = shots_of(plan["beats"][i], story, i, data)
        full = same and os.path.exists(os.path.join(seg, "done")) and open(os.path.join(seg, "done")).read().startswith(h)
        bdir = os.path.join(seg, "frames" if full else "board")
        need = [s[5] + 1 for s in sh if not os.path.exists(os.path.join(bdir, "%04d.png" % (s[5] + 1)))]
        if need or (not full and not same):
            if not full:
                for f in glob.glob(os.path.join(seg, "board", "*.png")) if not same else []:
                    os.remove(f)
                need = [s[5] + 1 for s in sh if not os.path.exists(os.path.join(bdir, "%04d.png" % (s[5] + 1)))]
                cmd = _blender() + ["-b", "--python", os.path.join(B, "render", "blender_render.py"), "--",
                                    os.path.join(seg, "bake.json"), bdir, "--res", size, "--samples", "1", "--blur", "0",
                                    "--dof", "-1", "--grey", engine, "--pick", ",".join(str(v) for v in need)]
                with _Lock():
                    subprocess.run(cmd, capture_output=True, text=True)
                print("beat %2d: %d board picture(s)" % (i, len(need)), flush=True)
        f0 = story.frames_of(story.SEGMENTS[i][1], story.SEGMENTS[i][2])[0]
        for name, ko, why, k0, k1, bf in sh:
            t0, t1 = (f0 + k0) / FPS, (f0 + k1) / FPS
            said = " ".join(w for w, (w0, _w1) in zip(tm["words"], tm["times"]) if t0 - 0.12 <= w0 < t1 - 0.12)
            if cells and cells[-1][1] == name:       # a shot that carries on over the beat ("cont": true): one cell
                c = cells[-1]
                cells[-1] = (c[0], name, c[2], t1, (c[4] + " " + said).strip(), c[5], c[6])
                continue
            cells.append((os.path.join(bdir, "%04d.png" % (bf + 1)), name, t0, t1, said, ko, why))
    cols, cw, pad = 4, 270, 10
    ph = cw * int(size.split("x")[1]) // int(size.split("x")[0])
    f1_, f2_, f3_ = font(17), font(15), font(14)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    blocks = []
    for path, name, t0, t1, said, ko, why in cells:
        lines = [(f1_, (20, 20, 20), "%s  %.1f-%.1f초 (%.1f초)" % (name, t0, t1, t1 - t0))]
        lines += [(f2_, (30, 60, 160), ln) for ln in _wrap(tmp, said or "(말 없음)", f2_, cw)]
        lines += [(f3_, (150, 60, 20), ln) for ln in _wrap(tmp, "카메라: " + ko, f3_, cw)]
        lines += [(f3_, (40, 40, 40), ln) for ln in _wrap(tmp, why, f3_, cw)]
        blocks.append((path, lines))
    rows = [blocks[k:k + cols] for k in range(0, len(blocks), cols)]
    heights = [ph + 8 + max(sum(f.size + 4 for f, _c, _t in ln) for _p, ln in row) + 14 for row in rows]
    title = plan.get("title", os.path.basename(clip))
    sheet = Image.new("RGB", (cols * (cw + pad) + pad, sum(heights) + 50), (250, 248, 240))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 10), "%s · 콘티 (%d컷, %.1f초)" % (title, len(cells), tm["duration"]), font=font(24), fill=(20, 20, 20))
    y = 50
    for row, hh in zip(rows, heights):
        for k, (path, lines) in enumerate(row):
            x = pad + k * (cw + pad)
            if os.path.exists(path):
                sheet.paste(Image.open(path).convert("RGB").resize((cw, ph)), (x, y))
            else:
                d.rectangle([x, y, x + cw, y + ph], outline=(200, 0, 0))
            yy = y + ph + 6
            for f, col, txt in lines:
                d.text((x, yy), txt, font=f, fill=col)
                yy += f.size + 4
        y += hh
    out = os.path.join(clip, "board.jpg")
    sheet.save(out, quality=88)
    print("storyboard ->", out, sheet.size)
    return out
