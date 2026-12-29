"""The giant cookie's chocolate chips, placed BY HAND (no Blender here). render/proplib.py builds them and
studio/know-how/props-tools/hill/cookie_faces.py draws them flat, turned in 30 degree steps, to look for faces.

Why by hand (VP, 2026-12-25): chips scattered by a random seed kept making faces: two chips of about one size side
by side, with a third between or below them, read as two eyes and a nose or a mouth, at SOME angle of a cookie that
rolls. The copyright condition is "no face", so the rule is checked for every pair at every angle (face_risks):

  * chips come in six clearly different sizes; two of one size are never close enough to be a pair of eyes, so
    nothing can stand between or below such a pair (the cookie turns, so "below" would be both sides);
  * uneven clusters: a tight clump of different sizes reads as a clump, not a face;
  * the middle is not empty (an empty middle is the ground a face is read on): one or two chips off-centre.

A chip: (x, y, size, kind, spin_deg) with x, y, size in units of the cookie radius R, kind 0 = flat round drop,
1 = long drop, 2 = soft-cornered chunk. FRONT is the +axis face as built lying (seen from +z), BACK the other face
with the same x, y (so seen from behind it is mirrored)."""
import math
import random

SZ = (0.040, 0.053, 0.070, 0.093, 0.123, 0.163)       # six sizes, each a third bigger than the one before
_0, _1, _2, _3, _4, _5 = SZ

# Two chips of ONE size are always more than 0.85 R apart (too far apart for a pair of eyes); what stands close
# together is always of different sizes.
BIG_FRONT = [
    # the crowded side (upper left): a clump of four sizes
    (-0.44, 0.36, _4, 0, 20), (-0.24, 0.50, _2, 2, 40), (-0.58, 0.16, _0, 1, 100), (-0.20, 0.27, _3, 1, 150),
    # off-centre in the middle: the biggest chip and a small one
    (0.14, -0.10, _5, 0, 0), (0.30, 0.06, _1, 2, 15),
    # the loose side: each the far twin of one above
    (0.45, -0.50, _3, 2, 70), (-0.10, -0.62, _2, 0, 0), (0.30, 0.60, _0, 0, 0),
    (-0.66, -0.02, _1, 1, 10),
]
BIG_BACK = [
    # the crowded side (lower right)
    (0.36, -0.44, _5, 1, 60), (0.56, -0.26, _1, 0, 0), (0.14, -0.34, _3, 2, 30),
    # off-centre in the middle
    (-0.14, 0.10, _4, 2, 80),
    # the loose side
    (-0.30, 0.58, _1, 1, 40), (-0.56, 0.26, _3, 0, 0), (0.10, 0.62, _0, 2, 0), (-0.70, 0.10, _2, 0, 130), (0.32, 0.50, _2, 1, 20),
]
# The rule is loosened HERE, not the placement (coordinator, 2026-12-25): a second person judged the flat sheet and
# asked for the big middle chip of the front to be 20% smaller. That makes it nearly the size of the two size-4
# chips, so the rule names these three (pair, third) sets; they were looked at on the sheet and passed. Any OTHER
# set the rule finds still stops the build.
JUDGED_OK = {}       # EMPTY since 2026-12-25: the three sets waived for a smaller middle chip DID read as a face in
# the K6 render (the rule had been right). Do not waive the rule on a flat sheet alone.

# the hand piece (one face, R = 0.66): three chips of three sizes in one bent row, big to small (three in a
# triangle read as two eyes and a mouth at some angle, whatever their sizes)
PIECE_FRONT = [(-0.24, 0.06, 0.19, 0, 30), (0.10, 0.22, 0.12, 2, 60), (0.36, -0.21, 0.06, 0, 0)]

# very shallow dents (x, y, radius, depth as a part of the thickness): shading only, all of different sizes
DENTS_FRONT = [(0.34, 0.28, 0.16, 0.030), (-0.10, -0.34, 0.22, 0.024), (-0.42, -0.14, 0.12, 0.034), (0.44, -0.08, 0.10, 0.026)]
DENTS_BACK = [(-0.30, -0.10, 0.20, 0.026), (0.26, 0.20, 0.13, 0.034), (-0.08, 0.42, 0.10, 0.028), (0.10, -0.62, 0.15, 0.024)]


def grains(seed, n, rmax=0.80):
    """Small baked crumb grains on a face: (x, y, r) in units of R. Specks, the dough's own colour family; they are a
    twentieth of a chip's darkness and a third of its size, so they cannot make eyes."""
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        a, r = rng.uniform(0, 6.283), rmax * math.sqrt(rng.uniform(0.03, 1.0))
        out.append((r * math.cos(a), r * math.sin(a), rng.uniform(0.012, 0.022)))
    return out


# Mellow's one big bite (2026-12-25, VP decision 2 on the film's grey 1): about 60% of the first one's height (2.14
# studs instead of 3.55: the first looked like a crash, not a mouthful), still five tooth scoops. On the standing
# cookie its middle is at Mellow's mouth (2.8 up when Mellow stands on the same ground), top 3.87 = under the brows
# (4.0), bottom 1.73. The same bite is the first one of the shared cookie, so the two match on a cut.
MELLOW_BITE = dict(width=0.74, depth=1.0, n=5)
BITTEN_ANG = -2.5              # rim angle of the bite on the standing cookie: its middle 3.15 above the ground (was -8.7 =
#                                2.8: beside the standing Mellow it read from the eye to the belly, grey 2)


def bite(ang, width=1.0, depth=1.0, R=3.3, n=None):
    """One mouthful at rim angle ang (deg): a row of round tooth scoops (centre x, y, radius) that follow the rim."""
    n = n or (5 if width >= 0.9 else 3)
    out = []
    for i in range(n):
        u = i - (n - 1) / 2
        a = math.radians(ang) + u * 0.155 * width * (3.3 / R)
        rr = (0.34 if n == 5 else 0.27) * width
        c = R - (0.30 + 0.10 * (1 - abs(u) / ((n - 1) / 2 + 1e-6))) * depth * width      # the middle teeth go deeper
        out.append((c * math.cos(a), c * math.sin(a), rr * (1.0 + 0.25 * depth)))
    return out


def piece_outline():
    """The hand piece's own lumpy outline: a -> radius as a part of R."""
    rng = random.Random(8)
    kn = [rng.uniform(0.74, 1.0) for _ in range(7)]

    def outline(a):
        f = (a % (2 * math.pi)) / (2 * math.pi) * 7
        i = int(f)
        u = f - i
        u = u * u * (3 - 2 * u)
        return kn[i % 7] * (1 - u) + kn[(i + 1) % 7] * u
    return outline


def kept(chips, R, bites=(), outline=None):
    """The chips that are left after the bites (a chip a bite touches is gone with it)."""
    out = []
    for c in chips:
        x, y, m = c[0] * R, c[1] * R, c[2] * R * 0.9
        edge = R * (outline(math.atan2(y, x)) if outline else 1.0)
        if math.hypot(x, y) > edge - m or any(math.hypot(x - bx, y - by) < b + m for bx, by, b in bites):
            continue
        out.append(c)
    return out


def face_risks(chips):
    """-> [(i, j, k)]: chips i and j are 'two eyes' (sizes within 30% of each other, at most 0.85 R apart) and chip k
    sits between them or below / above them (within the pair's own width, in the middle 70% across) = a nose or a
    mouth at some angle of the turning cookie. Empty list = no face by this rule. It is a rule, not an eye: the flat
    sheet still has to be looked at."""
    out = []
    n = len(chips)
    for i in range(n):
        for j in range(i + 1, n):
            (x1, y1, s1), (x2, y2, s2) = chips[i][:3], chips[j][:3]
            d = math.hypot(x2 - x1, y2 - y1)
            if max(s1, s2) / min(s1, s2) >= 1.3 or d > 0.85:
                continue
            ux, uy = (x2 - x1) / d, (y2 - y1) / d
            for k in range(n):
                if k in (i, j):
                    continue
                px, py = chips[k][0] - x1, chips[k][1] - y1
                along, across = (px * ux + py * uy) / d, abs(-px * uy + py * ux) / d
                if 0.15 <= along <= 0.85 and across <= 1.0:
                    out.append((i, j, k))
    return out


def check():
    """Raise if a hand-placed chip set breaks the face rule (called by the builders: a later edit of the tables
    cannot slip a face in unseen)."""
    for name, chips in (("BIG_FRONT", BIG_FRONT), ("BIG_BACK", BIG_BACK), ("PIECE_FRONT", PIECE_FRONT)):
        bad = [b for b in face_risks(chips) if b not in JUDGED_OK.get(name, ())]
        if bad:
            raise ValueError("cookie_chips.%s: face risk at chips %s (see face_risks)" % (name, bad[:3]))
