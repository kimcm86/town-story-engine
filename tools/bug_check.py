"""Bug check (the 'bugcheck' gate): finds broken things before any human review. 0 bugs = pass.

    python tools/bug_check.py <clip name> [--min 40] [--preview] [--record]

Checks, in order:
  1. code: every engine .py file compiles (a typo anywhere stops a render later)
  2. staging: `make_video.py check` reports 0 problems
  3. render: every segment has frames; the joined frames cover the video; no render log has a Traceback/Error
  4. pictures: frame_qc finds no empty / single-colour frames (camera inside a wall, aimed at nothing)
  5. file: out.mp4 is 1080x1920 (540x960 with --preview), 24 fps, has an audio stream, is at least --min seconds
--record writes the result to the studio gates (pass, or a bug report that loops the work back).
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cmd):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--min", type=float, default=40.0)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--record", action="store_true")
    a = ap.parse_args()
    clip = os.path.join(ROOT, "bounce", "clips", a.name)
    bugs = []

    # 1. code
    for f in glob.glob(os.path.join(ROOT, "**", "*.py"), recursive=True):
        if "/node_modules/" in f or "/.git/" in f or "/__pycache__/" in f:
            continue
        try:
            compile(open(f, encoding="utf8").read(), f, "exec")
        except SyntaxError as e:
            bugs.append("CODE: %s line %s does not compile: %s" % (os.path.relpath(f, ROOT), e.lineno, e.msg))

    # 2. staging
    code, out = run([sys.executable, "make_video.py", "check", a.name])
    m = re.search(r"(\d+) problem\(s\)", out)
    if not m:
        bugs.append("CHECK: make_video.py check did not finish: " + out.strip().splitlines()[-1][:200] if out.strip() else "CHECK: no output")
    elif int(m.group(1)):
        bugs.append("CHECK: %s staging problem(s) (run make_video.py check %s)" % (m.group(1), a.name))

    # 3. render
    segs = sorted(glob.glob(os.path.join(clip, "segs", "*")), key=lambda p: int(os.path.basename(p)) if os.path.basename(p).isdigit() else 0)
    for sd in segs:
        if not glob.glob(os.path.join(sd, "frames", "*.png")):
            bugs.append("RENDER: segment %s has no frames" % os.path.basename(sd))
    for log in glob.glob(os.path.join(clip, "**", "*.log"), recursive=True):
        t = open(log, encoding="utf8", errors="replace").read()
        if "Traceback" in t or re.search(r"^Error:", t, re.M):
            bugs.append("RENDER: error in %s" % os.path.relpath(log, ROOT))
    frames = glob.glob(os.path.join(clip, "frames", "*.png"))

    # 4. pictures
    if frames:
        code, out = run([sys.executable, os.path.join("bounce", "tools", "frame_qc.py"), clip])
        m = re.search(r"(\d+) empty-frame problem", out)
        if m and int(m.group(1)):
            bugs += ["PICTURE: " + l for l in out.splitlines() if l.startswith("FRAME")]
    else:
        bugs.append("RENDER: no joined frames in %s/frames" % os.path.relpath(clip, ROOT))

    # 5. file
    mp4 = os.path.join(clip, "out.mp4")
    if not os.path.exists(mp4):
        bugs.append("FILE: out.mp4 is missing")
    else:
        code, out = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate",
                         "-show_entries", "format=duration", "-of", "json", mp4])
        try:
            info = json.loads(out)
            v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
            want = (540, 960) if a.preview else (1080, 1920)
            if (v["width"], v["height"]) != want:
                bugs.append("FILE: size %dx%d, want %dx%d" % (v["width"], v["height"], *want))
            if v["r_frame_rate"] not in ("24/1", "24000/1000"):
                bugs.append("FILE: frame rate %s, want 24" % v["r_frame_rate"])
            if not any(s["codec_type"] == "audio" for s in info["streams"]):
                bugs.append("FILE: no audio stream")
            dur = float(info["format"]["duration"])
            if dur < a.min:
                bugs.append("FILE: %.1f s long, want at least %.0f s" % (dur, a.min))
            if frames and abs(len(frames) / 24.0 - dur) > 0.5:
                bugs.append("FILE: %d frames (%.1f s) but the video is %.1f s" % (len(frames), len(frames) / 24.0, dur))
        except Exception as e:  # unreadable file is a bug too
            bugs.append("FILE: ffprobe could not read out.mp4 (%s)" % e)

    for b in bugs:
        print("BUG", b)
    print("%d bug(s)" % len(bugs))
    if a.record:
        gate = [sys.executable, os.path.join("tools", "studio_gate.py")]
        if bugs:
            reason = "; ".join(bugs[:3]) + (" (+%d more)" % (len(bugs) - 3) if len(bugs) > 3 else "")
            print(run(gate + ["bug", a.name, "--reason", reason])[1])
        else:
            print(run(gate + ["pass", a.name, "bugcheck", "--note", "bug_check.py 0건"])[1])
    sys.exit(1 if bugs else 0)


if __name__ == "__main__":
    main()
