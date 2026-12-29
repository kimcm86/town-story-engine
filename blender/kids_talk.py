"""Small talking mouths (oo, oh, f/v, the slit, ee) for any kids friend, made from its own model when a talking film is drawn.

The five face keys (close, wide, smile, sad, o) were made for faces, not for speech: "o" on a half shut mouth gave a crumpled
opening, a tongue in front of the lower lip and, on sori, teeth outside the mouth (lips, lining and tongue are one piece and tear
when they are drawn small). So for the small shapes the friend keeps the smooth shut face of the resting face, and a little mouth
of its own lies on it. Open shapes (ah, eh) and shut lips stay the friend's own.
Nothing is stored: model files stay as they are, and films without talk weights never come here.

blender/kids3d.py calls add() when the baked face values carry talk weights (bounce/core/lipsync.py, plan key "lips")."""
import bpy  # noqa: F401
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

NAMES = ("OO", "OH", "F", "S", "EE")
#        half width: studs, or share of the friend's own mouth ("w"); half height in studs; mouth line made straight
SPEC = {
    "OO": dict(hw=0.110, hh=0.095, flat=1.0),
    "OH": dict(hw=0.165, hh=0.120, flat=0.9),
    "F": dict(w=0.72, hh=0.004, flat=0.5),
    "S": dict(w=0.74, hh=0.028, flat=0.4),
    "EE": dict(w=1.00, hh=0.045, flat=0.1),
}


def _s(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _co(ob, key=None):
    d = ob.data.shape_keys.key_blocks[key].data if key else ob.data.vertices
    a = np.empty(len(d) * 3)
    d.foreach_get("co", a)
    return a.reshape(-1, 3)


def _surface(pts, step=0.02, soft=0.05):
    """y of the front skin at any (x, z): the points on a grid, evened out, holes filled from their neighbours"""
    x0, z0 = pts[:, 0].min() - 0.1, pts[:, 2].min() - 0.1
    nx, nz = int((pts[:, 0].max() + 0.1 - x0) / step) + 2, int((pts[:, 2].max() + 0.1 - z0) / step) + 2
    i, j = np.round((pts[:, 0] - x0) / step).astype(int), np.round((pts[:, 2] - z0) / step).astype(int)
    A, N = np.zeros((nx, nz)), np.zeros((nx, nz))
    np.add.at(A, (i, j), pts[:, 1])
    np.add.at(N, (i, j), 1.0)
    A, N = np.where(N > 0, A / np.maximum(N, 1), 0.0), (N > 0) * 1.0

    def blur(g, sg):
        r = int(3 * sg / step)
        w = np.exp(-0.5 * (np.arange(-r, r + 1) * step / sg) ** 2)
        for ax in (0, 1):
            g = np.apply_along_axis(lambda m: np.convolve(np.pad(m, r), w, "same")[r:-r], ax, g)
        return g
    out, have = np.zeros_like(A), np.zeros(A.shape, bool)
    for sg in (soft, 2 * soft, 4 * soft, 12 * soft):             # the finest blur that has points under it
        n, v = blur(N, sg), blur(A * N, sg)
        ok = (n > (4.0 if sg == soft else 0.5)) & ~have
        out[ok] = (v / np.maximum(n, 1e-9))[ok]
        have |= ok
    out = blur(out * have, soft) / np.maximum(blur(have * 1.0, soft), 1e-9)

    def f(x, z):
        u, w = np.clip((x - x0) / step, 0, nx - 1.001), np.clip((z - z0) / step, 0, nz - 1.001)
        i, j = u.astype(int), w.astype(int)
        u, w = u - i, w - j
        return (out[i, j] * (1 - u) + out[i + 1, j] * u) * (1 - w) + (out[i, j + 1] * (1 - u) + out[i + 1, j + 1] * u) * w
    return f


def add(obs):
    body, line, cap = obs["body"], obs.get("mouthline"), obs.get("mouthcap")
    if line is None or cap is None:
        return None
    V = _co(body, "Basis")
    D = _co(body, "close") - V
    L, P = _co(line, "Basis"), _co(cap, "Basis")
    W = float(L[:, 0].max()) - 0.02
    fit = np.polyfit(np.abs(L[:, 0]) ** 2, L[:, 2], 2)              # the smile line, as a curve of x
    zl = lambda x: np.polyval(fit, np.minimum(np.abs(x), W * 1.15) ** 2)      # noqa: E731
    z0, y0 = float(zl(0.0)), float(L[:, 1].max())
    near = np.nonzero((V[:, 1] > y0 - 0.75) & (np.abs(V[:, 0]) < W + 0.9) & (np.abs(V[:, 2] - z0) < 0.75))[0]
    v, d = V[near], D[near]
    shut = v + d                                                    # front skin round the patch, on a grid: the foremost point of each cell
    cell = {}
    for i, (a, b) in enumerate(zip(np.round(shut[:, 0] / 0.05).astype(int), np.round(shut[:, 2] / 0.05).astype(int))):
        if (a, b) not in cell or shut[i, 1] > shut[cell[(a, b)], 1]:
            cell[(a, b)] = i
    rim = np.array([shut[i] for i in cell.values()])
    lo, hi = P.min(0), P.max(0)
    out = (rim[:, 0] < lo[0]) | (rim[:, 0] > hi[0]) | (rim[:, 2] < lo[2]) | (rim[:, 2] > hi[2])
    skin = _surface(np.concatenate([P, rim[out]]))
    print("[kids_talk] %s: small mouths, own mouth %.2f wide" % (body.name, 2 * W))
    return SmallMouth(obs, W, zl, z0, skin)


#               half width, half height, how straight          (of the friend's own mouth where the face keys draw it: ah, eh)
class SmallMouth:
    """An ellipse along the skin of the shut face, dark red inside, the tongue low in it. Its size is set anew in every frame, so
    shapes flow into each other."""
    RINGS, SEG = 14, 56

    def __init__(self, obs, W, zl, z0, skin):
        self.W, self.zl, self.z0, self.skin = W, zl, z0, skin
        cap = obs["mouthcap"]
        self.patch = BVHTree.FromPolygons([tuple(q) for q in _co(cap, "Basis")], [tuple(q.vertices) for q in cap.data.polygons])
        tongue = np.array([0.62, 0.16, 0.20])                       # (a pale one looked like a row of teeth)
        big = 1.0 + 0.55 * max(0.0, W - 0.30) / 0.4
        self.spec = []
        for n in NAMES:
            s = SPEC[n]
            self.spec.append((s["hw"] * big if "hw" in s else W * s["w"], max(0.016, s["hh"] * (0.5 + 0.5 * big)), s["flat"]))
        self.open, self.shut = (0.85 * W, 0.12, 0.3), (0.8 * W, 0.0, 0.2)
        r = np.linspace(0, 1, self.RINGS)[1:]
        th = np.linspace(0, 2 * np.pi, self.SEG, endpoint=False)
        self.u = np.append(0.0, np.outer(r, np.cos(th)).ravel())
        self.w = np.append(0.0, np.outer(r, np.sin(th)).ravel())
        rr = np.append(0.0, np.repeat(r, self.SEG))
        f = [(0, 1 + k, 1 + (k + 1) % self.SEG) for k in range(self.SEG)]
        for i in range(len(r) - 1):
            a, b = 1 + i * self.SEG, 1 + (i + 1) * self.SEG
            f += [(a + k, b + k, b + (k + 1) % self.SEG, a + (k + 1) % self.SEG) for k in range(self.SEG)]
        me = bpy.data.meshes.new("talkmouth")
        me.from_pydata([(0, 0, 0)] * len(self.u), [], f)
        me.polygons.foreach_set("use_smooth", [True] * len(f))
        deep_, lip = np.array([0.125, 0.004, 0.014]), np.array([0.21, 0.012, 0.028])
        c = deep_ + (lip - deep_) * _s(0.55, 1.0, rr)[:, None]
        t = _s(1.02, 0.90, np.hypot(self.u / 0.72, (self.w + 1.0) / 0.78)) * _s(1.0, 0.94, rr)
        self.t, self.dark, self.pink = t[:, None], c, tongue * (0.80 + 0.2 * _s(-1.0, -0.4, self.w))[:, None]
        me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[c, np.ones(len(c))].ravel())
        m = bpy.data.materials.new("talkmouth")
        m.use_nodes = True
        m["toon"] = True                                            # (toonlib leaves it as it is)
        bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        at = m.node_tree.nodes.new("ShaderNodeVertexColor")
        at.layer_name = "Col"
        m.node_tree.links.new(at.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.6
        m.diffuse_color = (0.20, 0.01, 0.03, 1.0)                    # the grey video draws this one
        me.materials.append(m)
        self.ob = bpy.data.objects.new(cap.name.replace("mouthcap", "talkmouth"), me)
        cap.users_collection[0].objects.link(self.ob)
        self.ob.parent, self.ob.location = cap.parent, cap.location
        self.ob.color = (0.2, 0.01, 0.03, 1.0)
        self.ob.hide_render = True

    def set(self, own, left):
        """own: weights of the five shapes, the others: the face's shut mouth (left[0] = close) or an open one. -> is it shown?"""
        k = sum(own)
        self.ob.hide_render = k < 0.5
        if k < 0.5:
            return False
        shut = min(1.0 - k, max(0.0, left[0]))
        hw, hh, flat = (sum(o * s[i] for o, s in zip(own, self.spec)) + shut * self.shut[i] + max(0.0, 1 - k - shut) * self.open[i] for i in range(3))
        x = hw * self.u
        z = self.zl(x) - flat * (self.zl(x) - self.z0) + hh * self.w
        hit = [self.patch.ray_cast(Vector((a, 9.0, b)), Vector((0, -1, 0)))[0] for a, b in zip(x, z)]
        y = np.array([h.y if h else g for h, g in zip(hit, self.skin(x, z))]) + 0.014
        t = self.t * _s(0.035, 0.065, hh)                           # a slit shows no tongue
        self.ob.data.color_attributes["Col"].data.foreach_set("color", np.c_[self.dark * (1 - t) + self.pink * t, np.ones(len(x))].ravel())
        self.ob.data.vertices.foreach_set("co", np.c_[x, y, z].ravel())
        self.ob.data.update()
        return True
