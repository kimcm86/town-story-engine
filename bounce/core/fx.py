"""Screen effects (weather) on the story side: checks the plan's "fx" entries and puts them on the Scene.

    fx.add(S, {"type": "snow", "amount": "light"}, abs0=<beat start in the video, seconds>)
    fx.add(S, "rain")                                     # scene scripts: a name is enough
    fx.from_plan(S, beat_fx, at, abs0)                    # plan_story: checks first, never raises; problems go
                                                          # to S.fx_problems (make_video check lists them)

plan.json (per beat, or once at the top of the plan for every beat):
    "fx": [{"type": "snow", "amount": "light"}]           amount: light (default) | medium
    "fx": [{"type": "rain", "amount": "medium", "at": "w3", "until": "w9", "ripples": true, "seed": 7}]
    "fx": []                                              this beat: no effect (when the plan has a default)

The pictures are made in render/fxlib.py (seeded, a pure function of the absolute story time, so beats rendered
separately match). Scene.bake writes the friends' head centres per frame ("heads") when a scene has such an effect,
so the renderer can keep faces clear.
"""
KINDS = ("snow", "rain")
AMOUNTS = ("light", "medium")
KEYS = ("type", "amount", "at", "until", "ripples", "ground", "seed")
SNAP = 0.07         # seconds: an "at" / "until" this close to the beat's start / end means the start / end (a start
                    # a frame after a cut would shrink the weather away and grow it back: no fade at cuts)
EXAMPLE = '"fx": [{"type": "snow", "amount": "light"}]'


def problems(value):
    """Plain-English problems with a plan's "fx" value ([] = fine). Does not look at times."""
    if value is None:
        return []
    if not isinstance(value, (list, tuple)):
        return ['"fx" must be a list, like %s (got %r)' % (EXAMPLE, value)]
    out, seen = [], set()
    for k, sp in enumerate(value):
        if isinstance(sp, str):
            sp = {"type": sp}
        if not isinstance(sp, dict):
            out.append('fx entry %d must look like {"type": "snow", "amount": "light"} (got %r)' % (k + 1, sp))
            continue
        kind = sp.get("type")
        if "type" not in sp:
            out.append('fx entry %d has no "type" (have: %s)' % (k + 1, ", ".join(KINDS)))
            continue
        if not isinstance(kind, str) or kind not in KINDS:
            out.append("unknown fx type %r (have: %s)" % (kind, ", ".join(KINDS)))
            continue
        if kind in seen:
            out.append("fx %s is twice in the same beat: keep one" % kind)
        seen.add(kind)
        amount = sp.get("amount", "light")
        if not isinstance(amount, str) or amount not in AMOUNTS:
            out.append("fx %s: unknown amount %r (have: %s)" % (kind, amount, ", ".join(AMOUNTS)))
        for key in ("seed", "ground"):
            v = sp.get(key, 0)
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                out.append('fx %s: "%s" must be a number (got %r)' % (kind, key, v))
        if "seed" in sp and isinstance(sp["seed"], float) and sp["seed"] != int(sp["seed"]):
            out.append('fx %s: "seed" must be a whole number (got %r)' % (kind, sp["seed"]))
        if not isinstance(sp.get("ripples", True), bool):
            out.append('fx %s: "ripples" must be true or false (got %r)' % (kind, sp["ripples"]))
        for key in ("at", "until"):
            if key in sp and (isinstance(sp[key], bool) or not isinstance(sp[key], (int, float, str))):
                out.append('fx %s: "%s" must be a word like "w3" or seconds (got %r)' % (kind, key, sp[key]))
        for key in sp:
            if key not in KEYS:
                out.append("fx %s: unknown key %r (have: %s)" % (kind, key, ", ".join(KEYS)))
    return out


def add(S, spec, abs0=0.0, t0=0.0, t1=None):
    """Put one screen effect on the scene. t0 / t1: segment-local seconds (t1 None = to the end).
    Raises ValueError with a plain message when the entry is wrong."""
    if isinstance(spec, str):
        spec = {"type": spec}
    bad = problems([spec])
    kind = spec.get("type") if isinstance(spec, dict) else None
    if not bad and any(e.get("kind") == kind for e in S.effects):
        bad = ["fx %s is twice in the same beat: keep one" % kind]
    if not bad and t1 is not None and t1 <= t0 + 1e-6:
        bad = ['fx %s: "until" (%.2f s) is not after "at" (%.2f s): nothing would show' % (kind, t1, t0)]
    if bad:
        raise ValueError(bad[0])
    if t0 < SNAP:
        t0 = 0.0
    if t1 is not None and t1 > S.duration - SNAP:
        t1 = None
    kw = dict(amount=spec.get("amount", "light"), abs0=round(float(abs0), 5), seed=int(spec.get("seed", 7)),
              dur=None if t1 is None else t1 - t0, ground=float(spec.get("ground", 0.0)))
    if kind == "rain":
        kw["ripples"] = bool(spec.get("ripples", True))
    S.effect(t0, kind, **kw)


def from_plan(S, value, at, abs0):
    """plan_story: the beat's (or the plan's) "fx" value -> effects on S. Wrong entries are skipped and written to
    S.fx_problems (make_video.py check prints them with the beat's other problems). at: the beat's time reader."""
    S.fx_problems = getattr(S, "fx_problems", [])
    bad = problems(value)
    if bad:
        S.fx_problems += bad
        return
    for sp in value or []:
        d = {"type": sp} if isinstance(sp, str) else sp
        try:
            add(S, d, abs0=abs0, t0=at(d["at"]) if "at" in d else 0.0, t1=at(d["until"]) if "until" in d else None)
        except ValueError as e:
            S.fx_problems.append(str(e))


def wanted(S):
    return any(e.get("kind") in KINDS for e in S.effects)
