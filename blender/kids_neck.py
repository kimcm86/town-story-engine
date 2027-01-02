"""A neck that grows (New Year special, Tali: "I'll get the top!"): the actor's shape "neck" = studs of more neck (moves/nyplay.py, verb "neck").
Runs only for a bake that has it. The Head joint goes up, and the skin of the neck, which belongs to the head from its root on, is shared out evenly
between body and head along the neck, so the whole neck gets longer and not one narrow ring. Clothes (kerchief, dress) stay with the body: their dots
keep their shape. The character files are not touched."""

NECK = {"tali": (2.75, 3.45, 0.62)}              # feet at 0: where the neck begins and ends, and how far from the middle its skin lies


def key(rigs, frames):
    for name in sorted({n for fr in frames for n, st in fr["actors"].items() if "neck" in (st.get("shapes") or {})}):
        rig = rigs[name]
        z0, z1, r = NECK.get(rig["data"].get("name"), NECK["tali"])
        for ob in {o.name: o for o in rig["face_ctl"].obs.values() if getattr(o, "type", "") == "MESH"}.values():
            gh, gt = ob.vertex_groups.get("Head"), ob.vertex_groups.get("Torso")
            if gh is None or gt is None:
                continue
            bins, cloth = {}, not ob.name.split(".")[0].endswith("_body")
            for v in ob.data.vertices:
                x, y, z = v.co
                if z0 - 0.45 < z < z1 and x * x + y * y < r * r:
                    w = {g.group: g.weight for g in v.groups}
                    if w.get(gh.index, 0.0) + w.get(gt.index, 0.0) > 0.98:
                        u = max(0.0, min(1.0, (z - z0) / (z1 - z0)))
                        bins.setdefault(0.0 if cloth else round(u, 2), []).append(v.index)
            for u, ids in bins.items():
                gh.add(ids, u, "REPLACE")
                gt.add(ids, 1.0 - u, "REPLACE")
        j = rig["joints"]["Head"]
        base = j.location.z
        for i, fr in enumerate(frames):
            j.location.z = base + (fr["actors"].get(name, {}).get("shapes") or {}).get("neck", 0.0)
            j.keyframe_insert("location", index=2, frame=i + 1)
        print("NECK", name, "grows to", round(max((fr["actors"].get(name, {}).get("shapes") or {}).get("neck", 0.0) for fr in frames), 2))
