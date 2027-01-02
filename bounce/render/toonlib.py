"""Cartoon looks for the kids friends (Blender side). Look R&D 2026-12-22, CEO: "ours is close to 3D; try a more
cartoon-like drawing style and compare". A look opts in with the key "toon" (sets.py LOOKS "toon3d", "toon2d");
every other look renders exactly as before (this file is not even imported).

    toon3d  "만화 같은 3D": the same sculpted friends, simplified and exaggerated. Clean smooth surfaces (no
            grain, no weave, no fuzz), stronger body colours, a bigger head, bigger cleaner eyes with a dark
            iris and two crisp highlights, thicker brows, bigger mouth shapes; the set is calmer and paler than
            the friends, a bright front key light, no drifting seeds and no blurred grass in front of the lens.
    toon2d  "그림책 만화": a drawn picture. Two or three flat colour steps per colour (no scene light on the
            friends: the steps come from the surface direction, lit from the upper left of the picture),
            coloured dark outlines of varying width, drawn eyes (flat iris, dark ring, white dots), a flat
            painted set whose only real shadows are the ones the friends drop on the ground.

Outlines (toon2d). Three ways were tried on the CPU (studio/reviews/looks/notes.md has the numbers):
  hull       a second skin, pushed out along the surface and turned inside out, in the line colour ("inverted
             hull", a Solidify modifier). It is geometry, so it moves with the body and cannot flicker. The
             width is painted per point: thicker under and on the shade side, thinner on top and on small parts,
             and it follows the camera distance, so a close-up does not get a rope around the face. USED.
  freestyle  Blender's line renderer. Nicer inner lines, but slow on these dense meshes and lines pop on and off
             between frames.
  edge       edge detection on depth and normals in the compositor: fast, but an even hairline that crawls on
             the round bodies and breaks where two friends overlap.
TOON_OUTLINE=hull|freestyle|edge|none overrides the look (tests).

Per friend: $KIDS_AVATARS/<name>/toon.json if that file is there, else assets/avatars_classic/<name>/toon.json
(beside the approved character.blend, which is never changed) holds the few numbers that are a matter of design: eye size, iris, brows, line colour. A friend
without the file gets DEFAULT, so every sculpted friend works at once.

Entry point: apply(lk, rigs, data, cam) once, after the set, props and actors are built.
"""
import json
import math
import os

import bpy
import numpy as np

import sets as S

HERE = os.path.dirname(os.path.abspath(__file__))
BROW_IN = float(os.environ.get("TOON_BROW_IN", 1.0))   # which way is "into the face" along the brow's own y
ROOT = os.path.dirname(os.path.dirname(HERE))

DEFAULT = {
    "toon3d": dict(head=1.07, eye=1.05, iris=None, iris_k=1.0, pupil=0.50, brow=(1.12, 1.15, 1.55), brow_dark=0.78,
                   sat=1.22, val=0.97, mouth=1.18, lid_open=5.0, brow_lift=1.5),
    "toon2d": dict(head=1.07, eye=1.05, iris=None, iris_k=1.0, pupil=0.52, brow=(1.15, 1.2, 1.75), brow_dark=0.62,
                   sat=1.14, val=1.02, mouth=1.2, lid_open=5.0, brow_lift=1.5, line=None, line_w=1.0),
}
PPS_REF = 105.0          # picture pixels per stud (at 1280 high) at which a line has its nominal width
GROUNDISH = ("grass", "ground", "path", "sand", "floor", "road", "snow", "track", "dapple", "terrain", "hill")
_ST = dict(hulls=[], mode=None)


def _opts(lk):
    t = dict(lk.get("toon") or {})
    if os.environ.get("TOON_OPTS"):
        t.update(json.loads(os.environ["TOON_OPTS"]))
    if os.environ.get("TOON_OUTLINE"):
        t["outline"] = os.environ["TOON_OUTLINE"]
    return t


def _friend_spec(avatar, mode):
    d = dict(DEFAULT[mode])
    p = os.path.join(ROOT, "assets", "avatars_classic", str(avatar), "toon.json")
    alt = os.environ.get("KIDS_AVATARS")           # models not in assets/ yet: their own toon.json wins, if they have one
    if alt and os.path.exists(os.path.join(alt, str(avatar), "toon.json")):
        p = os.path.join(alt, str(avatar), "toon.json")
    if os.path.exists(p):
        j = json.load(open(p, encoding="utf8"))
        d.update(j.get("all") or {})
        d.update(j.get(mode) or {})
    return d


# ------------------------------------------------------------------ small node helpers

def _new(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _val(nt, op, a, b=None, c=None, clamp=False):
    n = _new(nt, "ShaderNodeMath", operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _mixc(nt, fac, a, b, blend="MIX"):
    n = _new(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    for i, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        elif isinstance(v, (tuple, list)):
            n.inputs[i].default_value = tuple(v)
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[2]


def _hsv(nt, col, sat=1.0, val=1.0, hue=0.5):
    n = _new(nt, "ShaderNodeHueSaturation")
    n.inputs["Hue"].default_value = hue
    n.inputs["Saturation"].default_value = sat
    n.inputs["Value"].default_value = val
    if isinstance(col, (tuple, list)):
        n.inputs["Color"].default_value = tuple(col)
    else:
        nt.links.new(col, n.inputs["Color"])
    return n.outputs["Color"]


def _step(nt, x, lo, hi):
    """Smooth step lo..hi (a narrow one = a clean drawn edge that is still anti-aliased and never crawls)."""
    n = _new(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    nt.links.new(x, n.inputs["Value"])
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = lo, hi
    return n.outputs["Result"]


def _ndotl_cam(nt, L):
    """Surface direction against a light fixed in the PICTURE (camera space: x right, y up, z to the viewer)."""
    g = _new(nt, "ShaderNodeNewGeometry")
    vt = _new(nt, "ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="CAMERA")
    nt.links.new(g.outputs["Normal"], vt.inputs["Vector"])
    d = _new(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nt.links.new(vt.outputs["Vector"], d.inputs[0])
    n = math.sqrt(sum(v * v for v in L))
    d.inputs[1].default_value = (L[0] / n, L[1] / n, -L[2] / n)      # shader camera space: +z goes INTO the picture
    return d.outputs["Value"]


def _ndotl_world(nt, L):
    g = _new(nt, "ShaderNodeNewGeometry")
    d = _new(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    nt.links.new(g.outputs["Normal"], d.inputs[0])
    d.inputs[1].default_value = tuple(L)
    return d.outputs["Value"]


def _base_of(m, walk=True):
    """What colours this material: ('attr', name) | ('rgb', (r, g, b, 1)) | ('socket', node output) | None."""
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        return None, None
    for n in nt.nodes:
        if n.type == "ATTRIBUTE" and n.attribute_name == "Col":
            return b, ("attr", "Col")
    inp = b.inputs["Base Color"]
    if inp.is_linked:
        src = inp.links[0].from_socket
        node = src.node
        seen = 0
        while walk and node.type in ("MIX", "MIX_RGB") and seen < 8:              # kids_3d surfaces: walk back to the plain colour
            nxt = None
            for s_ in node.inputs:
                if s_.is_linked and s_.links[0].from_node.type == "RGB":
                    nxt = s_.links[0].from_node
                    break
            if nxt is not None:
                return b, ("rgb", tuple(nxt.outputs[0].default_value))
            lk_ = [s_ for s_ in node.inputs if s_.is_linked and s_.type == "RGBA"]
            if not lk_:
                break
            node = lk_[0].links[0].from_node
            seen += 1
        if node.type == "RGB":
            return b, ("rgb", tuple(node.outputs[0].default_value))
        return b, ("socket", src)
    return b, ("rgb", tuple(inp.default_value))


def _colour_socket(nt, src):
    kind, v = src
    if kind == "attr":
        a = _new(nt, "ShaderNodeAttribute", attribute_name=v)
        return a.outputs["Color"]
    if kind == "rgb":
        r = _new(nt, "ShaderNodeRGB")
        r.outputs[0].default_value = v
        return r.outputs[0]
    return v


def _swap_surface(nt, old_bsdf, new_out):
    """Everything that used the old shader now uses the new one (the haze mix after it stays)."""
    for l in list(old_bsdf.outputs[0].links):
        nt.links.new(new_out, l.to_socket)


# ------------------------------------------------------------------ friends: surfaces

def _surface_3d(m, sp, glossy=False):
    """Clean soft-toy surface: the painted colour, a soft light edge, a faint grain, a dull broad highlight."""
    b, src = _base_of(m)
    if b is None or m.get("toon"):
        return
    nt = m.node_tree
    col = _hsv(nt, _colour_socket(nt, src), sp["sat"], sp["val"])
    lw = _new(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.32
    f = _val(nt, "MULTIPLY", _val(nt, "POWER", lw.outputs["Facing"], 2.2), 0.18, clamp=True)
    col = _mixc(nt, f, col, _mixc(nt, 0.55, col, (1, 1, 1, 1)))
    for l in list(b.inputs["Base Color"].links):
        nt.links.remove(l)
    nt.links.new(col, b.inputs["Base Color"])
    for l in list(b.inputs["Normal"].links):                      # the fur / knit grain stays, but faint
        if l.from_node.type == "BUMP" and not glossy:
            l.from_node.inputs["Strength"].default_value *= sp.get("grain", 0.3)
        else:
            nt.links.remove(l)
    # not plastic (CEO chose this look, 2026-12-23): no clear coat, a broad dull highlight, a little of the velvet
    # edge of the fur; only noses and buttons shine
    r0 = b.inputs["Roughness"].default_value
    sh0 = b.inputs["Sheen Weight"].default_value if "Sheen Weight" in b.inputs else 0.0
    vals = dict(Roughness=0.22 if glossy else min(0.8, max(0.6, r0)))
    vals.update({"Sheen Weight": 0.0 if glossy else 0.15 * sh0, "Subsurface Weight": 0.0,
                 "Coat Weight": 0.25 if glossy else 0.0, "Specular IOR Level": 0.5 if glossy else 0.2})
    for k, v in vals.items():
        if k in b.inputs:
            b.inputs[k].default_value = v
    m["toon"] = "3d"


def _flat_tones(nt, col, sp, L=(-0.42, 0.62, 0.66), edge=0.03, shade=(0.84, 0.76, 0.93), deep=(0.72, 0.64, 0.88),
                t1=-0.10, t2=-0.70):
    """Three flat steps of one colour: light, shade, deep shade. The step edges are 3 % wide (anti-aliased)."""
    col = _hsv(nt, col, sp.get("sat", 1.0), sp.get("val", 1.0))
    d = _ndotl_cam(nt, L)
    sh = _hsv(nt, _mixc(nt, 1.0, col, shade + (1,), "MULTIPLY"), 1.12, 1.0)
    dp = _hsv(nt, _mixc(nt, 1.0, col, deep + (1,), "MULTIPLY"), 1.18, 1.0)
    c = _mixc(nt, _step(nt, d, t2 - edge, t2 + edge), dp, sh)
    return _mixc(nt, _step(nt, d, t1 - edge, t1 + edge), c, col)


def palette(cols, extra=(), kmax=9, rad=0.11, min_share=0.0006):
    """The few real paint colours of a painted mesh (N x 3 linear vertex colours), found by counting: the most
    common colours first, skipping anything close to one already taken and the in-between colours of a soft
    edge. toon2d snaps every point to the nearest of them, so soft airbrushed borders (eye patch, belly,
    blush) become clean drawn shapes. Nothing is stored: it is read from the approved friend at load time."""
    g = np.sqrt(np.clip(np.asarray(cols, np.float64), 0, 1))
    q = np.round(g * 20).astype(np.int64)
    key = q[:, 0] * 441 + q[:, 1] * 21 + q[:, 2]
    uniq, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    cen = np.zeros((len(uniq), 3))
    np.add.at(cen, inv, g)
    cen /= cnt[:, None]
    picked = [np.sqrt(np.clip(np.asarray(e, np.float64), 0, 1)) for e in extra]
    n = len(g)
    for i in np.argsort(-cnt):
        if cnt[i] < max(10, min_share * n) or len(picked) >= kmax:
            break
        c = cen[i]
        if any(np.linalg.norm(c - p_) < rad for p_ in picked):
            continue
        seg = False
        for a in range(len(picked)):
            for b in range(a + 1, len(picked)):
                ab = picked[b] - picked[a]
                t = float(np.dot(c - picked[a], ab) / max(np.dot(ab, ab), 1e-9))
                if 0.04 < t < 0.96 and np.linalg.norm(picked[a] + t * ab - c) < 0.09:
                    seg = True
        if seg and cnt[i] < 0.03 * n:
            continue
        picked.append(c)
    return [tuple(float(v) for v in p_ ** 2) for p_ in picked]


def _snap(nt, col, pal):
    """Shader: the nearest palette colour (compared in a perceptual-ish space: square roots)."""
    if not pal or len(pal) < 2:
        return col
    gm = _new(nt, "ShaderNodeGamma")
    nt.links.new(col, gm.inputs["Color"])
    gm.inputs["Gamma"].default_value = 0.5
    best_c, best_d = None, None
    for p_ in pal:
        dn = _new(nt, "ShaderNodeVectorMath", operation="DISTANCE")
        nt.links.new(gm.outputs["Color"], dn.inputs[0])
        dn.inputs[1].default_value = tuple(math.sqrt(max(0.0, v)) for v in p_)
        d = dn.outputs["Value"]
        if best_c is None:
            r = _new(nt, "ShaderNodeRGB")
            r.outputs[0].default_value = tuple(p_) + (1.0,)
            best_c, best_d = r.outputs[0], d
            continue
        nearer = _val(nt, "LESS_THAN", d, best_d)
        best_c = _mixc(nt, nearer, best_c, tuple(p_) + (1.0,))
        best_d = _val(nt, "MINIMUM", d, best_d)
    return best_c


def _emit(nt, col):
    e = _new(nt, "ShaderNodeEmission")
    nt.links.new(col, e.inputs["Color"])
    return e.outputs[0]


def _surface_2d(m, sp, tones=True, pal=None):
    b, src = _base_of(m)
    if b is None or m.get("toon"):
        return
    nt = m.node_tree
    col = _colour_socket(nt, src)
    if pal and src[0] == "attr":
        col = _snap(nt, col, pal)
    col = _flat_tones(nt, col, sp) if tones else _hsv(nt, col, sp.get("sat", 1.0), sp.get("val", 1.0))
    _swap_surface(nt, b, _emit(nt, col))
    m["toon"] = "2d"
    m["no_haze"] = True


def _line_mat(m_src, sp, name):
    """The outline colour of a surface: its own colour, much darker and a little richer (never black), pulled
    half way to the friend's own line colour so one friend reads as one drawing."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _new(nt, "ShaderNodeOutputMaterial")
    _b, src = _base_of(m_src) if m_src is not None else (None, None)
    if src is None or src[0] == "socket":
        src = ("rgb", (0.3, 0.2, 0.18, 1.0))
    col = _hsv(nt, _colour_socket(nt, src), 1.25, 0.34)
    if sp.get("line"):
        col = _mixc(nt, sp.get("line_mix", 0.55), col, S.hexcol(sp["line"]))
    nt.links.new(_emit(nt, col), out.inputs["Surface"])
    m.use_backface_culling = True
    for attr in ("use_backface_culling_shadow",):
        try:
            setattr(m, attr, True)
        except Exception:
            pass
    m["no_haze"] = True
    m["toon"] = "line"
    return m


def _hull(ob, sp, width, owner=None):
    """Inverted hull on one mesh. Width per point: thick below and on the shade side, thin on top."""
    me = ob.data
    if len(me.polygons) == 0 or ob.modifiers.get("toon_line") or not len(me.materials):
        return
    n = len(me.vertices)
    nrm = np.zeros(n * 3, np.float32)
    try:
        me.vertex_normals.foreach_get("vector", nrm)
    except Exception:
        me.vertices.foreach_get("normal", nrm)
    nrm = nrm.reshape(n, 3)
    # object axes: +x = the friend's left of picture when facing us, +z up. Light comes from the upper left.
    w = 0.62 + 0.38 * np.clip(-0.55 * nrm[:, 2] + 0.35 * nrm[:, 0] + 0.3, 0.0, 1.0) / 1.0
    w = np.clip(w, 0.45, 1.0)
    vg = ob.vertex_groups.new(name="toon_line")
    for lv in np.unique(np.round(w, 2)):
        idx = np.nonzero(np.abs(np.round(w, 2) - lv) < 1e-6)[0]
        vg.add([int(i) for i in idx], float(lv), "REPLACE")
    src = ob.material_slots[0].material if ob.material_slots else None
    line = _line_mat(src, sp, ob.name + "_line")
    me.materials.append(line)
    md = ob.modifiers.new("toon_line", "SOLIDIFY")
    md.thickness = width
    md.offset = 1.0
    md.use_flip_normals = True
    md.use_rim = False
    md.use_even_offset = False
    md.use_quality_normals = False
    md.material_offset = len(me.materials) - 1
    md.vertex_group = "toon_line"
    md.thickness_vertex_group = 0.0
    _ST["hulls"].append((md, width, ob, owner))


# ------------------------------------------------------------------ friends: eyes

def _lin(h):
    return np.array(S.hexcol(h)[:3])


def _sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def eye_image(name, iris, RI, mode, pupil=0.5, size=512):
    """Front view of the eyeball (same layout as tools/kids_3d.py eye_image: u, v = x, z of the unit ball).
    3d: clear white, a rich iris that glows at the bottom, a big dark pupil, two crisp highlights.
    2d: drawn. Flat white, a dark ring, a two-tone iris (dark top, light lower crescent), big dark pupil, two dots.
    Alpha = the highlights (the material shows them at full white whatever the light)."""
    c = _lin(iris)
    v, u = np.mgrid[0:size, 0:size]
    u = (u + 0.5) / size * 2 - 1
    v = (v + 0.5) / size * 2 - 1
    rho = np.hypot(u, v)
    aa = 2.5 / size
    img = np.empty((size, size, 4))
    dark = c * 0.10 + np.array([0.004, 0.004, 0.012])                 # "black" of this eye: a very dark own colour
    RP = pupil * RI
    if mode == "3d":
        img[..., :3] = np.array([0.97, 0.97, 0.985]) * (1 - 0.10 * _sm(0.2, 1.0, v))[..., None]
        t = rho / RI
        glow = _sm(0.55, -1.0, v / RI)
        ir = c[None, None] * (0.42 + 1.05 * glow)[..., None] + 0.12 * (glow ** 3)[..., None]
        ir = ir * (1 - 0.45 * _sm(0.0, 1.0, v / RI))[..., None]         # darker under the lid
        ir = ir * (1 - 0.80 * _sm(0.84, 1.0, t))[..., None] + dark * (0.8 * _sm(0.84, 1.0, t))[..., None]
    else:
        img[..., :3] = np.array([1.0, 1.0, 1.0])
        t = rho / RI
        cres = _sm(-0.02, 0.02, np.hypot(u, v - 0.34 * RI) - 0.80 * RI)   # lower crescent of lighter colour
        ir = (c * 0.55)[None, None] * (1 - cres)[..., None] + (c * 1.25 + 0.06)[None, None] * cres[..., None]
        ring = _sm(0.86 - aa, 0.86 + aa, t)
        ir = ir * (1 - ring)[..., None] + dark * ring[..., None]
    m_iris = 1 - _sm(RI - aa, RI + aa, rho)
    img[..., :3] = img[..., :3] * (1 - m_iris[..., None]) + ir * m_iris[..., None]
    m_pup = 1 - _sm(RP - aa * 1.5, RP + aa * 1.5, rho)
    img[..., :3] = img[..., :3] * (1 - m_pup[..., None]) + dark * m_pup[..., None]
    k = RI / 0.60
    hl = 1 - _sm(0.215 * k - aa, 0.215 * k + aa, np.hypot(u + 0.25 * k, v - 0.27 * k))       # big upper highlight
    hl = np.maximum(hl, 1 - _sm(0.085 * k - aa, 0.085 * k + aa, np.hypot(u - 0.24 * k, v + 0.26 * k)))
    img[..., 3] = hl
    im = bpy.data.images.new(name, size, size, alpha=True)
    im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(np.clip(img, 0, 4).astype(np.float32).ravel())
    return im


def _eye_material(m, iris, RI, mode, sp):
    nt = m.node_tree
    tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if tex is None or b is None or m.get("toon"):
        return
    tex.image = eye_image(m.name + "_toon", iris, RI, mode, sp.get("pupil", 0.5))
    if mode == "2d":
        col = _mixc(nt, tex.outputs["Alpha"], tex.outputs["Color"], (1, 1, 1, 1))
        _swap_surface(nt, b, _emit(nt, col))
        m["no_haze"] = True
    else:
        for k, v in (("Roughness", 0.18), ("Coat Weight", 0.5), ("Coat Roughness", 0.1), ("Specular IOR Level", 0.35)):
            if k in b.inputs:
                b.inputs[k].default_value = v
        # the painted picture carries the eye: most of it glows a little, so the eye never goes grey in shade
        em = _mixc(nt, tex.outputs["Alpha"], _mixc(nt, 0.38, tex.outputs["Color"], (0, 0, 0, 1)), (1.6, 1.6, 1.6, 1))
        for l in list(b.inputs["Emission Color"].links):
            nt.links.remove(l)
        nt.links.new(em, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
    m["toon"] = mode


def _iris_of(m):
    """The iris colour and size of the approved eye, read back from its picture (no design data is stored)."""
    tex = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
    im = tex.image
    n = im.size[0]
    px = np.array(im.pixels[:], np.float32).reshape(n, n, 4)
    row = px[n // 2, :, :3]                                          # the middle row: white, iris, pupil, iris, white
    white = row[2]
    diff = np.abs(row - white).sum(1) > 0.25
    xs = np.nonzero(diff)[0]
    RI = (xs.max() - xs.min() + 1) / n if len(xs) else 0.58
    band = px[int(n * (0.5 - 0.62 * RI / 2)) - 2:int(n * (0.5 - 0.62 * RI / 2)) + 2, n // 2 - 3:n // 2 + 3, :3].reshape(-1, 3)
    c = band.mean(0)                                                 # lower iris: the brightest clean colour
    c = c / max(c.max(), 1e-4) * 0.72
    return c, float(RI)


# ------------------------------------------------------------------ friends: shape and face

def _scale_about(ob, c, s):
    """Scale an object about the point c of its parent's space."""
    from mathutils import Vector
    loc = Vector(ob.location)
    ob.location = Vector(c) + (loc - Vector(c)) * s
    ob.scale = tuple(v * s for v in ob.scale)


def _grow_rim(ob, c, k, lf=None, NR=96, rows=11, reach=0.0):
    """The skin ring round an eye grows with the eye opening, but ALONG the face. (Scaled as a whole about the eye, as
    it was until 2026-12-29, the curved patch came off the face: its outer edge, made to dive under the skin, floated
    over it and showed as a round line beside, above and under every eye, the band inside it stood up as a pouch, and
    its paint no longer lay on the body's paint. CEO: "wrinkles, the friend looks old".)
    The ring carries the face under each of its points ("rest", rows from the lid edge outward). Its inner rows (to
    the lid edge, row 5) move out k times as before; the rows beyond are squeezed into what is left, the outer edge
    stays where it was made. Every point then sits on the face at its new place (found along its own spoke of the
    ring), keeps its own height over the face, and takes the face's direction and paint from there.
    False = not such a ring (the caller scales it the old way)."""
    me = ob.data
    if len(me.vertices) != NR * rows or "rest" not in me.attributes or any(abs(v - 1.0) > 1e-6 for v in ob.scale):
        return False
    from mathutils import Vector
    get = lambda d, key, m: (lambda q: (d.foreach_get(key, q), q.reshape(-1, m))[1])(np.zeros(len(d) * m))   # noqa: E731
    P = get(me.vertices, "co", 3).reshape(rows, NR, 3)
    R0 = get(me.attributes["rest"].data, "vector", 3).reshape(rows, NR, 3)
    ln = get(me.corner_normals, "vector", 3)
    li = np.zeros(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    N = np.zeros((rows * NR, 3))
    np.add.at(N, li, ln)
    N = (N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)).reshape(rows, NR, 3)
    ca = me.color_attributes.get("Col")
    C = get(ca.data, "color", 4).reshape(rows, NR, 4) if ca is not None and ca.domain == "POINT" else None
    cl = np.array(Vector(c) - Vector(ob.location))
    rho = np.linalg.norm(R0 - cl, axis=2)                              # (row, spoke): how far out along the face
    if not np.all(np.diff(rho, axis=0) > 1e-6) or np.any(k * rho[5] >= rho[-1] - 1e-4):
        return False
    new = rho * k
    u = (rho[6:] - rho[5]) / (rho[-1] - rho[5])
    new[6:] = k * rho[5] + u * (rho[-1] - k * rho[5])
    reach = float(os.environ.get("TOON_RIM_REACH", reach))
    if reach:                                                          # toon.json "rim_reach" (Mellow): the hole cut into his head has a jagged edge; on the nose's side three of its
        d = (R0[8] - cl) / (np.linalg.norm(R0[8] - cl, axis=1, keepdims=True) + 1e-12)      # notches looked out past the ring as small dark marks. There the ring reaches this
        q = np.clip((-np.sign(c[0]) * d[:, 0] - 0.35 * d[:, 2] - 0.10) / 0.55, 0, 1)        # share of the way to its old outer edge, softly round the eye
        q = reach * q * q * (3 - 2 * q)
        for j, g in ((7, 0.5), (8, 1.0)):
            new[j] += g * q * (rho[10] - new[j])
        new[9] = np.maximum(new[9], new[8] + 1e-4)
    P2, N2 = np.zeros_like(P), np.zeros_like(N)
    C2 = None if C is None else C.copy()
    for i in range(NR):
        at = lambda A: np.stack([np.interp(new[:, i], rho[:, i], A[:, i, d]) for d in range(A.shape[2])], 1)   # noqa: E731
        P2[:, i] = at(R0) + (P[:, i] - R0[:, i])
        N2[:, i] = at(N)
        if C2 is not None:
            C2[:, i] = at(C)
    N2 /= np.linalg.norm(N2, axis=2, keepdims=True) + 1e-12
    ob.visible_shadow = False                                          # (a skin over the skin: its shadow was a dark line)
    # The ring's inner edge rolls down into the socket and must end UNDER the lid shell. The lids grow less than the
    # opening, so the edge stopped short of them: through the slit the white ball showed as a thin pale line with
    # specks, a finger under the eye white. The three innermost rows go deeper, straight on the way they already go.
    deep = float(os.environ.get("TOON_RIM_DEEP", 1.0))
    off0 = P[0] - R0[0]
    for j, g in enumerate((1.0, 0.6, 0.25)):
        P2[j] += off0 * (g * deep)
    _flat_rim(P, R0, N, P2, N2, C2, foot=-0.4 if me.get("skin_patch") else 1.0)
    me.vertices.foreach_set("co", P2.ravel())
    if C2 is not None:
        ca.data.foreach_set("color", C2.ravel())
    me.normals_split_custom_set_from_vertices(N2.reshape(-1, 3).tolist())
    if os.environ.get("TOON_LIP", "1") != "0":                        # for the face control: the ring as it stands now. Each
        if C2 is not None:
            at_ = me.attributes.get("col0") or me.attributes.new("col0", "FLOAT_COLOR", "POINT")
            at_.data.foreach_set("color", np.ascontiguousarray(C2, np.float32).ravel())
        if reach:
            ob.data["lip_full"] = 1                                    # blender/kids3d.py lid_lip: the lip keeps clear of the round lid
        for nm_, A in (("lip0", P2), ("nrm0", N2)):                   # frame it draws the ring's lip up over the lower lid
            at_ = me.attributes.get(nm_) or me.attributes.new(nm_, "FLOAT_VECTOR", "POINT")     # (blender/kids3d.py: lid_lip)
            at_.data.foreach_set("vector", np.ascontiguousarray(A, np.float32).ravel())
    me.update()
    return True


def _flat_rim(P, R0, N, P2, N2, C2, low=0.006, lip=0.010, foot=1.0):
    """No edge and no shade of its own from the eye white to the cheek (VP 2026-12-29: "faint still fails").
    What still showed under the eyes was the ring's own shape: the lip that rolls from the face down into the socket
    was lit as a lip (its directions turn up to 130 degrees away from the face's), and the band beyond it stood up to
    0.023 over the skin. Now the whole ring is lit and painted as the face under it: the lip rows (0..5) take the
    direction and paint of the first row that lies on the face, the band is no higher than `low`, the lip no higher
    than `lip`. TOON_RIM_FLAT=0 leaves the ring as built (tests)."""
    if os.environ.get("TOON_RIM_FLAT", "1") == "0":
        return
    # (`foot` under 0: a friend with face patches round the eyes, tools/soft_lower_lid.py skin_patches; the ring's
    # last row on the face ends a little under the patch, so the ring has no outer edge at all)
    h = ((P - R0) * N).sum(2)
    low = float(os.environ.get("TOON_RIM_LOW", low))
    for j, lw in ((6, low), (7, low), (8, low * float(os.environ.get("TOON_RIM_FOOT", foot)))):
        P2[j] -= N2[j] * np.maximum(0.0, h[j] - lw)[:, None]
    over = np.maximum(0.0, h[5] - lip)
    P2[5] -= N2[5] * over[:, None]
    for j in range(6):
        N2[j] = N2[7]
        if C2 is not None:
            C2[j, :, :3] = C2[6, :, :3]
    if os.environ.get("TOON_RIM_EDGE", "1") != "0":       # the foot that dives under the face: lit and painted as the
        for j, dz in ((9, 0.02), (10, 0.045)):            # last row on it, and it dives straight down there: across a
            N2[j] = N2[8]                                 # hollow of the face (between Sori's eyes) a slanting foot
            if os.environ.get("TOON_RIM_EDGE", "1") != "slant":      # came back out as a hair-thin line
                P2[j] = P2[8] - N2[8] * dz
            if C2 is not None:
                C2[j, :, :3] = C2[8, :, :3]


def _grow_eyes(obs, s, rim_reach=0.0):
    for sd in "LR":
        lf = obs.get("lidframe_" + sd)
        if lf is None:
            continue
        c = tuple(lf.location)
        lf.scale = tuple(v * s for v in lf.scale)
        ld, bd = obs.get("lidD_" + sd), obs.get("body")
        if ld is not None and bd is not None and bd.material_slots and ld.material_slots and os.environ.get("TOON_LID", "") != "ownmat":
            ld.material_slots[0].material = bd.material_slots[0].material      # the lower lid is face skin: the face's material
            ld.visible_shadow = False
        if os.environ.get("K3D_LIDDBG"):
            with open(os.environ["K3D_LIDDBG"], "a") as f_:
                f_.write("TOONDBG %s lid %s body %s lidmat %s keys %s\n" % (sd, ld and ld.name, bd and bd.name, ld and ld.material_slots[0].material.name, sorted(obs.keys())[:6]))
        for nm in ("rim_", "cap_", "capline_"):
            ob = obs.get(nm + sd)
            if ob is None:
                continue
            if nm == "rim_" and os.environ.get("TOON_RIM", "") == "off":      # (test: the face without its rings)
                ob.scale = (0.0, 0.0, 0.0)
                continue
            if nm == "rim_" and os.environ.get("TOON_RIM", "") != "rigid" and _grow_rim(ob, c, 1.0 + (s - 1.0) * float(os.environ.get("TOON_RIM_K", 1.0)), lf, reach=rim_reach):
                bd = obs.get("body")              # ... and wears the body's own material (it had a twin of its own, made
                if bd is not None and bd.material_slots and ob.material_slots and os.environ.get("TOON_RIM", "") != "ownmat":
                    ob.material_slots[0].material = bd.material_slots[0].material      # like the lids': a shade apart)
                continue
            if nm == "cap_" and os.environ.get("TOON_CAP", "") != "rigid":
                continue                          # the shut-eye patch IS the face there: moved, its paint cut the cheek spot
            _scale_about(ob, c, 1.0 + (s - 1.0) * 2.4)                 # the opening grows faster than the ball


def _test_hide(obs):
    """TOON_HIDE=lidD_,cap_ (tests): those parts of every friend are not drawn (shrunk to nothing)."""
    if os.environ.get("TOON_DBGCOL"):                                 # (test: which piece is where: lid green, ring lip
        for nm, ob in obs.items():                                    # red, ring band blue)
            if ob.type != "MESH" or not nm.startswith(("lidD_", "rim_")):
                continue
            ca = ob.data.color_attributes.get("Col")
            c = np.zeros(len(ca.data) * 4, np.float32)
            ca.data.foreach_get("color", c)
            c = c.reshape(-1, 4)
            if nm.startswith("lidD_"):
                c[:, :3] = (0.0, 0.8, 0.0)
            else:
                c[:6 * 96, :3] = (0.9, 0.0, 0.0)
                c[6 * 96:, :3] = (0.0, 0.0, 0.9)
            ca.data.foreach_set("color", c.ravel())
            ob.data.update()
    for pre in [x for x in os.environ.get("TOON_NOSHADOW", "").split(",") if x]:      # (tests: these parts throw no shadow)
        for nm, ob in obs.items():
            if nm.startswith(pre):
                ob.visible_shadow = False
    for pre in [x for x in os.environ.get("TOON_HIDE", "").split(",") if x]:
        for nm, ob in obs.items():
            if nm.startswith(pre):
                ob.scale = (0.0, 0.0, 0.0)


def _draw_eye_rings(obs, line, upper=1.0):
    """toon2d: the soft skin ring around each eye becomes a drawn line, thicker along the top (the lash)."""
    NR, rows = 96, 11
    for sd in "LR":
        ob = obs.get("rim_" + sd)
        if ob is None or len(ob.data.vertices) != NR * rows or "Col" not in ob.data.color_attributes:
            continue
        a = ob.data.color_attributes["Col"]
        col = np.zeros(NR * rows * 4, np.float32)
        a.data.foreach_get("color", col)
        col = col.reshape(rows, NR, 4)
        ang = 2 * np.pi * np.arange(NR) / NR
        top = np.clip(np.sin(ang) * 1.4 + 0.25, 0.0, 1.0) * upper        # 1 along the upper lid
        for j in range(rows):
            w = np.ones(NR) if j <= 2 else ((top > 0.3).astype(float) if j == 3 else ((top > 0.75).astype(float) if j == 4 else np.zeros(NR)))
            col[j, :, :3] = col[j, :, :3] * (1 - w[:, None]) + np.array(line)[None] * w[:, None]
        a.data.foreach_set("color", col.ravel())
        ob.data.update()


def _wrap_face(fc, sp):
    """Bigger, clearer face shapes for the cartoon looks (the approved expression table itself is untouched)."""
    if fc is None or getattr(fc, "_toon", False):
        return
    k = sp.get("mouth", 1.2)
    lid, bl = sp.get("lid_open", 5.0), sp.get("brow_lift", 1.5)
    orig = fc.apply_values
    try:
        for kb in fc.obs["body"].data.shape_keys.key_blocks:
            kb.slider_max = max(kb.slider_max, 2.0)
    except Exception:
        pass

    def apply_values(v):
        v = list(v)
        if v[0] > 44:
            v[0] += lid                                   # open eyes open a little more
        v[3] = v[3] * bl + (0.02 if v[0] > 44 else 0.0)   # brows travel further
        if (v[6] > 0.4 or v[7] > 1.0) and v[4] <= 0:      # a delighted face: brows raised and rounded, never a frown
            v[4] -= sp.get("joy_brow", 10.0)
            v[3] += 0.02
        op = max(0.0, 1.0 - v[5])                          # how open the mouth is
        v[6] = min(1.6, v[6] * k + 0.22 * op * (k - 1.0) * 5)
        v[7] = min(1.7, v[7] * (1 + (k - 1) * 0.6))
        v[9] = min(1.4, v[9] * k)
        orig(v)

    fc.apply_values = apply_values
    fc._toon = True
    fc.apply_values(list(__import__("kids3d").EXPR["neutral"]))


def friend(rig, name, avatar, mode, opts):
    data = rig.get("data") or {}
    if data.get("style") != "kids3d":
        return
    sp = _friend_spec(avatar, mode)
    sp.update({k[7:]: v for k, v in opts.items() if k.startswith("friend_")})
    obs = {}
    for ob in rig["collection"].objects:
        if ob.name.startswith(name + "_"):
            obs[ob.name[len(name) + 1:]] = ob
    # ---- shape: bigger head, bigger eyes, thicker brows
    rig["joints"]["Head"].scale = (sp["head"],) * 3
    _grow_eyes(obs, sp["eye"], sp.get("rim_reach", 0.0))       # also at 1.0 (Duru): the ring is laid flat on the face and prepared for the lip
    _test_hide(obs)
    if os.environ.get("TOON_EYE_SHADOW", "1" if sp.get("eye_shadow", True) else "0") == "0":
        for nm, ob in obs.items():          # "eye_shadow": false (Pado): the eyeball throws no shadow. On his eye mounds
            if nm.startswith("eye_"):       # it drew a thin dark arc on the skin below the outer side of the eye.
                ob.visible_shadow = False
    for sd in "LR":
        b = obs.get("brow_" + sd)
        if b is not None:
            b.scale = tuple(float(x) for x in os.environ["TOON_BROW"].split(",")) if os.environ.get("TOON_BROW") else tuple(sp["brow"])
            if os.environ.get("TOON_BROW_SHADOW", "1" if sp.get("brow_shadow", True) else "0") == "0":
                b.visible_shadow = False                              # "brow_shadow": false (Sori, Pado): a raised brow
            up = float(os.environ.get("TOON_BROW_UP", sp.get("brow_up", 0.0)))    # threw a grey grainy shade on the skin
            if up and b.type == "MESH" and "base" in b.keys():        # "brow_up": the brow rests higher, in heights of its own
                if "base0" not in b.keys():                           # unscaled shape (a brow made smaller shrinks about
                    b["base0"] = tuple(b["base"])                     # its middle; film 4's look has it higher). "base" is
                zs = [v.co.z for v in b.data.vertices]                # where blender/kids3d.py rests the brow.
                b["base"] = (b["base0"][0], b["base0"][1], b["base0"][2] + up * (max(zs) - min(zs)))
            cut = float(os.environ.get("TOON_BROW_CUT", sp.get("brow_cut", 0.0)))
            if cut > 0 and b.type == "MESH" and not b.data.get("cut"):
                # Until 2026-12-29 the ring round the eye, scaled off the face, hid the lower part of the brows of the
                # friends with enlarged eyes: smaller brows, flat underneath. That is the look film 4 was approved
                # with (VP: "bring film 4's size and shape back"), so a friend can ask for it: the lowest `brow_cut`
                # of the brow's height is taken off (it leans back under the skin).
                q = np.zeros(len(b.data.vertices) * 3)
                b.data.vertices.foreach_get("co", q)
                q = q.reshape(-1, 3)
                z0, z1 = q[:, 2].min(), q[:, 2].max()
                zc = z0 + cut * (z1 - z0)                          # below this line the brow leans back into the face,
                low = q[:, 2] < zc                                 # so the skin itself cuts it off along a clean edge
                q[low, 1] -= (zc - q[low, 2]) * float(os.environ.get("TOON_BROW_LEAN", 4.0)) * BROW_IN
                b.data.vertices.foreach_set("co", q.ravel())
                b.data["cut"] = 1
                b.data.update()
    # ---- surfaces
    eye_m = set()
    for sd in "LR":
        e = obs.get("eye_" + sd)
        if e is not None and e.material_slots:
            m = e.material_slots[0].material
            if not m.get("toon"):
                try:
                    c, RI = _iris_of(m)
                except Exception:
                    c, RI = np.array([0.1, 0.25, 0.6]), 0.58
                if sp.get("iris"):
                    _eye_material(m, sp["iris"], min(0.9, RI * sp.get("iris_k", 1.0)), mode[-2:], sp)
                else:
                    hexc = "#%02x%02x%02x" % tuple(int(255 * (v ** (1 / 2.2))) for v in np.clip(c, 0, 1))
                    _eye_material(m, hexc, min(0.9, RI * sp.get("iris_k", 1.0)), mode[-2:], sp)
            eye_m.add(m.name)
    line = S.hexcol(sp["line"])[:3] if sp.get("line") else (0.12, 0.07, 0.06)
    line = tuple(v * 0.5 for v in line)
    pals = {}
    if mode == "toon2d":
        _draw_eye_rings(obs, line, sp.get("lash", 1.0))
        if opts.get("flat_paint", True):                              # the real paint colours of each painted mesh
            def cols_of(ob):
                a = ob.data.color_attributes.get("Col") if ob.type == "MESH" else None
                if a is None:
                    return None
                c = np.zeros(len(a.data) * 4, np.float32)
                a.data.foreach_get("color", c)
                return c.reshape(-1, 4)[:, :3]
            SKIN = ("lid", "rim_", "cap", "mouthcap")
            skin = palette(cols_of(obs["body"]), kmax=sp.get("colours", 9)) if cols_of(obs.get("body", rig["root"])) is not None else []
            lidc = [cols_of(ob) for b_, ob in obs.items() if b_.startswith("lid") and cols_of(ob) is not None]
            if lidc and skin:                                         # + the lash colour on the lid edges
                skin = palette(np.concatenate(lidc), extra=skin, kmax=len(skin) + 1, min_share=0.02)
            skin = list(skin) + [line]
            for base, ob in obs.items():
                c = cols_of(ob)
                if c is None or not ob.material_slots or ob.material_slots[0].material is None:
                    continue
                mn = ob.material_slots[0].material.name
                pals[mn] = skin if (base == "body" or base.startswith(SKIN)) else palette(c, kmax=6)
            print("TOON palette", name, {k_: len(v_) for k_, v_ in pals.items()})
    for base, ob in obs.items():
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            m = slot.material
            if m is None or m.name in eye_m or m.get("toon"):
                continue
            if base.startswith("brow_"):                              # brows: one strong flat colour
                bsp = dict(sp, sat=1.1, val=sp.get("brow_dark", 0.7))
                (_surface_3d if mode == "toon3d" else lambda mm, s_: _surface_2d(mm, s_, tones=False))(m, bsp)
                continue
            if mode == "toon3d":
                _surface_3d(m, sp, glossy=base in ("nose",) or base.startswith(("button", "dress_button")))
            else:
                _surface_2d(m, sp, tones=not base.startswith(("mouthline", "capline", "nose", "tooth")), pal=pals.get(m.name))
    # ---- outlines
    if mode == "toon2d" and opts.get("outline", "hull") == "hull":
        W = opts.get("line_width", 0.036) * sp.get("line_w", 1.0)
        for base, ob in obs.items():
            if ob.type != "MESH" or base.startswith(("eye_", "lidU", "lidD", "rim_", "cap_", "capline", "mouthcap",
                                                      "mouthline")) or "Left" in base or "Right" in base or base in ("Head", "Torso"):
                continue
            small = base.startswith(("brow_", "nose", "button", "dress_button", "flower", "tooth"))
            if base.startswith("brow_"):
                continue
            _hull(ob, sp, W * (0.5 if small else 1.0), owner=name)
    _wrap_face(rig.get("face_ctl"), sp)


# ------------------------------------------------------------------ the set and the props

def _is_ground(m):
    n = m.name.lower()
    return any(k in n for k in GROUNDISH)


def _set_3d(m, o):
    """toon3d set: the same shapes, calmer. A little paler and less saturated than the friends, matte, no bump."""
    b, src = _base_of(m, walk=False)
    if b is None or m.get("toon"):
        return
    nt = m.node_tree
    if src[0] != "attr":
        col = _hsv(nt, _colour_socket(nt, src), o.get("set_sat", 0.9), o.get("set_val", 1.04))
        for l in list(b.inputs["Base Color"].links):
            nt.links.remove(l)
        nt.links.new(col, b.inputs["Base Color"])
    for l in list(b.inputs["Normal"].links):
        nt.links.remove(l)
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = min(b.inputs["Specular IOR Level"].default_value, 0.15)
    b.inputs["Roughness"].default_value = max(b.inputs["Roughness"].default_value, 0.75)
    m["toon"] = "3d"


def _set_2d(m, o, sun_dir, prop=False):
    """toon2d set: flat paint. Two soft steps from the sun's side; ground-like materials also take the real
    shadows the friends drop (the only scene light in this look is that shadow)."""
    b, src = _base_of(m, walk=False)
    if b is None or m.get("toon"):
        return
    nt = m.node_tree
    col = _colour_socket(nt, src)
    if prop:
        col = _flat_tones(nt, col, dict(sat=1.08, val=1.0))
    else:
        col = _hsv(nt, col, o.get("set_sat", 0.92), o.get("set_val", 1.03))
        if not _is_ground(m):                                         # the ground stays one flat paint
            d = _ndotl_world(nt, sun_dir)
            sh = _mixc(nt, 1.0, col, tuple(o.get("set_shade", (0.82, 0.80, 0.95))) + (1,), "MULTIPLY")
            col = _mixc(nt, _step(nt, d, 0.10, 0.20), sh, col)
    if _is_ground(m) and not prop:
        df = _new(nt, "ShaderNodeBsdfDiffuse")
        df.inputs["Color"].default_value = (1, 1, 1, 1)
        nv = _new(nt, "ShaderNodeCombineXYZ")                         # normal = toward the sun: only shadows change it
        for i_, v_ in enumerate(sun_dir):
            nv.inputs[i_].default_value = v_
        nt.links.new(nv.outputs[0], df.inputs["Normal"])
        s2 = _new(nt, "ShaderNodeShaderToRGB")
        nt.links.new(df.outputs[0], s2.inputs[0])
        bw = _new(nt, "ShaderNodeRGBToBW")
        nt.links.new(s2.outputs[0], bw.inputs[0])
        e_ = o.get("sun_energy", 3.0)
        lit = _step(nt, bw.outputs[0], 0.10 * e_ / math.pi, 0.75 * e_ / math.pi)
        sh = _mixc(nt, 1.0, col, tuple(o.get("cast_shade", (0.62, 0.68, 0.88))) + (1,), "MULTIPLY")
        col = _mixc(nt, lit, sh, col)
    _swap_surface(nt, b, _emit(nt, col))
    m["toon"] = "2d"


def _prop_objects():
    out = []
    for ob in bpy.data.objects:
        r = ob
        while r.parent is not None:
            r = r.parent
        if ob.type == "MESH" and (r.name.startswith("prop_") or ob.name.startswith("prop_")):
            out.append(ob)
    return out


# ------------------------------------------------------------------ other outline methods (tests)

def _freestyle(scene, o):
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    scene.render.line_thickness = o.get("fs_px", 2.2) * scene.render.resolution_y / 1280.0
    vl = scene.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("toon")
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("toon")
    ls.select_silhouette, ls.select_border, ls.select_crease = True, True, False
    ls.select_contour = True
    ls.select_external_contour = False
    ls.linestyle.color = (0.28, 0.14, 0.12)
    ls.linestyle.thickness = scene.render.line_thickness


def _edge_comp(scene, o):
    """Edge detection after the render: Sobel on depth and on the normals, darkening the picture."""
    vl = scene.view_layers[0]
    vl.use_pass_z = True
    vl.use_pass_normal = True
    ng = scene.compositing_node_group
    if ng is None:
        return
    N, L = ng.nodes, ng.links.new
    rl = next(n for n in N if n.type == "R_LAYERS")
    outn = next(n for n in N if n.type == "GROUP_OUTPUT")
    src = outn.inputs[0].links[0].from_socket

    def sob(sock):
        f = N.new("CompositorNodeFilter")
        try:
            f.inputs["Type"].default_value = "Sobel"
        except Exception:
            f.filter_type = "SOBEL"
        L(sock, f.inputs["Image"])
        return f.outputs["Image"]

    def m(op, a, b):
        n = N.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = True
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]
    zn = N.new("ShaderNodeMath")
    zn.operation = "DIVIDE"
    L(rl.outputs["Depth"], zn.inputs[0])
    zn.inputs[1].default_value = 12.0
    ez = m("MULTIPLY", sob(zn.outputs[0]), o.get("edge_z", 6.0))
    en = m("MULTIPLY", sob(rl.outputs["Normal"]), o.get("edge_n", 0.45))
    e = m("MAXIMUM", ez, en)
    e = m("MULTIPLY", m("SUBTRACT", e, 0.35), 2.5)
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    L(e, mx.inputs[0])
    L(src, mx.inputs[6])
    mx.inputs[7].default_value = (0.07, 0.03, 0.03, 1.0)
    L(mx.outputs[2], outn.inputs[0])


# ------------------------------------------------------------------ entry

def _line_keys(data):
    """The line width follows the camera distance (keyed per frame, so it changes as smoothly as the camera):
    on screen a line grows only with the square root of the friend's size, so close-ups get no rope."""
    frames = data["frames"]
    for md, w0, ob, owner in _ST["hulls"]:
        root = ob
        while root.parent is not None:
            root = root.parent
        for i, fr in enumerate(frames):
            c = fr["cam"]
            p = fr["actors"][owner]["loc"] if owner in fr["actors"] else tuple(root.location)
            d = max(1.0, math.dist(c["pos"], (p[0], p[1], p[2] + 2.5)))
            pps = 1280.0 / (2 * d * math.tan(math.radians(c["fov"]) / 2))
            k = round(min(2.2, max(0.5, (PPS_REF / pps) ** 0.5)), 3)
            md.thickness = w0 * k
            md.keyframe_insert("thickness", frame=i + 1)


def apply(lk, rigs, data, cam=None):
    o = _opts(lk)
    mode = "toon" + o.get("mode", "3d")
    _ST["mode"] = mode
    scene = bpy.context.scene
    friend_mats = set()
    for name, rig in rigs.items():
        friend(rig, name, data["actors"].get(name, name), mode, o)
        for ob in rig["collection"].objects:
            for slot in getattr(ob, "material_slots", []):
                if slot.material is not None:
                    friend_mats.add(slot.material.name)
    props = _prop_objects()
    prop_mats = {s_.material.name for ob in props for s_ in ob.material_slots if s_.material is not None}
    s = lk["sun"]
    sun_dir = S.light_dir(s["az"], s["elev"])
    o.setdefault("sun_energy", s["energy"])
    hide = tuple(o.get("hide_mats") or ())
    for ob in list(bpy.data.objects):                                 # simpler set: leave out the smallest clutter
        if hide and ob.type == "MESH" and ob.material_slots and ob.material_slots[0].material is not None \
                and ob.material_slots[0].material.name.startswith(hide):
            ob.hide_render = True
            ob.hide_viewport = True
            ob["toon_hidden"] = True
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.name in friend_mats or m.get("toon"):
            continue
        if mode == "toon3d":
            _set_3d(m, o) if m.name not in prop_mats else _surface_3d(m, dict(sat=1.08, val=1.0), glossy=False)
        else:
            _set_2d(m, o, sun_dir, prop=m.name in prop_mats)
    if mode == "toon2d":
        how = o.get("outline", "hull")
        if how == "hull":
            for ob in props:
                _hull(ob, dict(line=o.get("prop_line", "#4a3a52"), line_mix=0.5), o.get("line_width", 0.036) * 0.8, owner=None)
        elif how in ("freestyle", "edge"):
            try:
                (_freestyle if how == "freestyle" else _edge_comp)(scene, o)
            except Exception as e:                                    # a test method must never stop a render
                print("TOON outline", how, "failed:", repr(e))
    if _ST["hulls"]:
        _line_keys(data)
    print("TOON", mode, "outline", o.get("outline", "hull" if mode == "toon2d" else "-"), "hulls", len(_ST["hulls"]))
