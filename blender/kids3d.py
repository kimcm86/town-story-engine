"""Blender side of the sculpted kids characters ("style": "kids3d", built by tools/kids_3d.py).

load() appends assets/avatars_classic/<name>/character.blend and returns the same rig dict as
rbx_import.import_avatar: joint empties named by R6 part (the renderer keys rotations on them), and the
armature's bones copy those empties, so nothing else in the renderer has to know about bones.

Faces: there are no face pictures. FaceCtl turns the per-frame expression names of a bake into eyelid
rotations, eyebrow poses and mouth shape-key values (smoothed over a few frames, with automatic blinks).
"""
import math
import os
import zlib

import bpy
from mathutils import Euler, Vector

PARTS = ["Torso", "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg"]
JOINTS = False       # the renderer sets this when the bake bends elbows / knees: load() then adds them (kids_joints.py)

# expression -> (upper lid, lower lid, lid tilt, brow lift, brow tilt, close, wide, smile, sad, o)
#   lids: elevation of the lid edge in degrees (upper 52 = open, lower -58 = open; equal = shut)
#   tilt: + = angry (inner end down), - = sad;  mouth values are shape-key weights (the mesh rest = open)
N = (50, -58, 0, 0.0, 0, 1.0, 0.0, 0.75, 0.0, 0.0)
EXPR = {
    "neutral": N,
    # the resting face (standing, listening, a wave, a hug): a CLOSED smile since 2026-12-23 (mouths are shut unless
    # a friend talks or laughs). "happy_open" is the soft open smile "happy" used to be, for a scene that asks for it.
    "happy": (50, -40, 0, 0.03, -4, 1.0, 0.0, 1.0, 0.0, 0.0),
    "happy_open": (50, -40, 0, 0.03, -4, 0.3, 0.0, 1.0, 0.0, 0.0),
    "joy": (40, 42, 0, 0.05, -6, 0.0, 0.7, 1.1, 0.0, 0.0),
    "grin": (38, 40, 0, 0.04, -4, 0.55, 0.0, 1.3, 0.0, 0.0),
    # big laugh with the eyes OPEN (running, playing, swinging): wide laughing mouth, bright eyes, the lower
    # lid pushed up a little by the cheeks, brows up. "joy" / "grin" shut the eyes: short laughs only.
    "joy_open": (56, -30, 0, 0.09, -8, 0.0, 0.75, 1.15, 0.0, 0.0),
    "grin_open": (52, -34, 0, 0.07, -5, 0.5, 0.0, 1.3, 0.0, 0.0),
    # "very, very wide" (film 3, CEO 2026-12-25): joy_open's eyes with the extra mouth key "big" on top (core/acting.py sends how much);
    # a friend whose model has no such key shows joy_open. Mellow only, one second, one line of the film.
    "big_joy": (56, -30, 0, 0.09, -8, 0.0, 0.75, 1.15, 0.0, 0.0),
    # the moment of a happy surprise (party popper): the open-eyed laugh, and the eyes never blink while it shows
    "pop_joy": (58, -30, 0, 0.1, -8, 0.0, 0.8, 1.15, 0.0, 0.0),
    "talk": (50, -52, 0, 0.02, 0, 0.1, 0.0, 0.45, 0.0, 0.15),
    "sad": (38, -54, -24, 0.05, -26, 1.0, 0.0, 0.0, 1.0, 0.0),          # corners well down
    "cry": (-6, -3, -14, 0.0, -22, 0.2, 0.3, 0.0, 1.0, 0.0),
    "sob": (-6, -3, -14, 0.0, -22, 0.0, 0.8, 0.0, 0.9, 0.0),
    "teary": (40, -40, -14, 0.02, -20, 0.9, 0.0, 0.0, 0.9, 0.0),
    "shock": (78, -72, 0, 0.12, 0, 0.0, 0.3, 0.0, 0.0, 1.0),
    "scream": (78, -72, 0, 0.12, -6, 0.0, 1.2, 0.0, 0.2, 0.2),
    "terror": (78, -72, -8, 0.1, -14, 0.0, 0.8, 0.0, 0.6, 0.3),
    "worried": (46, -52, -16, 0.06, -22, 0.85, 0.0, 0.0, 0.7, 0.2),
    "angry": (36, -46, 26, -0.04, 28, 1.0, 0.0, 0.0, 0.5, 0.45),       # tight, short, flat
    "furious": (38, -46, 28, -0.04, 30, 0.0, 0.7, 0.0, 0.8, 0.0),
    "smug": (22, -40, 4, 0.0, 6, 1.0, 0.0, 1.2, 0.0, 0.0),
    "sus": (20, -26, 8, -0.03, 8, 1.0, 0.0, 0.0, 0.3, 0.0),
    "love": (46, -30, 0, 0.05, -6, 0.0, 0.3, 1.1, 0.0, 0.0),
    "blushing": (38, 40, 0, 0.03, -6, 1.0, 0.0, 1.0, 0.0, 0.0),
    "sleep": (-22, -19, 0, -0.02, -4, 1.0, 0.0, 0.3, 0.0, 0.0),
    "dizzy": (24, -30, -6, 0.04, -10, 0.3, 0.0, 0.0, 0.4, 0.6),
    "pain": (0, 4, 8, -0.05, 12, 0.3, 0.3, 0.0, 0.9, 0.0),
    "evil": (26, -34, 16, -0.06, 20, 1.0, 0.0, 1.2, 0.0, 0.0),
    "blank": (40, -50, 0, 0.0, 0, 1.0, 0.0, 0.1, 0.1, 0.0),
    "confused": (44, -50, -6, 0.06, -10, 0.8, 0.0, 0.0, 0.3, 0.5),
    # acting kit (2026-12-22, bounce/core/acting.py): soft kid-safe faces for lids-and-brows acting
    "halflid": (30, -48, 0, 0.0, 0, 1.0, 0.0, 0.6, 0.0, 0.0),           # half-lidded, calm
    # the in-betweens of the automatic blink on the calm smile (a quarter, half, three quarters, shut), for the
    # model check sheets only (bounce/scenes/bomi_trunk.py): a blink must not make anything pop up under the eye
    "blink25": (35.5, -31.25, 0, 0.03, -4, 1.0, 0.0, 1.0, 0.0, 0.0),
    "blink50": (21.0, -22.5, 0, 0.03, -4, 1.0, 0.0, 1.0, 0.0, 0.0),
    "blink75": (6.5, -13.75, 0, 0.03, -4, 1.0, 0.0, 1.0, 0.0, 0.0),
    "blink100": (-8.0, -5.0, 0, 0.03, -4, 1.0, 0.0, 1.0, 0.0, 0.0),
    "wide": (66, -66, 0, 0.09, -2, 1.0, 0.0, 0.5, 0.0, 0.0),            # eyes wide open, mouth still shut
    "surprise": (68, -68, 0, 0.12, -3, 0.0, 0.15, 0.1, 0.0, 0.9),       # wide eyes + round open mouth (gentle shock)
    "concern": (44, -52, -12, 0.07, -24, 1.0, 0.0, 0.0, 0.45, 0.0),     # worry: inner brow ends up, small frown
    "worried_open": (52, -56, -12, 0.09, -24, 0.45, 0.0, 0.0, 0.35, 0.35),      # worry with a small open mouth (film 3, line 2): existing keys only
    "worried_talk": (54, -58, -12, 0.10, -24, 0.05, 0.15, 0.0, 0.2, 0.45),      # a worried call
    "determined": (42, -42, 12, -0.03, 20, 1.0, 0.0, 0.55, 0.0, 0.0),   # brows down in the middle, firm small smile
    "shy": (28, -34, -4, 0.03, -10, 1.0, 0.0, 0.95, 0.0, 0.0),          # half lids, cheeks up, closed smile
    "proud": (36, -34, 0, 0.06, -4, 1.0, 0.0, 1.25, 0.0, 0.0),          # pleased closed smile, brows up
    "relief": (34, -40, -4, 0.05, -12, 0.45, 0.0, 0.8, 0.0, 0.1),       # soft eyes, loose open smile
}
EXPR = {k: ((v[0] + 10 if v[0] >= 44 else v[0]),) + v[1:] for k, v in EXPR.items()}   # open eyes: lid well up
EXPR.update({       # film 4 (sleepy friends, 2026-12-26): final numbers, nothing added to the lids
    "asleep": (-22, -19, 0, 0.05, -10, 1.0, 0.0, 0.5, 0.0, 0.0),        # "sleep" with the brows up on the forehead
    "sleepy": (11, -42, -10, 0.09, -22, 1.0, 0.0, 0.45, 0.0, 0.0),      # heavy lids, soft brows, mouth shut
    "yawn": (-22, -17, -6, 0.10, -16, 0.0, 0.9, 0.0, 0.0, 0.35),        # eyes shut, brows up, a round open mouth
    "kind": (66, -44, -8, 0.10, -14, 1.0, 0.0, 1.0, 0.0, 0.0),          # the closed smile with the brows a little up and soft
    # film 5
    "beam": (68, -46, 0, 0.10, 0, 0.0, 0.7, 1.15, 0.0, 0.0),             # a big laugh with wide open eyes, no worry in the brows (Pipo, last picture)
    "delight": (66, -34, 0, 0.07, -2, 0.0, 1.0, 1.4, 0.0, 0.0),           # so happy: cheeks up under the eyes, the mouth wide open (Pipo hears his name)
    "puffed_shut": (62, -48, -3, 0.12, -10, 1.0, 0.0, 0.0, 0.0, 0.0),  # between two breaths: a small shut mouth, brows up
    "puffed_talk": (62, -50, -3, 0.12, -8, 0.05, 0.1, 0.2, 0.0, 0.5),    # out of breath, sweet: brows up, a small round mouth
    "puffed": (62, -48, -3, 0.12, -10, 0.25, 0.0, 0.15, 0.0, 0.35),        # the same after the words: a small round open mouth
    "kind_talk": (66, -44, -8, 0.10, -14, 0.25, 0.0, 0.75, 0.0, 0.1),   # its words
    "sleepy_talk": (11, -42, -10, 0.09, -22, 0.10, 0.0, 0.45, 0.0, 0.15),       # words with the lids still down ("Good morning ...")
    # film 6 (2027-01-02, studio/know-how/faces.md): a line has a FEELING, not only a moving mouth. Each *_talk face has a shut twin for the moment before
    # and after the words and for who listens. Lids: -14 or less = soft, sad corners; the lower lid up = a laugh. One brow higher: sparkly key "one_brow".
    "excited_talk": (84, -30, 0, 0.15, -10, 0.0, 0.5, 1.25, 0.0, 0.0),                  # eyes wide open, cheeks up, brows high
    "curious_talk": (70, -60, 0, 0.11, -16, 0.1, 0.0, 0.2, 0.0, 0.45),                  # level brows: one goes far up with "one_brow" 1.5 to 2
    "amazed_talk": (92, -80, 0, 0.17, -14, 0.0, 0.0, 0.0, 0.3, 1.0),                    # the widest eyes, high brows, a round mouth
    "amused_talk": (62, -25, 0, 0.10, -8, 0.0, 0.7, 1.4, 0.0, 0.0),                     # a laugh in the eyes: the lower lid comes up, the upper one stays open
    "gentle_talk": (56, -42, -18, 0.14, -34, 0.2, 0.0, 1.0, 0.0, 0.05),                 # soft lids, inner brow ends well up, a smile
    "shy_talk": (46, -34, -28, 0.08, -46, 0.35, 0.0, 0.9, 0.0, 0.1),                    # caught and bashful: lids and brows fall outward, a smile
    "proud_talk": (66, -27, 0, 0.15, -8, 0.0, 0.5, 1.4, 0.0, 0.0),                      # brows high, cheeks up, the biggest smile
    "letdown_talk": (40, -56, -34, 0.10, -52, 0.35, 0.0, 0.0, 0.8, 0.15),               # a small, let-down voice: lids and brows fall far outward, no smile
    "curious": (70, -60, 0, 0.11, -16, 1.0, 0.0, 0.45, 0.0, 0.0),                       # the same, listening: shut mouth
    "amazed": (92, -80, 0, 0.17, -14, 1.0, 0.0, 0.25, 0.0, 0.6),                        # shut mouth, before the words or listening
    "bright": (84, -30, 0, 0.15, -10, 1.0, 0.0, 1.5, 0.0, 0.0),                         # excited, shut mouth
    "amused": (62, -25, 0, 0.10, -8, 1.0, 0.0, 1.5, 0.0, 0.0),                          # shut mouth
    "touched": (64, -34, -18, 0.14, -36, 1.0, 0.0, 1.25, 0.0, 0.0),                     # warm inside: gentle, shut mouth, big smile
    "letdown": (40, -56, -34, 0.10, -52, 1.0, 0.0, 0.0, 0.9, 0.0),                      # shut mouth, corners down
    "gasp": (92, -80, 0, 0.17, -14, 0.0, 0.0, 0.0, 0.3, 1.0),                           # a listener's "oh!": round open mouth, half a second at most
    "shy_smile": (46, -34, -28, 0.08, -46, 1.0, 0.0, 1.3, 0.0, 0.0),                    # shy_talk with a shut, wide smile
    # film 7
    "feel_with": (60, -56, -12, 0.13, -30, 1.0, 0.0, 0.10, 0.18, 0.0),                  # beside a sad friend: inner brow ends up, a small quiet mouth, eyes open and warm
    "heave": (54, -28, 0, 0.09, -3, 1.0, 0.0, 0.0, 0.0, 0.45),                          # a playful big effort: eyes wide open, brows up, lips pressed (the cheeks: shape "cheeks")
    "phew": (64, -50, -2, 0.12, -8, 0.15, 0.0, 0.1, 0.0, 0.55),                         # lets the air out: a small round mouth
    "idea_open": (88, -70, 0, 0.19, -4, 0.0, 0.25, 0.75, 0.0, 0.25),                    # "aha!": the biggest eyes, brows right up, mouth open in a smile
    "laugh_open": (64, -26, 0, 0.11, -6, 0.0, 0.55, 1.2, 0.0, 0.0),                     # a small laugh with open eyes, cheeks up
    # a slow yawn: sleepy, yawn_small, yawn_half, yawn (hold), yawn_half, yawn_small, sleepy; a step every 0.13 s
    "yawn_small": (-22, -18, -2, 0.065, -12, 0.70, 0.27, 0.35, 0.0, 0.105),
    "yawn_half": (-22, -18, -4, 0.08, -13.5, 0.35, 0.585, 0.175, 0.0, 0.23),
})
KEYS = ("close", "wide", "smile", "sad", "o")
GAZE_SIGN = (-1.0, 1.0)     # eyeball turn in the head frame: (about z for "right", about x for "up")
NO_BLINK = ("pop_joy", "big_joy")          # faces that hold the eyes open: no automatic blink on these frames


TALK = 14                   # face values from here on (core/lipsync.py): 5 talk weights, the 5 mouth keys without them, weight of the resting face, teeth


# KIDS_SHAPE="blow=1": shape keys of a friend's own (bomi's lifted trunk "blow") held at a value, for stills and tests.
# A film moves such a key from its motion; until that is wired, this is the only way to show it.
SHAPES = {k: float(v) for k, v in (x.split("=") for x in os.environ.get("KIDS_SHAPE", "").split(",") if x)}


def set_shape(kb, name, v):
    """A model shape at value v (0..1). A shape with in-between keys name_a, name_b (bomi's "blow": the trunk a third
    and two thirds of the way) goes through them in turn, so a curl opens along an arc and not straight across."""
    if name not in kb:
        return
    steps = [kb[n] for n in (name + "_a", name + "_b") if n in kb] + [kb[name]]
    u = max(0.0, min(1.0, v)) * len(steps)
    for i, k in enumerate(steps):
        k.value = max(0.0, 1.0 - abs(u - (i + 1))) if i < len(steps) - 1 else max(0.0, min(1.0, u - i))


class FaceCtl:
    def __init__(self, name, obs, opts=None):
        self.name, self.obs = name, obs
        self.lid_drop = (opts or {}).get("lid_drop", 0.0)      # sleepy-eyed characters: upper lid sits lower
        self.lid_scale = (opts or {}).get("lid_scale", 1.0)    # deep-set eyes show a smaller cap: lid angles shrink
        self.hinge = (opts or {}).get("mouth") == "hinge"      # hinged jaw (tools/k3d_hinge.py): shut = "close" 1
        self.teeth = [ob for k, ob in obs.items() if k.startswith("tooth_")]   # rigid front teeth (sori): open mouth only
        self.track = self.small = None
        self.eye0 = {}                                         # acting kit: rest turn of each eyeball (gaze)
        for sd in "LR":
            if "eye_" + sd in obs and "lidframe_" + sd in obs:
                self.eye0[sd] = (obs["eye_" + sd].rotation_euler.to_quaternion(),
                                 obs["lidframe_" + sd].rotation_euler.to_quaternion())
        self.apply_values(EXPR["neutral"])

    def prepare(self, faces, fps=24, act=None):
        """faces: one expression name (or None) per frame. Builds smoothed values + blinks for every frame.
        act (acting kit, opt-in): per frame None or the finished values from bounce/core/acting.py
        (the 10 face values + wink + gaze right + gaze up); frames that have them are used as they are."""
        if act and any(act):
            base = [list(EXPR.get(f or "neutral", EXPR["neutral"])) for f in faces]
            self.track = [list(a) if a else b for a, b in zip(act, base)]
            if any(a and len(a) > TALK for a in act):          # a talking film (plan key "lips"): small mouths of its own
                import kids_talk
                self.small = kids_talk.add(self.obs)
            return
        n = len(faces)
        tr = [list(EXPR.get(f or "neutral", EXPR["neutral"])) for f in faces]
        for _ in range(2):                         # ease between expressions over a few frames
            tr = [[0.25 * tr[max(i - 1, 0)][k] + 0.5 * tr[i][k] + 0.25 * tr[min(i + 1, n - 1)][k] for k in range(10)]
                  for i in range(n)]
        seed = zlib.crc32(self.name.encode())
        t = 1.2 + (seed % 100) / 60.0
        k = 0
        while t * fps < n - 3:                     # blinks (only while the eyes are open)
            f0 = int(t * fps)
            if any(faces[min(max(f0 + j, 0), n - 1)] in NO_BLINK for j in range(-2, 7)):
                k += 1
                t += 0.5                           # try again a little later
                continue
            for j, a in enumerate((0.55, 1.0, 1.0, 0.45)):
                v = tr[min(f0 + j, n - 1)]
                if v[0] > 30:
                    v[0] += a * (-8 - v[0])
                    v[1] += a * (-5 - v[1])
            k += 1
            t += 2.4 + ((seed >> (k % 16)) % 23) / 10.0
        self.track = tr

    def show(self, face):
        """One still expression (thumbnails, tests)."""
        self.apply_values(EXPR.get(face or "neutral", EXPR["neutral"]))

    def apply(self, i):
        if self.track:
            self.apply_values(self.track[max(0, min(len(self.track) - 1, i))])
        sh_ = getattr(self, "shapes", None)         # model shapes over time (anim.Actor.shape): {key: value} a frame
        sh_ = sh_[max(0, min(len(sh_) - 1, i))] if sh_ else None
        if sh_ and "body" in self.obs and self.obs["body"].data.shape_keys:
            kb = self.obs["body"].data.shape_keys.key_blocks
            for kn_, val_ in sh_.items():
                if kn_ not in SHAPES:
                    set_shape(kb, kn_, val_)

    def lid_lip(self, rim, lid, lf, cap=None, lid_up=None):
        """The face runs up to the eye white (VP 2026-12-29: no piece of its own under the eye).
        Under an open eye a strip of the lower lid showed between the eye white and the face: a round shell, another
        surface than the face, so it kept a shade and an edge of its own whatever paint and light it was given. Now
        the skin ring round the eye (it IS the face there: lit and painted as the face under it) is drawn up over the
        lid: its lip, which otherwise rolls down into the socket, lies on the lid shell and ends at the lid's edge.
        Done each frame, for the lid's angle of that frame; where the lid's edge is below the ring (wide open eye,
        the corners) the ring stays as it is. The same over the upper lid as it comes down (a blink, sleepy eyes:
        it was a dome with a round outline), but there the lip stops short of the edge, so the lash line stays.
        The lip is lit and painted as the face that lay there before the socket was cut (the shut-eye patch).
        Only for a ring the film look has prepared ("lip0")."""
        me = rim.data
        if os.environ.get("K3D_LIDDBG"):
            with open(os.environ["K3D_LIDDBG"], "a") as f_:
                f_.write("LIPDBG %s attrs %s n %d lid %s\n" % (rim.name, sorted(me.attributes.keys()), len(me.vertices), tuple(round(x, 3) for x in lid.rotation_euler)))
        if "lip0" not in me.attributes or "nrm0" not in me.attributes or len(me.vertices) != 96 * 11:
            return
        import numpy as np
        st = self.__dict__.setdefault("_lip", {})
        c = st.get(rim.name)
        if c is None:
            c = st[rim.name] = dict(cap=None, lids=[])
            for ob, sgn, gap in ((lid, 1.0, 0.006), (lid_up, -1.0, -float(os.environ.get("K3D_LIP_LASH", 0.10)))):
                if ob is None or ob.type != "MESH":
                    continue
                v = np.zeros(len(ob.data.vertices) * 3, np.float32)
                ob.data.vertices.foreach_get("co", v)
                v = v.reshape(-1, 3)
                rr = np.linalg.norm(v, axis=1)
                zr = sgn * v[:, 2] / rr
                c["lids"].append((ob, sgn, float(zr.max()) + gap, float(rr.max()), v.astype(float), rr.astype(float)))
            if cap is not None and cap.type == "MESH":               # the face as it was before the socket was cut
                cm = cap.data
                cv = np.zeros(len(cm.vertices) * 3, np.float32)
                cm.vertices.foreach_get("co", cv)
                ln = np.zeros(len(cm.loops) * 3, np.float32)
                cm.corner_normals.foreach_get("vector", ln)
                li = np.zeros(len(cm.loops), np.int32)
                cm.loops.foreach_get("vertex_index", li)
                cn = np.zeros((len(cm.vertices), 3))
                np.add.at(cn, li, ln.reshape(-1, 3))
                Mc = np.array(cap.matrix_basis)
                cc_ = None
                ca_ = cm.color_attributes.get("Col")
                if ca_ is not None and ca_.domain == "POINT":
                    cc_ = np.zeros(len(cm.vertices) * 4, np.float32)
                    ca_.data.foreach_get("color", cc_)
                    cc_ = cc_.reshape(-1, 4)
                c["cap"] = (cv.reshape(-1, 3) @ Mc[:3, :3].T + Mc[:3, 3] - np.array(rim.location), cn @ Mc[:3, :3].T, cc_)
        get = lambda nm, m=3: (lambda q: (me.attributes[nm].data.foreach_get("color" if m == 4 else "vector", q), q.reshape(11, 96, m))[1])(np.zeros(96 * 11 * m, np.float32))   # noqa: E731
        P0, N0 = get("lip0").astype(float), get("nrm0").astype(float)
        Mf = np.array(lf.matrix_basis)
        Mi = np.linalg.inv(Mf)
        p5 = (P0[5] + np.array(rim.location)) @ Mi[:3, :3].T + Mi[:3, 3]      # the ring where the lip begins, in the eye's frame
        rad5 = np.linalg.norm(p5, axis=1)
        d5 = p5 / rad5[:, None]
        P, W = P0.copy(), np.zeros((96, 1))
        for ob, sgn, s0, shell, lv, lr in c["lids"]:
            Rl = np.array(ob.rotation_euler.to_matrix())
            n = sgn * Rl[:, 2]                                         # across the lid's edge, toward the open eye
            a = d5 @ n
            if sgn > 0 and os.environ.get("K3D_LID_SINK", "0") == "1":
                # the lid's shell far below its edge has no business outside the face: where the eye bulges out of
                # the face (Duru, Pado) it came through the skin below the ring as a hair-thin arc. Beyond the place
                # where the ring's lip begins it is drawn in to just over the eyeball.
                dv = (lv / lr[:, None]) @ Rl.T
                lim = a[np.argmax(dv @ d5.T, axis=1)]
                t = np.clip((lim - float(os.environ.get("K3D_LID_SINK_AT", 0.0)) - lv[:, 2] / lr) / 0.03, 0.0, 1.0)
                t = t * t * (3 - 2 * t)
                rn = lr * (1 - t) + np.minimum(lr, float(os.environ.get("K3D_LID_SINK_R", 1.012))) * t
                ob.data.vertices.foreach_set("co", (lv * (rn / lr)[:, None]).astype(np.float32).ravel())
                ob.data.update()
            t = d5 - a[:, None] * n
            t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
            s0 = max(-0.9, min(0.6, s0))
            dT = s0 * n + math.sqrt(1.0 - s0 * s0) * t                 # on the lid's edge, straight "up the lid" from there
            w = np.clip((s0 - a) / 0.16, 0.0, 1.0)
            w = w * w * (3 - 2 * w)
            for _ in range(3):                                         # (a soft start at the corners of the eye: no fold)
                w = 0.5 * w + 0.25 * (np.roll(w, 1) + np.roll(w, -1))
            w = np.minimum(w[:, None], 1.0 - W)
            ang = np.arccos(np.clip((d5 * dT).sum(1), -1.0, 1.0))
            top = shell * float(os.environ.get("K3D_LIP_TOP", 1.006))
            for j, (u, rad) in enumerate(((0.96, shell * 0.986), (1.0, top), (0.66, top), (0.33, top), (0.10, None))):
                sn = np.maximum(np.sin(ang), 1e-6)
                d = (np.sin((1 - u) * ang) / sn)[:, None] * d5 + (np.sin(u * ang) / sn)[:, None] * dT
                d = np.where((ang < 1e-4)[:, None], d5, d)
                rj = (rad5 + (top - rad5) * min(1.0, u * 2.5)) if j > 1 else rad
                if j in (2, 3) and me.get("lip_full"):             # a lid raised far (Mellow): the straight faces between two rows cut through the round
                    rj = np.maximum(rj, np.minimum(top / np.cos(0.34 * np.minimum(ang, 1.5)), rad5))      # lid, and it looked out as a jagged yellow line under the eye
                pl = (d * np.asarray(rj).reshape(-1, 1)) @ Mf[:3, :3].T + Mf[:3, 3] - np.array(rim.location)
                P[j] += (pl - P0[j]) * w
            W = W + w
            if os.environ.get("K3D_LIDDBG"):
                with open(os.environ["K3D_LIDDBG"], "a") as f_:
                    f_.write("LIPW %s sgn %d s0 %.3f shell %.3f a %.3f..%.3f rad5 %.3f..%.3f w>0.5 %d\n" % (rim.name, sgn, s0, shell, a.min(), a.max(), rad5.min(), rad5.max(), int((w > 0.5).sum())))
            if sgn > 0 and os.environ.get("K3D_LIP_BAND", "0") == "1":
                # where the eye bulges out of the face (Duru, Pado) the lid's shell came through the skin just below
                # the lip as a hair-thin arc: the ring's band is kept on top of the shell there too
                for j in (5, 6, 7, 8, 9):
                    q = (P[j] + np.array(rim.location)) @ Mi[:3, :3].T + Mi[:3, 3]
                    r = np.linalg.norm(q, axis=1)
                    on = ((q / r[:, None]) @ n < s0) & (r < top)
                    q[on] *= (top / r[on])[:, None]
                    P[j][on] = (q @ Mf[:3, :3].T + Mf[:3, 3] - np.array(rim.location))[on]
        w = W
        N = N0.copy()
        if c["cap"] is not None:
            fp = np.vstack([c["cap"][0], P0[6:].reshape(-1, 3)])
            fn = np.vstack([c["cap"][1], N0[6:].reshape(-1, 3)])
            q = P[:5].reshape(-1, 3)
            d2 = ((q[:, None, :] - fp[None, :, :]) ** 2).sum(2)
            k3 = np.argpartition(d2, 3, axis=1)[:, :3]
            w3 = 1.0 / (np.take_along_axis(d2, k3, 1) + 1e-8)
            nf = (fn[k3] * w3[:, :, None]).sum(1)
            nf /= np.linalg.norm(nf, axis=1, keepdims=True) + 1e-12
            nf = nf.reshape(5, 96, 3)
            N[:5] = N[:5] * (1 - w[None]) + nf * w[None]
            N[5] = N[5] * (1 - 0.5 * w) + nf[4] * (0.5 * w)
            N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
            # ... and painted as that face: the skin drawn up to the eye keeps the colour of the place it covers (taken
            # from the ring's own foot it carried the muzzle's cream up under Tali's eye, VP 2026-12-29)
            if c["cap"][2] is not None and "col0" in me.attributes and "Col" in me.color_attributes:
                C0 = get("col0", 4)
                fc = np.vstack([c["cap"][2], C0[6:].reshape(-1, 4)])
                cf = ((fc[k3] * w3[:, :, None]).sum(1) / w3.sum(1, keepdims=True)).reshape(5, 96, 4)
                C = C0.copy()
                C[:5] = C0[:5] * (1 - w[None]) + cf * w[None]
                me.color_attributes["Col"].data.foreach_set("color", C.astype(np.float32).ravel())
        me.vertices.foreach_set("co", P.ravel())
        me.normals_split_custom_set_from_vertices(N.reshape(-1, 3).tolist())
        me.update()

    def lid_face(self, ob, deg):
        """A lower lid that carries the face for a row of angles (tools/soft_lower_lid.py: fn_<k>, fc_<k>) is lit and
        painted as the face that lies under it at this frame's angle, so it never shows as a patch of its own."""
        st = self.__dict__.setdefault("_lidface", {})
        c = st.get(ob.name)
        if c is None:
            c = False
            ang = ob.get("fn_angles")
            me = ob.data
            if ang and all(("fn_%d" % k) in me.attributes for k in range(len(ang))):
                import numpy as np
                def rd(nm, key, m):
                    q = np.zeros(len(me.vertices) * m, np.float32)
                    me.attributes[nm].data.foreach_get(key, q)
                    return q.reshape(-1, m)
                c = dict(ang=np.array(list(ang), float), n=[rd("fn_%d" % k, "vector", 3) for k in range(len(ang))], last=None,
                         c=[rd("fc_%d" % k, "color", 4) for k in range(len(ang))] if "fc_0" in me.attributes else None, np=np)
            st[ob.name] = c
            if os.environ.get("K3D_LIDDBG"):
                with open(os.environ["K3D_LIDDBG"], "a") as f_:
                    f_.write("LIDDBG %s angles %s deg %.1f attrs %s mat %s\n" % (ob.name, bool(c), deg, sorted(k for k in me.attributes.keys() if k[:2] in ("fn", "fc"))[:3], ob.material_slots[0].material.name if ob.material_slots else None))
        if not c or (c["last"] is not None and abs(c["last"] - deg) < 0.02):
            return
        np = c["np"]
        a = c["ang"]
        d = min(max(deg, a[0]), a[-1])
        k = int(min(max(np.searchsorted(a, d) - 1, 0), len(a) - 2))
        t = float((d - a[k]) / (a[k + 1] - a[k]))
        n = c["n"][k] * (1 - t) + c["n"][k + 1] * t
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        me = ob.data
        me.normals_split_custom_set_from_vertices(n.tolist())
        if c["c"] is not None:
            ca = me.color_attributes.get("Col")
            if ca is not None and ca.domain == "POINT":
                ca.data.foreach_set("color", (c["c"][k] * (1 - t) + c["c"][k + 1] * t).ravel())
        me.update()
        c["last"] = deg
        if os.environ.get("K3D_LIDDBG"):
            with open(os.environ["K3D_LIDDBG"], "a") as f_:
                cc_ = (c["c"][k] * (1 - t) + c["c"][k + 1] * t) if c["c"] is not None else None
                m_ = ob.material_slots[0].material
                f_.write("LIDSET %s deg %.1f mat %s users %d B %s attrnodes %s domain %s\n" % (
                    ob.name, deg, m_.name, me.users, None if cc_ is None else np.percentile(cc_[:, 2], [0, 25, 50, 75, 100]).round(2),
                    [(n.attribute_name, n.attribute_type) for n in m_.node_tree.nodes if n.type == "ATTRIBUTE"], me.color_attributes["Col"].domain))

    def apply_values(self, v):
        if os.environ.get("KIDS_GAZE") and len(v) <= 12:      # model checks: KIDS_GAZE="<deg right>,<deg up>" turns the eyeballs
            g_ = [float(x) for x in os.environ["KIDS_GAZE"].split(",")]
            v = list(v[:10]) + [0.0] * (11 - min(len(v), 11)) + [g_[0], g_[1]]
        up, lo, tilt, bz, brot = v[:5]
        if up > 30:
            d_ = self.lid_drop
            if d_ < 0:                             # wide-awake eyes (mellow, -14): the extra opening fades out as the lids
                d_ *= max(0.0, min(1.0, (up - lo - 1.0) / 30.0))   # come together, or a shut-eye laugh never shuts (a white
            up -= d_                               # slit stayed open and the socket ring showed under it)
        if lo > -25 and up > lo:                   # a laugh that shuts the eyes pushes the lower lid up: the upper lid must
            r_ = min(1.0, (lo + 25) / 30.0)        # come down to meet it, or an arc of white stays above it for a frame or
            lo = min(lo, -5.0)                     # two (nubi, 2026-12-24)
            up += r_ * (lo - up)
        up, lo = up * self.lid_scale, lo * self.lid_scale
        wink = v[10] if len(v) > 10 else 0.0       # acting kit: + shuts the R eye, - the L eye (0..1)
        for sd, sx in (("L", -1), ("R", 1)):
            o = self.obs
            u_, l_ = up, lo
            w_ = max(0.0, min(1.0, wink * sx))
            if w_ > 0:
                u_, l_ = u_ + w_ * (-8 * self.lid_scale - u_), l_ + w_ * (-5 * self.lid_scale - l_)
            l_ = min(l_, u_ + 3)                   # the lower lid never passes the upper one
            # lids met, or all but met (under 7 degrees a hairline of white stayed for one frame of a blink): show the
            shut = l_ >= u_ - 7 and "cap_L" in o   # smooth shut-eye patch instead
            for nm in ("eye_", "lidU_", "lidD_", "rim_"):
                if nm + sd in o:
                    o[nm + sd].hide_render = shut
            for nm in ("cap_", "capline_"):
                if nm + sd in o:
                    o[nm + sd].hide_render = not shut
            o["lidU_" + sd].rotation_euler = (math.radians(u_), math.radians(-sx * tilt), 0)
            o["lidD_" + sd].rotation_euler = (math.radians(l_), math.radians(-sx * tilt * 0.3), 0)
            self.lid_face(o["lidD_" + sd], l_)
            if not shut and ("rim_" + sd) in o and ("lidframe_" + sd) in o:
                self.lid_lip(o["rim_" + sd], o["lidD_" + sd], o["lidframe_" + sd], o.get("cap_" + sd),
                             o.get("lidU_" + sd) if os.environ.get("K3D_LIP_UP", "0") == "1" else None)
            b = o["brow_" + sd]
            base = b["base"]
            b.location = (base[0], base[1], base[2] + bz)
            b.rotation_euler = (0, math.radians(-sx * brot), 0)
            if len(v) > 12 and sd in self.eye0:    # acting kit: the eyeball turns (deg to the friend's right, up)
                q0, ql = self.eye0[sd]
                g = Euler((math.radians(v[12] * GAZE_SIGN[1]), 0.0, math.radians(v[11] * GAZE_SIGN[0])), "XYZ").to_quaternion()
                o["eye_" + sd].rotation_euler = (ql.inverted() @ g @ ql @ q0).to_euler()
        kb = self.obs["body"].data.shape_keys.key_blocks
        talk = v[TALK:] if len(v) > TALK and self.small else None      # (core/lipsync.py, kids_talk.py)
        small = bool(talk and self.small.set(talk[:5], talk[5:10]))
        if small:                                   # the shut face under it, as it was made
            v = v[:5] + [1.0, 0.0, 0.0, 0.0, 0.0] + v[10:TALK]
        big = v[13] if len(v) > 13 and "big" in kb else 0.0     # acting kit: how much of the very big mouth shows (0..1)
        for kname, val in zip(KEYS, v[5:]):
            kb[kname].value = val * (1.0 - big) if big else val
        if "big" in kb:
            kb["big"].value = big
        if "yawn" in kb:                            # a friend with a yawn mouth of its own (duru_rock): the "yawn" face turns it fully on
            kb["yawn"].value = max(0.0, min(1.0, v[6] / 0.9)) * max(0.0, min(1.0, v[9] / 0.35)) * max(0.0, 1.0 - v[5]) * (talk[10] if talk else 1.0)
        for kn_, val_ in SHAPES.items():            # stills and tests: KIDS_SHAPE (below)
            set_shape(kb, kn_, val_)
        if self.teeth:                              # teeth grow in as the mouth opens, gone while it is shut
            t = max(0.0, min(1.0, ((1.0 - v[5]) + v[6] - 0.25) / 0.25))
            t = t * t * (3 - 2 * t)
            if talk:                                # talking: as long as the shape has room for behind the lip
                t = t * talk[10] + talk[11]
            for ob in self.teeth:
                ob.hide_render = t < 0.02
                ob.scale = (max(t, 0.001),) * 3
        cap = self.obs.get("mouthcap")              # fully shut: smooth patch over the lips (the cut mouth hides under it)
        if cap is not None:
            shut_m = v[5] >= 0.97 and v[6] < 0.05
            cap.hide_render = not shut_m
            if "tuck" in kb:
                kb["tuck"].value = 1.0 if shut_m else 0.0
            if shut_m:
                if not self.hinge:                  # the bowl mouth rests open under the patch; the hinged one is shut
                    kb["close"].value = 0.0
                ck = cap.data.shape_keys.key_blocks
                ck["smile"].value, ck["sad"].value, ck["o"].value = v[7], v[8], v[9]
        if "jaw" in kb:                             # hinged jaw (builder K3D_JAW=1): back as the mouth opens
            kb["jaw"].value = 0.0 if (cap is not None and shut_m) else max(0.0, min(1.0, 1.0 - v[5]))
        ln = self.obs.get("mouthline")              # the drawn smile line: only while the mouth is shut
        if ln is not None:
            lk = ln.data.shape_keys.key_blocks
            t = 0.0 if small else max(0.0, min(1.0, (v[5] - 0.7) / 0.28))
            lk["hide"].value = 1.0 - t * t * (3 - 2 * t)
            if big:                                 # the folded-away line still showed deep in the very big mouth, close by
                ln.hide_render = True
            lk["smile"].value, lk["sad"].value, lk["o"].value = v[7], v[8], v[9]


def load(avatar_dir, name, data):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    with bpy.data.libraries.load(os.path.join(avatar_dir, data.get("blend", "character.blend"))) as (src, dst):
        names = list(src.objects)
        dst.objects = list(src.objects)
    obs = dict(zip(names, dst.objects))
    for base, ob in obs.items():
        col.objects.link(ob)
        ob.name = "%s_%s" % (name, base)

    def empty(nm, size=0.3):
        e = bpy.data.objects.new(nm, None)
        e.empty_display_size = size
        col.objects.link(e)
        return e

    def proxy(nm, lo, hi, origin, joint, pivot):
        """An invisible stand-in (corner points only) so code that reads a part's bound_box keeps working."""
        me = bpy.data.meshes.new(nm)
        o = Vector(origin)
        me.from_pydata([tuple(Vector((x, y, z)) - o) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])
                        for z in (lo[2], hi[2])], [], [])
        ob = bpy.data.objects.new(nm, me)
        col.objects.link(ob)
        ob.parent = joint
        ob.location = o - Vector(pivot)
        return ob

    root = empty(name + "_root", 1.0)
    piv = data["pivots"]
    rig = obs["rig"]
    rig.parent = root
    joints, parts = {}, {}
    for pn in PARTS:
        j = empty("%s_%s_joint" % (name, pn))
        if pn == "Torso":
            j.parent, j.location = root, piv[pn]
        else:
            j.parent, j.location = joints["Torso"], Vector(piv[pn]) - Vector(piv["Torso"])
        joints[pn] = j
        c = rig.pose.bones[pn].constraints.new("COPY_TRANSFORMS")      # the bone follows its joint empty
        c.target = j
        lo, hi = data["boxes"][pn]
        origin = [(a + b) / 2 for a, b in zip(lo, hi)]
        if pn == "Right Arm":                      # hand props hang from this box's lowest point = the fist
            fx, fy, fz = data["fist"]
            lo, hi, origin = (fx - 0.2, fy - 0.2, fz), (fx + 0.2, fy + 0.2, fz + 0.9), (fx, fy, fz + 0.45)
        parts[pn] = proxy("%s_%s" % (name, pn), lo, hi, origin, j, piv[pn])
    for pn, e in data.get("extra_bones", {}).items():      # more joints than the six ("Shell" of duru_rock): only friends that have them
        j = empty("%s_%s_joint" % (name, pn))
        j.parent, j.location = joints[e["parent"]], Vector(e["pivot"]) - Vector(piv.get(e["parent"]) or data["extra_bones"][e["parent"]]["pivot"])
        joints[pn] = j
        rig.pose.bones[pn].constraints.new("COPY_TRANSFORMS").target = j
    for pn in ("Head", "Torso"):                   # rigid pieces (eyes, lids, nose...) are children of these
        a = obs["att_" + pn]
        a.parent, a.location = joints[pn], -Vector(piv[pn])
    rig_ = dict(root=root, joints=joints, parts=parts, collection=col, height=data.get("height", 1.0),
                type="R6", root_part="Torso", data=data, face_ctl=FaceCtl(name, obs, data.get("face")))
    if JOINTS:                                     # elbows, knees, ankles, soft ears / tails: only when asked for
        import kids_joints
        kids_joints.add(rig_, obs, col, name, data, flops=JOINTS != "noflop" and not data.get("extra_bones"))      # (duru_rock keys his own tail)
    return rig_
