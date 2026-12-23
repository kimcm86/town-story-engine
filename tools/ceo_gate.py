"""Nothing goes to the CEO without the vice-president's review of that exact file (CEO, 2026-12-23).

    python3 tools/ceo_gate.py id <file>...        print the file's fingerprint (the reviewer writes it in the review)
    python3 tools/ceo_gate.py check <file>...     exit 0 only if EVERY file has a passing vice-president review

    python3 tools/ceo_gate.py hook                automatic lock (.claude/settings.json, approved by the CEO 2026-12-23):
        reads the tool call on stdin; exit 2 stops it. SendUserFile: every file. Artifact publishing: pictures, films
        and sounds only, so text pages such as the office can still be updated. Only the CEO may have it turned off.

A review counts when a file in studio/reviews/vp/*.md holds a line written by the vice-president:
    CEO-OK <first 16 characters of the sha256> <short name>
One changed byte (a new render) gives a new fingerprint, so an old review never covers a new picture or video.
The maker and the general manager never write this line. Faults still open: studio/reviews/gap-ledger.md.
"""
import glob
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fid(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:16]


def reviews():
    ok = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "studio", "reviews", "vp", "*.md"))):
        for m in re.finditer(r"^CEO-OK ([0-9a-f]{16})\b", open(p, encoding="utf-8").read(), re.M):
            ok[m.group(1)] = os.path.relpath(p, ROOT)
    return ok


MEDIA = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".webm", ".mov", ".mp3", ".wav", ".m4a", ".ogg")


LOCK = os.path.join(ROOT, "studio", "ceo-lock.json")   # the CEO's switch on the office page; see HANDOFF.md


def lock_on():
    """Off only when the file clearly says so. Missing or broken = on."""
    try:
        return json.load(open(LOCK, encoding="utf-8")).get("on") is not False
    except (OSError, ValueError, AttributeError):
        return True


def hook():
    d = json.load(sys.stdin)
    if not lock_on():
        return 0
    t, a = d.get("tool_name", ""), d.get("tool_input") or {}
    if t == "SendUserFile":
        fs = a.get("files") or []
        if isinstance(fs, str):
            fs = [fs]
    else:
        fs = [f.get("path") or f.get("uri") or "" for f in a.get("files") or []
              if str(f.get("as", "")).lower().endswith(MEDIA) or str(f.get("path", "")).lower().endswith(MEDIA)]
    ok, bad = reviews(), []
    for p in fs:
        q = p if os.path.isabs(p) else os.path.join(d.get("cwd") or ".", p)
        if not os.path.isfile(q):
            bad.append("%s: file not found" % p)
        elif fid(q) not in ok:
            bad.append("%s  %s: no vice-president review of this exact file" % (fid(q), p))
    if bad:
        print("CEO GATE STOP. Get a vice-president review first (studio/reviews/gap-ledger.md, rule 5).\n"
              + "\n".join(bad), file=sys.stderr)
        return 2
    return 0


def main(argv):
    if argv == ["hook"]:
        try:
            return hook()
        except Exception as e:                        # a broken lock stays shut
            print("CEO GATE STOP: the check itself failed: %r" % e, file=sys.stderr)
            return 2
    if len(argv) < 2 or argv[0] not in ("id", "check"):
        print(__doc__)
        return 2
    ok, bad = reviews(), 0
    for p in argv[1:]:
        if not os.path.isfile(p):
            print("STOP  no such file: %s" % p)
            bad += 1
            continue
        i = fid(p)
        if argv[0] == "id":
            print(i, p)
        elif i in ok:
            print("OK    %s  (%s)" % (p, ok[i]))
        else:
            print("STOP  %s  %s: no vice-president review of this exact file" % (i, p))
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
