"""All 15 friends together, standing, calm shut smile (CEO 2026-12-28: look at the faces, check each one's features).

    KIDS_AVATARS=<dir with every friend's newest approved model> LOOK=toon3d python3 bounce/run.py bounce/scenes/all_friends.py \
        --sheet-only --frames 1-1 --res 1920x1080 --quality final          frame 1 = the group
    ... FACES=1 ... --frames 1-15 --res 800x800                            one friend a frame, head and shoulders
Then tools/friends_sheet.py writes the names on. Heights: core/heights.py (the approved table)."""
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim  # noqa: E402
import heights as HT  # noqa: E402

# back row, middle, front: y of the row, its shift to the side (every friend stands in a gap), friends
W = 5.4
ROWS = [(-9.5, -W / 4, ["sori", "lolo", "tali", "bomi", "tavi"]),
        (-1.0, W / 4, ["miso", "wobi", "mellow", "somi", "moko"]),
        (7.0, -W / 4, ["pado", "tori", "pipo", "nubi", "duru"])]
FACES = ["sori", "pado", "duru", "lolo", "tali", "somi", "miso", "pipo", "tori", "nubi", "mellow", "moko", "tavi", "wobi", "bomi"]
SMILE = "happy"


def build():
    one = os.environ.get("FACES")
    S = anim.Scene("all_friends" + ("_faces" if one else ""), duration=len(FACES) / 24 if one else 1 / 24, set_name="kids_meadow")
    S.look = os.environ.get("LOOK", "toon3d")
    S.dof = -1.0
    S.abs0 = 12.0
    if one:
        for i, n in enumerate(FACES):
            a = S.actor(n, avatar=anim.sized(n, HT.size_of(n)), x=0.0, y=0.0, yaw=-16)
            a.face(0, SMILE)
            a.show(0, i == 0)
            if i:
                a.show(i / 24 - 1e-3, True)
            a.show((i + 1) / 24 - 1e-3, False)
            S.cut(max(0.0, i / 24 - 1e-3), tx=-0.22 if n == "lolo" else 0.0, ty=0.0, tz=(HT.head_box(n, HT.size_of(n))[0][2] - 0.55 + max(HT.head_box(n, HT.size_of(n))[1][2], 4.7)) / 2 + 0.1, dist=20.0, az=0, el=3, fov=16.6)
        return S
    for y, dx, row in ROWS:
        for i, n in enumerate(row):
            x = (i - 2) * W + dx
            a = S.actor(n, avatar=anim.sized(n, HT.size_of(n)), x=x, y=y, yaw=0)
            a.key(0, {"head.nod": -14})
            a.face(0, SMILE)
    S.cut(0.0, tx=-0.45, ty=0.0, tz=2.4, dist=56.0, az=0, el=25, fov=18.4)
    return S
