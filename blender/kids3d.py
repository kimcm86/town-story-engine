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

    def apply_values(self, v):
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
