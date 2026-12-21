"""Background and prop review tool (배경·소품 검수 도구).

    python tools/asset_check.py set  <name> [--render] [--cast moko,nubi]
    python tools/asset_check.py prop <name> [--render] [--holder nubi[,sori]] [--under sori,mellow] [--set kids_meadow]
    python tools/asset_check.py fx   <snow|rain> [--render] [--amount light|medium] [--set kids_meadow] [--cast moko,nubi]
                                                 [--reuse-base]

Without --render it only checks the files (fast, no Blender). With --render it also draws test pictures with the
kids friends in them (settest: 6 camera angles; proptest: one still) and measures every picture:

  - not black, not washed out, not flat (one colour)       -> broken lighting or a missing set
  - for kids sets: hardly any very dark pixels              -> "nothing dark" rule (STORY_PIPELINE 8)
  - not too many neon pixels                                -> soft pastel look, easy on small eyes
  - a phone-size sheet (studio/reviews/img/asset-<name>-phone.jpg) to judge readability at real viewing size

fx (screen effects: snow, rain) draws the same 12 pictures twice, with and without the effect (fxtest: 6 angles x 2
pictures 0.25 s apart), and compares them: the effect must be visible, must not cover the picture, must leave the
friends' faces clear, must not make the picture darker or whiter, and must not cost much render time. Report and
sheet are named asset-fx_<name>-*.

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


# Hand props may be at most 3 studs. A bigger one needs BOTH big_hand=True in propinfo AND its name here, with who
# approved it and when; even then nothing past BIG_HAND_MAX. (2026-12-22, asset review of the umbrella)
BIG_HAND_MAX = 6.5
BIG_HAND_OK = {"umbrella": "2026-12-22 총괄팀장 결정 '가' (같이 쓰는 큰 우산)"}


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
            ok = BIG_HAND_OK.get(name)             # big hand props: only names approved here, and never past the cap
            if not info.get("big_hand"):
                probs.append("손에 드는 소품인데 3 스터드보다 큼: %s" % (info["size"],))
            elif not ok:
                probs.append("big_hand=True 이지만 승인 목록(asset_check.py BIG_HAND_OK)에 없음: 팀장 승인 뒤 목록에 추가. 크기 %s"
                             % (info["size"],))
            elif max(sx, sy, sz) > BIG_HAND_MAX:
                probs.append("큰 손 소품 한도 %.1f 스터드보다 큼: %s" % (BIG_HAND_MAX, info["size"]))
            else:
                notes.append("큰 손 소품 예외: 손 소품 한도 3 대신 %.1f 적용. 승인: %s. 크기 %s"
                             % (BIG_HAND_MAX, ok, info["size"]))
        elif info.get("big_hand") and not info.get("hand"):
            probs.append("big_hand=True 인데 손 소품(hand=True)이 아님")
        notes.append("크기 %s, 손 소품=%s" % (info["size"], bool(info.get("hand"))))
    m = re.search(r"^def %s\(k\):\n(\s+\"\"\".*?\"\"\")?" % re.escape(name), src, re.M | re.S)
    if m and not m.group(1):
        notes.append("설명(docstring) 없음: 한 줄 설명을 넣으면 좋아요")
    return probs, notes, info or {}


def check_fx_files(name):
    probs, notes = [], []
    for f in ("render/fxlib.py", "core/fx.py", "scenes/fxtest.py"):
        p = os.path.join(B, f)
        if not os.path.exists(p):
            probs.append("파일 없음: bounce/" + f)
            continue
        try:
            py_compile.compile(p, doraise=True)
        except py_compile.PyCompileError as e:
            probs.append("코드 오류: %s" % e)
    if probs:
        return probs, notes, {}
    sys.path[:0] = [os.path.join(B, "core")]
    import fx  # noqa
    if name not in fx.KINDS:
        probs.append("core/fx.py KINDS에 '%s' 없음 (있는 것: %s)" % (name, ", ".join(fx.KINDS)))
    lib = open(os.path.join(B, "render", "fxlib.py"), encoding="utf8").read()
    if not re.search(r'KINDS = \(.*"%s"' % re.escape(name), lib):
        probs.append("render/fxlib.py KINDS에 '%s' 없음" % name)
    for bad in ("particle_system", "rigidbody", "ptcache", "bpy.ops.fluid", "random.random()", "time.time"):
        if bad in lib:
            probs.append("fxlib.py에 '%s': 물리 시뮬레이션이나 씨앗 없는 난수는 쓰지 않기 (조각 렌더가 안 이어짐)" % bad)
    doc = open(os.path.join(B, "STORY_PIPELINE.md"), encoding="utf8").read()
    if '"type": "%s"' % name not in doc:
        probs.append("STORY_PIPELINE.md에 쓰는 법이 없음 (\"type\": \"%s\")" % name)
    notes.append("양: %s" % ", ".join(fx.AMOUNTS))
    return probs, notes, {}


TIMES = {}         # (kind, name, variant) -> seconds for the Blender run


def render(kind, name, args, variant=""):
    out = os.path.join(SCRATCH, kind + "_" + name + variant)
    if variant == "_base":                     # fx: pictures without the effect, shared by snow and rain
        out = os.path.join(SCRATCH, "fx_base_%s_%s" % (args.set, args.cast.replace(",", "+")))
        tf = os.path.join(out, "seconds.txt")
        old = sorted(glob.glob(os.path.join(out, "frames", "*.png")))
        if args.reuse_base and old and os.path.exists(tf):
            TIMES[(kind, name, variant)] = float(open(tf).read())
            TIMES["reused"] = True
            return old, None
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, "frames", "*")):
        os.remove(f)
    env = dict(os.environ)
    if kind == "set":
        scene = os.path.join(B, "scenes", "settest.py")
        env.update(SET=name, CAST=args.cast)
    elif kind == "fx":
        scene = os.path.join(B, "scenes", "fxtest.py")
        env.update(FX="none" if variant == "_base" else name, AMOUNT=args.amount, SET=args.set, CAST=args.cast)
    else:
        scene = os.path.join(B, "scenes", "proptest.py")
        env.update(ONLY=name, SET=args.set, HOLDER=args.holder)
        if getattr(args, "under", ""):
            env.update(UNDER=args.under)
    if not wait_memory():
        return None, "영상 렌더 중이거나 메모리가 5GB 이상 비지 않아 4시간 동안 그림을 못 그림 (다른 렌더가 끝난 뒤 다시)"
    cmd = [sys.executable, os.path.join(B, "run.py"), scene, "--fps", "4" if kind == "fx" else "24",
           "--res", "540x960", "--samples", "8", "--quality", "preview", "--out", out]
    import fcntl                       # one Blender test at a time across all teams
    lock = open(os.path.join(os.path.dirname(SCRATCH.rstrip("/")) or "/tmp", "asset_blender.lock"), "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    try:
        t0 = time.time()
        r = subprocess.run(cmd, env=env, capture_output=True, text=True)
        TIMES[(kind, name, variant)] = time.time() - t0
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
    if variant == "_base":
        open(os.path.join(out, "seconds.txt"), "w").write("%.1f" % TIMES[(kind, name, variant)])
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


def measure_fx(frames, base, out):
    """Compare the pictures with the effect against the same pictures without it."""
    from PIL import Image, ImageChops, ImageDraw, ImageStat
    sys.path[:0] = [os.path.join(B, "camera"), os.path.join(B, "core"), os.path.join(B, "moves")]
    import shots  # noqa
    bake = json.load(open(os.path.join(out, "bake.json")))
    probs, rows = [], []
    if len(frames) != len(base):
        return ["효과 있는 그림 %d장, 없는 그림 %d장: 장수가 다름" % (len(frames), len(base))], rows
    W, H = 270, 480
    for i, (f, g) in enumerate(zip(frames, base), 1):
        a = Image.open(f).convert("RGB").resize((W, H))
        b = Image.open(g).convert("RGB").resize((W, H))
        d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 14 else 0)
        cover = ImageStat.Stat(d).mean[0] / 255
        dm = (ImageStat.Stat(a.convert("L")).mean[0] - ImageStat.Stat(b.convert("L")).mean[0]) / 255
        fr = bake["frames"][i - 1]
        worst = 0.0
        for h in (fr.get("heads") or {}).values():
            u, v, z = shots.project(fr["cam"], h)
            if z <= 0:
                continue
            rad = 1.5 / (2 * __import__("math").tan(__import__("math").radians(fr["cam"]["fov"]) / 2) * z) * H
            m = Image.new("L", (W, H), 0)
            ImageDraw.Draw(m).ellipse((u * W - rad, v * H - rad, u * W + rad, v * H + rad), fill=255)
            area = ImageStat.Stat(m).mean[0] / 255
            if area < 1e-4:
                continue
            worst = max(worst, ImageStat.Stat(ImageChops.multiply(d, m)).mean[0] / 255 / area)
        rows.append("| %d | %.1f%% | %.1f%% | %+.3f |" % (i, cover * 100, worst * 100, dm))
        if cover < 0.002:
            probs.append("그림 %d: 효과가 거의 안 보임 (바뀐 부분 %.2f%%)" % (i, cover * 100))
        if cover > 0.15:
            probs.append("그림 %d: 효과가 화면을 너무 많이 덮음 (%.0f%%, 15%% 이하)" % (i, cover * 100))
        if worst > 0.04:
            probs.append("그림 %d: 친구 얼굴 앞에 효과가 있음 (얼굴 둘레의 %.0f%%가 바뀜, 4%% 이하)" % (i, worst * 100))
        if abs(dm) > 0.04:
            probs.append("그림 %d: 효과 때문에 밝기가 %+.2f 바뀜 (어두워지거나 하얗게 되면 안 됨)" % (i, dm))
    return probs, rows


def phone_sheet(frames, name, big=False):
    from PIL import Image
    w, h = 180, 320        # about a phone's Shorts thumbnail when scrolling
    if big:                # fx: also a larger sheet (asset-<name>-sheet.jpg) to look at single flakes / streaks
        w, h = 360, 640
    ims = [Image.open(f).convert("RGB").resize((w, h)) for f in frames[:12]]
    cols = min(6, len(ims))
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols - 1) * 6, rows * h + (rows - 1) * 6), "white")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
    p = os.path.join(OUT, "img", "asset-%s-%s.jpg" % (name, "sheet" if big else "phone"))
    sheet.save(p, quality=85)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["set", "prop", "fx"])
    ap.add_argument("name")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--cast", default="moko,nubi")
    ap.add_argument("--holder", default="nubi")
    ap.add_argument("--under", default="", help="prop: friends who stand under a held prop with the first holder")
    ap.add_argument("--set", default="kids_meadow")
    ap.add_argument("--amount", default="light")
    ap.add_argument("--reuse-base", action="store_true",
                    help="fx: reuse the pictures without the effect from an earlier run (same set and cast)")
    a = ap.parse_args()
    tag = a.name                                   # report / sheet name
    if a.kind == "fx":
        tag = "fx_" + a.name + ("" if a.amount == "light" else "_" + a.amount) + \
            ("" if a.set == "kids_meadow" else "_" + a.set)

    if a.under and not a.render:
        print("(--under 는 --render 와 함께일 때만 쓰입니다: 이번에는 무시)")
    if a.kind == "set":
        probs, notes, meta = check_set_files(a.name)
        kids = meta.get("look") == "kids"
    elif a.kind == "fx":
        probs, notes, meta = check_fx_files(a.name)
        kids = True
    else:
        probs, notes, meta = check_prop_files(a.name)
        kids = True
    rows, sheet, fxrows = [], None, []
    if a.render and not probs:
        base = None
        if a.kind == "fx":                         # the same pictures without the effect: to compare and to time
            base, err = render(a.kind, a.name, a, "_base")
            if err:
                probs.append("효과 없는 그림: " + err)
        frames, err = render(a.kind, a.name, a) if not probs else (None, None)
        if err:
            probs.append(err)
        elif frames:
            p2, rows = measure(frames, kids)
            probs += p2
            sheet = phone_sheet(frames, tag)
            if a.kind == "fx":
                phone_sheet(frames, tag, big=True)
                p3, fxrows = measure_fx(frames, base, os.path.join(SCRATCH, "fx_" + a.name))
                probs += p3
                tb, tf = TIMES[("fx", a.name, "_base")], TIMES[("fx", a.name, "")]
                notes.append("렌더 시간 (그림 %d장, 540x960, Blender 시작 포함): 효과 없이 %.1f초, 효과 넣고 %.1f초 "
                             "→ 한 장에 %+.2f초 (%+.0f%%)" % (len(frames), tb, tf, (tf - tb) / len(frames),
                                                           (tf / tb - 1) * 100))
                if TIMES.get("reused"):
                    notes.append("효과 없는 그림은 예전 것을 다시 씀 (--reuse-base): 컴퓨터가 바쁜 정도가 달라 시간 비교는 "
                                 "참고만. 정확히 재려면 --reuse-base 없이")
                if tf > tb * 1.3 + 5 and not TIMES.get("reused"):
                    probs.append("효과 때문에 렌더가 %.0f%% 느려짐 (30%% 이하)" % ((tf / tb - 1) * 100))

    rep = os.path.join(OUT, "asset-%s-check.md" % tag)
    with open(rep, "w", encoding="utf8") as f:
        f.write("# 배경·소품 검수 도구: %s `%s`\n\n" % ({"set": "배경", "prop": "소품", "fx": "효과"}[a.kind], tag))
        f.write("- 날짜: %s\n- 결과: **%s**\n" % (time.strftime("%Y-%m-%d %H:%M"),
                                              "통과 (0건)" if not probs else "문제 %d건" % len(probs)))
        for n in notes:
            f.write("- %s\n" % n)
        if probs:
            f.write("\n## 문제\n\n" + "".join("- %s\n" % p for p in probs))
        if rows:
            f.write("\n## 그림 측정 (밝기 평균, 대비, 아주 어두운 부분, 형광색)\n\n| 그림 | 밝기 | 대비 | 어두움 | 형광 |\n|---|---|---|---|---|\n")
            f.write("\n".join(rows) + "\n")
        if fxrows:
            f.write("\n## 효과 있는 그림과 없는 그림 비교 (바뀐 부분, 얼굴 둘레에서 바뀐 부분, 밝기 차이)\n\n"
                    "| 그림 | 덮은 넓이 | 얼굴 둘레 | 밝기 차이 |\n|---|---|---|---|\n" + "\n".join(fxrows) + "\n")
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
