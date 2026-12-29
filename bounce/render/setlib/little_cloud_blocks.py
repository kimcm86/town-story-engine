"""little_cloud_blocks: plain stand-ins for the block layouts of film 5 (scenes/little_cloud_layout.py). Not a set for
a film: the film is drawn in kids_hill_sea. Here only the real shape of its hilltop (hillmap.py, moved so that the
top is the origin), a flat sea, round lumps for the clouds, thin sticks for the rain and a half ring for the rainbow.
Every shot has its own lumps; a frame shows only those of its shot. Grey mode only (--grey workbench)."""
import math
import os
import sys

import bpy

import sets as S

B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(B, "scenes"))
import little_cloud_layout as L  # noqa: E402

COL = dict(grass=(0.62, 0.68, 0.62), low=(0.56, 0.62, 0.60), sea=(0.50, 0.66, 0.80), cloud=(1.0, 1.0, 1.0), big=(0.90, 0.92, 0.96),
           rain=(0.45, 0.60, 0.80), bow=(0.78, 0.66, 0.72), deep=(0.07, 0.20, 0.55), tulip=(0.80, 0.55, 0.60))
# lumps: (s, z, d, radius) of a cloud 2.8 wide, 1.9 high, middle at 0; the middle lump makes the top
SMALL = [(0, 0.10, 0, 0.85), (-0.72, -0.25, 0.05, 0.68), (0.72, -0.25, 0.05, 0.68), (-0.35, -0.35, 0.35, 0.60), (0.38, -0.35, 0.35, 0.60), (0, -0.2, -0.4, 0.70)]
# about 14 wide, lower edge at 0
BIG = [(-5.2, 1.7, 0, 1.7), (-3.0, 2.4, 0.6, 2.4), (0.0, 2.9, 0, 2.9), (3.1, 2.3, 0.5, 2.3), (5.3, 1.6, 0, 1.6), (-1.6, 4.2, -0.8, 2.4), (1.8, 4.3, -0.8, 2.3)]
# the bump that hangs down in shot 18: the lowest point is at 0 in the middle, the rest is higher
BUMP = [(0, 1.5, 0, 1.5), (-2.3, 3.0, 0, 2.0), (2.3, 3.1, 0, 2.0), (0, 3.6, -0.5, 2.6)]


def build(rng, lk):
    m = {k: S.mat("lcl_" + k, "#888888", 1.0) for k in COL}
    col = bpy.context.scene.collection
    owner = {}

    def add(name, verts, faces, mt, shot=None, smooth=True):
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.materials.append(m[mt])
        if smooth:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        if shot is not None:
            owner[ob.name] = shot
        return ob

    def ball(c, r, mt, shot, k3=(1.0, 1.0, 1.0)):
        n, k = 28, 16
        v = [(c[0] + k3[0] * r * math.sin(math.pi * j / k) * math.cos(2 * math.pi * i / n), c[1] + k3[1] * r * math.sin(math.pi * j / k) * math.sin(2 * math.pi * i / n),
              c[2] + k3[2] * r * math.cos(math.pi * j / k)) for j in range(k + 1) for i in range(n)]
        add("lcl_ball", v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k) for i in range(n)], mt, shot)

    def stick(a, b, r, mt, shot):
        v = [(p[0] + r * math.cos(q * math.pi / 3), p[1] + r * math.sin(q * math.pi / 3), p[2]) for p in (a, b) for q in range(6)]
        add("lcl_stick", v, [(q, (q + 1) % 6, 6 + (q + 1) % 6, 6 + q) for q in range(6)], mt, shot)

    # the hill: hillmap's own grid
    xs, ys, Z = L.hillmap.grid()
    nx, ny = len(xs), len(ys)
    add("lcl_hill", [(float(x) - L.TOP[0], float(y) - L.TOP[1], float(Z[i, j]) - L.TOP_Z) for i, x in enumerate(xs) for j, y in enumerate(ys)],
        [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], "grass")
    z0, far, shore = -L.TOP_Z - 0.3, 4000.0, -300 - L.TOP[1]
    add("lcl_land", [(-far, shore, z0), (far, shore, z0), (far, far, z0), (-far, far, z0)], [(0, 1, 2, 3)], "low", smooth=False)
    add("lcl_sea", [(-far, -far, z0), (far, -far, z0), (far, shore, z0), (-far, shore, z0)], [(0, 1, 2, 3)], "sea", smooth=False)

    for dx, dy, h in ((-0.9, 0.1, 2.3), (0.0, -0.3, 2.6), (0.8, 0.2, 2.2)):         # up to Pipo's chest
        x, y = L.TULIPS[0] + dx, L.TULIPS[1] + dy
        z = L.ground(x, y)
        stick((x, y, z), (x, y, z + h - 0.4), 0.07, "grass", None)
        ball((x, y, z + h - 0.35), 0.36, "tulip", None, (0.85, 0.85, 1.1))

    for i, sh in enumerate(L.SHOTS):
        def at(s, d, z):
            x, y = L.place(sh, s, d)
            return x, y, z
        def off(x, y, s, d):                                 # (x, y) moved on the picture: s to the right, d nearer
            a, b_ = L.place(sh, s, d)
            return x + a, y + b_
        if sh.get("cloud"):
            (x, y, z), (wd, hg) = L.cloud_at(sh)
            kw, kh = wd / 2.8, hg / 1.9
            kd = 1.9 if sh["cloud"].get("kind") == "cover" else kw          # deep enough to go over her beak
            for s, dz, d, r in SMALL:
                ball((*off(x, y, s * kw, d * kw), z + dz * kh), r, "cloud", i, (kw, kd, kh))
        b = sh.get("big")
        if b:
            for s, dz, d, r in (BUMP if b.get("bump") else BIG):
                ball((*off(*b["at"], s, d), b["low"] + dz), r, "big", i)
        if sh.get("puff"):
            x, y = L.people(sh)[sh["puff"]["on"]]
            ball((x, y, sh["puff"]["z"]), 0.25, "cloud", i)
        if sh.get("rain"):
            mx, my = L.people(sh)["miso"]
            for k in range(26):                          # a half ring as wide as her ears: beside and behind her, none before her face
                a = math.radians(2 + 176 * k / 25)        # 0 = screen right, 90 = behind her
                r = 1.4 if k % 2 else 1.25
                x, y = off(mx, my, r * math.cos(a), -1.1 * r * math.sin(a))
                z = 6.3 - (k * 7 % 5) * 0.5
                while z > L.ground(x, y) + 0.7:
                    stick((x, y, z), (x, y, z - 0.7), 0.035, "rain", i)
                    z -= 1.5
        if sh.get("rainbow"):
            R, w, n = L.BOW["r"], L.BOW["w"], 60
            v = [(L.BOW["x"] - (rr * math.cos(math.pi * q / n)), L.BOW["y"], z0 + L.BOW["up"] * rr * math.sin(math.pi * q / n)) for rr in (R - w, R) for q in range(n + 1)]
            add("lcl_bow", v, [(q, q + 1, n + 2 + q, n + 1 + q) for q in range(n)], "bow", i, smooth=False)
        if sh.get("deep"):
            v = [at(s, -60.0, z) for s, z in ((-200, -200), (200, -200), (200, 200), (-200, 200))]
            add("lcl_deep", v, [(0, 1, 2, 3)], "deep", i, smooth=False)

    def now(scn, *_):
        """after the renderer's own frame change: this shot's lumps, our plain colours, foot spots on the hill"""
        i = max(0, min(len(L.SHOTS) - 1, int((scn.frame_current - 1) / L.FPS / L.HOLD)))
        for name, who in owner.items():
            bpy.data.objects[name].hide_render = who != i
        scn.world.color = (0.42, 0.60, 0.80)               # pale sky: white lumps must show on it
        for k, c in COL.items():
            m[k].diffuse_color = c + (1.0,)
        for ob in bpy.data.objects:
            if ob.name.startswith("spot_"):
                ob.location.z = L.ground(ob.location.x, ob.location.y) + 0.05
                ob.scale = (0.8, 1.0, 1.0)
                for pl in ob.data.polygons:
                    pl.material_index = 0
    bpy.app.handlers.frame_change_post.append(now)
