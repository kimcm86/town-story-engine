#!/usr/bin/env python3
"""Objective evidence for a video review (the reviewer still has to LOOK at the sheets; this gives no verdict).

    python tools/vp_review.py VIDEO [--moments 0.3,1.9] [--words timings.json] [--out DIR]

Writes to DIR (default: <temp>/vp_review/<video name>):
    overview_3fps.jpg      the whole film, 3 pictures a second
    phone.jpg              one picture a second at 180x320 (pixel for pixel: do not enlarge)
    full_<sec>.jpg         EVERY frame, 1 s around each chosen moment and each cut (all frames if the film is <= 8 s)
    report.md, report.json numbers
Needs ffmpeg, numpy, Pillow. Limits are printed in the report: sounds are onsets in a finished mix, so a footstep
cannot be told from a drum. Give a stem (a file with only the effects) to check footsteps.
"""
import argparse, json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SR = 16000
AW, AH = 90, 160                                      # analysis picture


def run(cmd):
    return subprocess.run(cmd, capture_output=True)


def probe(v):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", v])
    if r.returncode:
        sys.exit("cannot read %s: %s" % (v, r.stderr.decode()[:200]))
    d = json.loads(r.stdout)
    vs = [s for s in d["streams"] if s["codec_type"] == "video"]
    if not vs:
        sys.exit("no picture stream in " + v)
    a, b = vs[0]["avg_frame_rate"].split("/")
    return dict(w=vs[0]["width"], h=vs[0]["height"], fps=float(a) / float(b),
                dur=float(d["format"]["duration"]), audio=any(s["codec_type"] == "audio" for s in d["streams"]))


def frames(v, w, h, t0=None, n=None, vf=""):
    """RGB frames as an array (n, h, w, 3). t0: seek first."""
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", "%.4f" % t0] if t0 else []) + ["-i", v, "-vf", vf + "scale=%d:%d" % (w, h)]
    cmd += (["-frames:v", str(n)] if n else []) + ["-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    raw = run(cmd).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def sheet(pics, labels, cols, path):
    f = ImageFont.load_default()
    h, w = pics[0].shape[:2]
    rows = -(-len(pics) // cols)
    im = Image.new("RGB", (cols * (w + 2), rows * (h + 14)), "white")
    d = ImageDraw.Draw(im)
    for i, (p, l) in enumerate(zip(pics, labels)):
        x, y = (i % cols) * (w + 2), (i // cols) * (h + 14)
        im.paste(Image.fromarray(p), (x, y + 12))
        d.text((x + 2, y), l, fill="red", font=f)
    im.save(path, quality=88)


def spans(mask, fps, least):
    out, s = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and s is None:
            s = i
        if not m and s is not None:
            if (i - s) / fps >= least:
                out.append([round(s / fps, 2), round(i / fps, 2)])
            s = None
    return out


def picture(v, info):
    a = frames(v, AW, AH).astype(np.float32)
    fps = info["fps"]
    d = np.abs(np.diff(a, axis=0)).mean(3)            # (n-1, h, w)
    move, area = d.mean((1, 2)), (d > 6).mean((1, 2))
    cuts = []
    for i in range(len(move)):
        near = np.r_[move[max(0, i - 4):i], move[i + 1:i + 5]]
        if len(near) and move[i] > 10 and move[i] > 1.6 * near.max():
            cuts.append(i + 1)
    edges = [0] + cuts + [len(a)]
    dup = move < 0.15
    # drawn "on twos": repeated pictures between moving ones
    twos = int(sum(dup[i] and not dup[i - 1] and not dup[i + 1] for i in range(1, len(dup) - 1)))
    mx, mn = a.max(3), a.min(3)
    lum = a @ np.array([.2126, .7152, .0722], np.float32)
    white = ((mn > 242)).mean((1, 2))                 # nearly pure white: no detail left
    dark = (mx < 40).mean((1, 2))
    return dict(frames=len(a), cuts_s=[round(c / fps, 3) for c in cuts], cut_frames=cuts,
                shots_s=[round((y - x) / fps, 2) for x, y in zip(edges, edges[1:])],
                frozen_spans=spans(dup, fps, 0.12), repeated_single_frames=twos,
                nearly_still_spans=spans(area < 0.01, fps, 0.4),
                brightness=round(float(lum.mean() / 255), 3), contrast=round(float(lum.std((1, 2)).mean() / 255), 3),
                washed_share=round(float(white.mean()), 3),
                washed_worst=[round(float(white.max()), 3), round(int(white.argmax()) / fps, 2)],
                dark_share=round(float(dark.mean()), 3),
                motion_per_s=[round(float(move[int(s * fps):int((s + 1) * fps)].mean()), 1)
                              for s in range(int(len(move) / fps) + 1) if len(move[int(s * fps):int((s + 1) * fps)])])


def lufs(v, af=""):
    t = run(["ffmpeg", "-hide_banner", "-nostats", "-i", v, "-vn", "-af", af + "ebur128=peak=true", "-f", "null", "-"]).stderr.decode()
    t = t[t.rfind("Summary"):]
    g = lambda k: (lambda m: float(m[1]) if m else None)(re.search(k + r":\s+(-?[\d.]+)", t))
    return dict(integrated=g("I"), range=g("LRA"), peak=g("Peak"))


def onsets(x):
    """[(time, strength)], strength in robust sigmas of the spectral flux."""
    hop, n = 80, 512                                  # 5 ms steps
    if len(x) < 4 * n:
        return []
    w = np.hanning(n)
    S = np.array([np.abs(np.fft.rfft(x[i:i + n] * w)) for i in range(0, len(x) - n, hop)])
    L = np.log1p(200 * S / n)
    f = np.maximum(0, L[4:] - L[:-4]).mean(1)
    med = np.median(f); sig = 1.4826 * np.median(np.abs(f - med)) + 1e-6
    return [(round(float((i + 4) * hop + n / 2) / SR, 3), round(float((f[i] - med) / sig), 1)) for i in range(len(f))
            if f[i] > med + 4 * sig and f[i] == f[max(0, i - 12):i + 13].max()]


def beat(on):
    """Period (s) and phase that explain most onsets, or None: a steady beat = music, not action.
    Reported only when it beats what evenly scattered onsets would give by chance."""
    t = np.array([o[0] for o in on])
    if len(t) < 8:
        return None
    best = (0, None, 0, 0)
    for p in np.arange(0.24, 0.80, 0.001):
        for ph in np.arange(0, p, 0.01):
            hit = float((np.abs((t - ph + p / 2) % p - p / 2) < 0.025).mean())
            gain = hit - 0.05 / p                      # minus the share expected by chance
            if gain > best[0]:
                best = (gain, p, ph, hit)
    if best[0] < 0.35:
        return None
    return dict(period=round(float(best[1]), 3), phase=round(float(best[2]), 3), share_on_beat=round(best[3], 2))


def sound(v, words):
    x = np.frombuffer(run(["ffmpeg", "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]).stdout, np.int16) / 32768.0
    db = lambda y: round(float(20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-6)), 1)
    win = np.array([db(x[i:i + 800]) for i in range(0, max(1, len(x) - 799), 800)])      # 50 ms
    on = onsets(x); b = beat(on)
    if b:
        off = [o for o in on if abs((o[0] - b["phase"] + b["period"] / 2) % b["period"] - b["period"] / 2) > 0.03]
    else:
        off = on
    full, phone = lufs(v), lufs(v, "highpass=f=700,highpass=f=700,")
    out = dict(loudness=full, loudness_phone_like=phone, level_per_s=[db(x[s:s + SR]) for s in range(0, len(x), SR) if len(x) - s > SR // 4],
               quiet_spans=[s for s in spans(win < -45, 20, 0.1)], onsets=on, steady_beat=b, onsets_off_beat=off)
    if words:
        d = json.load(open(words)); gaps = []
        for i in range(1, len(d["times"])):
            g = d["times"][i][0] - d["times"][i - 1][1]
            if g > 0.05:
                gaps.append([round(d["times"][i - 1][1], 2), round(g, 2), d["words"][i - 1] + " | " + d["words"][i]])
        out["voice"] = dict(first_word=d["times"][0][0], last_word_end=d["times"][-1][1], words=len(d["words"]),
                            words_per_s=round(len(d["words"]) / max(.1, d["times"][-1][1] - d["times"][0][0]), 2),
                            longest_pauses=sorted(gaps, key=lambda g: -g[1])[:5])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--moments", default="", help="seconds, comma separated")
    ap.add_argument("--words", help="timings.json with words / times"); ap.add_argument("--out")
    a = ap.parse_args()
    info = probe(a.video); fps = info["fps"]
    name = os.path.splitext(os.path.basename(a.video))[0]
    out = a.out or os.path.join(tempfile.gettempdir(), "vp_review", name)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):                          # only this tool's own old sheets
        if re.fullmatch(r"full_[\d.]+\.jpg", f):
            os.remove(os.path.join(out, f))
    P = picture(a.video, info); n = P["frames"]
    H = lambda w: int(round(w * info["h"] / info["w"] / 2)) * 2
    ov = frames(a.video, 180, H(180))
    ix = sorted({int(round(k * fps / 3)) for k in range(int(n / fps * 3) + 1)} & set(range(n)))
    lab = lambda i: "%d  %.2fs%s" % (i, i / fps, "  CUT" if i in P["cut_frames"] else "")
    sheet([ov[i] for i in ix], [lab(i) for i in ix], 10, os.path.join(out, "overview_3fps.jpg"))
    ix = [min(n - 1, int(k * fps)) for k in range(int(n / fps) + 1) if k * fps < n]
    sheet([ov[i] for i in ix], [lab(i) for i in ix], 10, os.path.join(out, "phone.jpg"))
    if n / fps <= 8 and not a.moments:
        groups = [(s, min(n, s + int(fps))) for s in range(0, n, int(fps))]
    else:
        ms = sorted({float(m) for m in a.moments.split(",") if m.strip()} | set(P["cuts_s"]) | {0.5, n / fps - 0.5})
        groups, r = [], int(fps / 2)
        for m in ms:
            s, e = max(0, int(m * fps) - r), min(n, int(m * fps) + r)
            if groups and s < groups[-1][1]:
                groups[-1] = (groups[-1][0], max(e, groups[-1][1]))
            elif e > s:
                groups.append((s, e))
    names = []
    for s0, e0 in groups:                              # long groups become several sheets of 24
        for s in range(s0, e0, 24):
            e = min(e0, s + 24)
            pics = frames(a.video, 240, H(240), t0=max(0, (s - .5) / fps) if s else None, n=e - s)
            fn = "full_%06.2f.jpg" % (s / fps); names.append(fn)
            sheet(list(pics), [lab(i) for i in range(s, s + len(pics))], 8, os.path.join(out, fn))
    A = sound(a.video, a.words) if info["audio"] else None
    rep = dict(video=os.path.abspath(a.video), info=info, picture=P, sound=A, sheets=names)
    json.dump(rep, open(os.path.join(out, "report.json"), "w"), indent=1, ensure_ascii=False)
    L = ["# vp_review: " + name, "", "%dx%d, %.2f fps, %d frames, %.2f s, sound: %s" % (
        info["w"], info["h"], fps, n, info["dur"], "yes" if A else "**NO SOUND STREAM**"), "", "## Picture"]
    for k in ("cuts_s", "shots_s", "frozen_spans", "repeated_single_frames", "nearly_still_spans", "brightness", "contrast",
              "washed_share", "washed_worst", "dark_share", "motion_per_s"):
        L.append("- %s: %s" % (k, P[k]))
    L += ["", "## Sound"]
    if A:
        b = A["steady_beat"]
        q = max(A["quiet_spans"], key=lambda s: s[1] - s[0], default=None)
        L += ["- loudness (LUFS / range LU / true peak dBFS): %(integrated)s / %(range)s / %(peak)s" % A["loudness"],
              "- the same through a phone-like filter (below 700 Hz cut): %(integrated)s LUFS" % A["loudness_phone_like"],
              "- level per second (dBFS): %s" % A["level_per_s"],
              "- longest quiet span under -45 dBFS: %s" % (q or "none of 0.1 s or more"),
              "- onsets: %d. steady beat: %s" % (len(A["onsets"]), b or "none found"),
              "- onsets off the beat (candidates for actions): %s" % [o[0] for o in A["onsets_off_beat"]][:60]]
        if "voice" in A:
            L.append("- voice, from the word times: %s" % json.dumps(A["voice"], ensure_ascii=False))
    L += ["", "## What this cannot tell", "- Whether a sound is a footstep, a ball or a drum (mix). Run it on the effects stem.",
          "- Feelings, faces, contact with the ground, what an object looks like: look at the sheets.",
          "- Cuts between two similar pictures can be missed; a violent movement can look like a cut.", "",
          "## Sheets", "overview_3fps.jpg, phone.jpg, " + ", ".join(names)]
    open(os.path.join(out, "report.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L)); print("\n->", out)


if __name__ == "__main__":
    main()
