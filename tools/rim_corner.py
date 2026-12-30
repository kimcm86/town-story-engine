"""Bomi's eye: the dark sliver at the inner lower corner while the eye is a quarter to three quarters shut (film 5, 2026-12-30).

Cause (found by drawing ring, lids and face by number for a row of lid angles): the ring's lip is drawn up over the lower lid frame by
frame (blender/kids3d.py: lid_lip), but not in the very corner. Between the lifted and the resting part the lip folds over, and through the
fold the ring's faces are seen from BEHIND: these are lit black. It is always the same few faces, three rows of the lip on six spokes.
They are taken out; the lower lid lies right behind them, lit and painted as the face. Points and their order stay (the film code counts them).
Not seen from behind anywhere on Pipo, Miso and Tali: only for Bomi.
    blender -b --python tools/rim_corner.py -- <character.blend in> <character.blend out>"""
import sys

SPOKES = {"L": range(83, 89), "R": range(55, 61)}
ROWS, NR = (0, 1, 2), 96


def cells(polys, sd):
    out = set()
    for i, p in enumerate(polys):
        r, s = min(v // NR for v in p), sorted(v % NR for v in p)
        s0 = NR - 1 if s[0] == 0 and s[-1] == NR - 1 else s[0]
        if r in ROWS and s0 in SPOKES[sd]:
            out.add(i)
    return out


def main(bpy):
    import bmesh
    for sd in "LR":
        me = bpy.data.objects["rim_" + sd].data
        n = [None] * len(me.vertices)
        for lp in me.loops:
            n[lp.vertex_index] = tuple(me.corner_normals[lp.index].vector)
        drop = cells([tuple(p.vertices) for p in me.polygons], sd)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in drop], context="FACES_ONLY")
        bm.to_mesh(me)
        bm.free()
        me.normals_split_custom_set_from_vertices([q or (0.0, 1.0, 0.0) for q in n])
        me.update()
        print("[rim_corner] rim_%s: %d faces taken out, %d points" % (sd, len(drop), len(me.vertices)))
        assert len(me.vertices) == NR * 11


if __name__ == "__main__":
    import bpy
    src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
    bpy.ops.wm.open_mainfile(filepath=src)
    main(bpy)
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True)
