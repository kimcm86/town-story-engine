"""Does a friend, the drum or a face change on the wrong side of a cut?   python3 studio/reviews/walking_rock/ends.py [clip]

Reads every beat's bake (nothing is drawn). For every shot: who is in the film on its first, second, last but one and last frame. Says so when
somebody comes or goes inside a shot, or stands somewhere else (over 1.3 studs) from one frame to the next without a cut."""
import json
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import plan_story  # noqa: E402

FPS, SEG, frames_of, build = plan_story.load(os.path.join(W, "bounce", "clips", sys.argv[1] if len(sys.argv) > 1 else "walking_rock"))
bad = shot = 0
k0 = 0
for i in range(len(SEG)):
    F = build(i).bake(FPS)["frames"]
    last = None
    for k, f in enumerate(F):
        cut = f.get("cut", 0)
        now = {w: (a["vis"], a.get("loc") or a.get("root")) for w, a in f["actors"].items()}
        if last is None or cut != last[0]:
            shot += 1
        else:
            for w, (v, p) in now.items():
                u, q = last[1][w]
                if v != u:
                    bad += 1
                    print("beat %d shot %d frame %d (%.2f s): %s %s without a cut" % (i, shot, k0 + k, SEG[i][1] + k / FPS, w, "comes" if v else "goes"))
                elif v and p and q and sum((a - b) ** 2 for a, b in zip(p, q)) > 1.69:
                    bad += 1
                    print("beat %d shot %d frame %d (%.2f s): %s jumps without a cut" % (i, shot, k0 + k, SEG[i][1] + k / FPS, w))
        last = (cut, now)
    k0 += len(F)
print("ENDS shots %d, frames %d, findings %d" % (shot, k0, bad))
