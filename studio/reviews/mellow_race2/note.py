"""Writes the Korean storyboard note from plan.json (so the note never drifts from the plan).
    python3 studio/reviews/mellow_race2/note.py"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
B = os.path.join(ROOT, "bounce")
for p_ in ("core", "moves", "camera", "tools"):
    sys.path.insert(0, os.path.join(B, p_))
import grey_video  # noqa: E402

clip = os.path.join(B, "clips", "mellow_race2")
story = grey_video._story(clip)
plan = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))
tm = json.load(open(os.path.join(clip, "timings.json")))
head = open(os.path.join(HERE, "note_head.md"), encoding="utf8").read()
rows, n, sizes = [], 0, []
for i, b in enumerate(plan["beats"]):
    os.environ["SEG"] = str(i)
    data = story.build(i).bake(story.FPS)
    f0 = story.frames_of(story.SEGMENTS[i][1], story.SEGMENTS[i][2])[0]
    for name, ko, why, k0, k1, bf in grey_video.shots_of(b, story, i, data):
        t0, t1 = (f0 + k0) / story.FPS, (f0 + k1) / story.FPS
        rows.append("| %s | %.2f~%.2f (%.1f) | %s | %s | %s | %s | %s |" % (
            name, t0, t1, t1 - t0, b["text"] if k0 == 0 else "〃", b["feel"] if k0 == 0 else "〃",
            b["act_ko"] if k0 == 0 else "〃", ko, why))
        n += 1
        sizes.append(t1 - t0)
out = os.path.join(ROOT, "studio", "meetings", "2026-12-22-mellow_race2-storyboard.md")
open(out, "w", encoding="utf8").write(head.replace("{N}", str(n)).replace("{DUR}", "%.1f" % tm["duration"])
    .replace("{SHORT}", "%.1f" % min(sizes)).replace("{LONG}", "%.1f" % max(sizes))
    .replace("{TABLE}", "| 컷 | 시간(초) | 말 | 아이가 느낄 것 | 행동 | 카메라 | 왜 |\n|---|---|---|---|---|---|---|\n" + "\n".join(rows)))
print(out, n, "shots")
