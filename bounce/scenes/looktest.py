"""Look check on a kids set: LOOK=kids_golden python bounce/run.py bounce/scenes/looktest.py --sheet-only ...
7 stills (one per frame): wide, medium, close (white friend), close (brown friend), side, high, medium from the
far side (the other two friends face away, so that camera sees their faces with the sun in front of them).
CLIP=1: a 3 s clip instead (two shots, cut at 1.5 s) to watch the air move across a cut."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C  # noqa


def build():
    clip = bool(os.environ.get("CLIP"))
    S = anim.Scene("looktest", duration=3.0 if clip else 7 / 24, set_name=os.environ.get("SET", "kids_meadow"))
    if os.environ.get("LOOK"):
        S.look = os.environ["LOOK"]
    S.fx_heads = True                      # head centres in the bake: the air keeps faces clear
    S.abs0 = float(os.environ.get("ABS0", 12.0))
    moko = S.actor("moko", avatar="moko", x=-1.8, y=0.0, yaw=8)
    nubi = S.actor("nubi", avatar="nubi", x=1.8, y=0.3, yaw=-10)
    lolo = S.actor("lolo", avatar="lolo", x=-4.5, y=-3.0, yaw=170)
    mellow = (S.actor("mellow", avatar="mellow", x=7.0, y=4.5, yaw=90) if clip else
              S.actor("mellow", avatar="mellow", x=4.6, y=-2.6, yaw=-165))
    if clip:                               # shot 1: two friends, medium; shot 2: beside mellow as he walks
        import basic
        basic.walk(mellow, 1.2, -7.5, 4.5)
        C.shot(S, 0.0, [moko, nubi], size="medium", height="chest", az=15, move="push")
        C.shot(S, 1.5, mellow, size=0.45, height="chest", az=-80, move="hold", follow=True)
        return S
    cuts = (([moko, nubi, lolo, mellow], "wide", "chest", 0), ([moko, nubi], "medium", "chest", 20),
            (nubi, "close", "chest", -30), (mellow, "close", "chest", 25), (moko, 0.42, "chest", 90),
            ([moko, nubi, lolo, mellow], "wide", "high", 40), ([lolo, mellow], "medium", "chest", 10))
    for i, (sub, size, h, az) in enumerate(cuts):
        C.shot(S, i / 24, sub, size=size, height=h, az=az, move="hold")
    return S
