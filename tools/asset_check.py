"""Background and prop review tool (배경·소품 검수 도구).

    python tools/asset_check.py set  <name> [--render] [--cast moko,nubi]
    python tools/asset_check.py prop <name> [--render] [--holder nubi] [--set kids_meadow]

Without --render it only checks the files (fast, no Blender). With --render it also draws test pictures with the
kids friends in them (settest: 6 camera angles; proptest: one still) and measures every picture:

  - not black, not washed out, not flat (one colour)       -> broken lighting or a missing set
  - for kids sets: hardly any very dark pixels              -> "nothing dark" rule (STORY_PIPELINE 8)
  - not too many neon pixels                                -> soft pastel look, easy on small eyes
  - a phone-size sheet (studio/reviews/img/asset-<name>-phone.jpg) to judge readability at real viewing size

Writes studio/reviews/asset-<name>-check.md and prints the number of problems (0 = pass). Blender starts only when
at least 5 GB of memory is free (this machine is shared with video renders).
"""
import argparse
import glob
import json
import os
import py_compile
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "bounce")
SETLIB = os.path.join(B, "render", "setlib")
OUT = os.path.join(ROOT, "studio", "reviews")
SCRATCH = os.environ.get("ASSET_TMP", "/tmp/asset_check")


def free_gb():
    try:
        for line in open("/proc/meminfo"):
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) / 1e6
    except OSError:
        pass
    return 99.0


def video_rendering():
    """Video renders come first: asset tests wait while make_video.py is drawing a video."""
    r = subprocess.run(["pgrep", "-f", "make_video.py (preview|final)"], capture_output=True)
    return r.returncode == 0


def wait_memory(need=5.0, max_wait=4 * 3600):
    t0 = time.time()
    while free_gb() < need or video_rendering():
        if time.time() - t0 > max_wait:
            return False
        time.sleep(30)
    return True


def check_set_files(name):
    probs, notes = [], []
    py, js = os.path.join(SETLIB, name + ".py"), os.path.join(SETLIB, name + ".json")
    for f in (py, js):
        if not os.path.exists(f):
            probs.append("파일 없음: " + os.path.relpath(f, ROOT))
    if probs:
        return probs, notes, {}
    try:
        py_compile.compile(py, doraise=True)
    except py_compile.PyCompileError as e:
        probs.append("코드 오류: %s" % e)
    src = open(py, encoding="utf8").read()
    if not re.search(r"^def build\(", src, re.M):
        probs.append("build(rng, lk) 함수가 없음")
    if not src.lstrip().startswith('"""'):
        probs.append("맨 위에 설명(docstring)이 없음: 무엇이 어디 있는지 적기")
    try:
        meta = json.load(open(js, encoding="utf8"))
    except ValueError as e:
        probs.append("json 오류: %s" % e)
        return probs, notes, {}
    for k in ("use", "look", "surface", "stage"):
        if k not in meta:
            probs.append("json에 '%s' 없음" % k)
    st = meta.get("stage")
    if st and (len(st) != 4 or st[2] - st[0] < 8 or st[3] - st[1] < 6):
        probs.append("stage가 너무 좁음 (가로 8, 세로 6 이상): %s" % st)
    notes.append("look=%s, surface=%s, use=%s" % (meta.get("look"), meta.get("surface"), meta.get("use")))
    return probs, notes, meta


def check_prop_files(name):
    probs, notes = [], []
    sys.path[:0] = [os.path.join(B, "core")]
    import propinfo  # noqa
    src = open(os.path.join(B, "render", "proplib.py"), encoding="utf8").read()
    if not re.search(r"^def %s\(k\):" % re.escape(name), src, re.M):
        probs.append("proplib.py에 만드는 함수 def %s(k) 없음" % name)
    reg = re.search(r"name in \(\s*(.*?)\)\.split\(\)", src, re.S)
    if reg and name not in re.findall(r"[a-z0-9_]+", reg.group(1)):
        probs.append("proplib.py BUILDERS 목록에 이름이 없음")
    info = propinfo.PROPS.get(name)
    if not info:
        probs.append("propinfo.py에 크기 정보 없음")
    else:
        sx, sy, sz = info["size"]
        if min(sx, sy, sz) <= 0 or max(sx, sy, sz) > 40:
            probs.append("크기가 이상함: %s" % (info["size"],))
        if info.get("hand") and max(sx, sy, sz) > 3.0:
            probs.append("손에 드는 소품인데 3 스터드보다 큼: %s" % (info["size"],))
        notes.append("크기 %s, 손 소품=%s" % (info["size"], bool(info.get("hand"))))
    m = re.search(r"^def %s\(k\):\n(\s+\"\"\".*?\"\"\")?" % re.escape(name), src, re.M | re.S)
    if m and not m.group(1):
        notes.append("설명(docstring) 없음: 한 줄 설명을 넣으면 좋아요")
    return probs, notes, info or {}


def render(kind, name, args):
    out = os.path.join(SCRATCH, kind + "_" + name)
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "frames", "*")):
        os.remove(f)
    env = dict(os.environ)
    if kind == "set":
        scene = os.path.join(B, "scenes", "settest.py")
        env.update(SET=name, CAST=args.cast)
    else:
        scene = os.path.join(B, "scenes", "proptest.py")
        env.update(ONLY=name, SET=args.set, HOLDER=args.holder)
    if not wait_memory():
        return None, "영상 렌더 중이거나 메모리가 5GB 이상 비지 않아 4시간 동안 그림을 못 그림 (다른 렌더가 끝난 뒤 다시)"
    cmd = [sys.executable, os.path.join(B, "run.py"), scene, "--fps", "24", "--res", "540x960", "--samples", "8",
           "--quality", "preview", "--out", out]
    import fcntl                       # one Blender test at a time across all teams
    lock = open(os.path.join(os.path.dirname(SCRATCH.rstrip("/")) or "/tmp", "asset_blender.lock"), "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
    log = (r.stdout or "") + (r.stderr or "")
    open(os.path.join(out, "render.log"), "w").write(log)
    if r.returncode != 0 or "Traceback" in log:
        tail = "\n".join(log.strip().splitlines()[-6:])
        return None, "렌더 오류 (Traceback): " + tail
    frames = sorted(glob.glob(os.path.join(out, "frames", "*.png")) + glob.glob(os.path.join(out, "frames", "*.jpg")))
    if not frames:
        return None, "그림이 한 장도 안 나옴"
    return frames, None


def measure(frames, kids):
    from PIL import Image, ImageStat
    probs, rows = [], []
    for i, f in enumerate(frames, 1):
        im = Image.open(f).convert("RGB")
        im.thumbnail((270, 480))
        L = im.convert("L")
        st = ImageStat.Stat(L)
        mean, sd = st.mean[0] / 255, st.stddev[0] / 255
        hist = L.histogram()
        n = sum(hist)
        dark = sum(hist[:40]) / n
        hsv = im.convert("HSV")
        hs = list(hsv.getdata())
        neon = sum(1 for h, s, v in hs if s > 242 and v > 242) / len(hs)
        rows.append("| %d | %.2f | %.2f | %.1f%% | %.1f%% |" % (i, mean, sd, dark * 100, neon * 100))
        if mean < 0.18:
            probs.append("그림 %d: 너무 어두움 (평균 %.2f)" % (i, mean))
        if mean > 0.93:
            probs.append("그림 %d: 하얗게 날아감 (평균 %.2f)" % (i, mean))
        if sd < 0.05:
            probs.append("그림 %d: 한 가지 색뿐 (평평함, 세트가 안 보일 수 있음)" % i)
        if kids and dark > 0.08:
            probs.append("그림 %d: 아주 어두운 부분 %.0f%% (키즈는 8%% 이하)" % (i, dark * 100))
        if neon > 0.12:
            probs.append("그림 %d: 형광처럼 강한 색 %.0f%% (12%% 이하 권장)" % (i, neon * 100))
    return probs, rows


def phone_sheet(frames, name):
    from PIL import Image
    w, h = 180, 320        # about a phone's Shorts thumbnail when scrolling
    ims = [Image.open(f).convert("RGB").resize((w, h)) for f in frames[:12]]
    cols = min(6, len(ims))
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols - 1) * 6, rows * h + (rows - 1) * 6), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
    p = os.path.join(OUT, "img", "asset-%s-phone.jpg" % name)
    sheet.save(p, quality=85)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["set", "prop"])
    ap.add_argument("name")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--cast", default="moko,nubi")
    ap.add_argument("--holder", default="nubi")
    ap.add_argument("--set", default="kids_meadow")
    a = ap.parse_args()

    if a.kind == "set":
        probs, notes, meta = check_set_files(a.name)
        kids = meta.get("look") == "kids"
    else:
        probs, notes, meta = check_prop_files(a.name)
        kids = True
    rows, sheet = [], None
    if a.render and not probs:
        frames, err = render(a.kind, a.name, a)
        if err:
            probs.append(err)
        else:
            p2, rows = measure(frames, kids)
            probs += p2
            sheet = phone_sheet(frames, a.name)

    rep = os.path.join(OUT, "asset-%s-check.md" % a.name)
    with open(rep, "w", encoding="utf8") as f:
        f.write("# 배경·소품 검수 도구: %s `%s`\n\n" % ("배경" if a.kind == "set" else "소품", a.name))
        f.write("- 날짜: %s\n- 결과: **%s**\n" % (time.strftime("%Y-%m-%d %H:%M"),
                                              "통과 (0건)" if not probs else "문제 %d건" % len(probs)))
        for n in notes:
            f.write("- %s\n" % n)
        if probs:
            f.write("\n## 문제\n\n" + "".join("- %s\n" % p for p in probs))
        if rows:
            f.write("\n## 그림 측정 (밝기 평균, 대비, 아주 어두운 부분, 형광색)\n\n| 그림 | 밝기 | 대비 | 어두움 | 형광 |\n|---|---|---|---|---|\n")
            f.write("\n".join(rows) + "\n")
        if sheet:
            f.write("\n휴대폰 크기 사진: `%s` (눈으로 꼭 확인: 친구들이 잘 보이는지, 배경이 친구들을 가리지 않는지)\n"
                    % os.path.relpath(sheet, ROOT))
        if not a.render:
            f.write("\n(그림 검사는 안 함: --render 를 붙이면 그림까지 검사)\n")
    for p in probs:
        print("- " + p)
    print("%d problem(s) -> %s" % (len(probs), os.path.relpath(rep, ROOT)))
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
