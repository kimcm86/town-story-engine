"""Nothing goes to the CEO without the vice-president's review of that exact file (CEO, 2026-12-23).

    python3 tools/ceo_gate.py id <file>...        print the file's fingerprint (the reviewer writes it in the review)
    python3 tools/ceo_gate.py check <file>...     exit 0 only if EVERY file has a passing vice-president review

A review counts when a file in studio/reviews/vp/*.md holds a line written by the vice-president:
    CEO-OK <first 16 characters of the sha256> <short name>
One changed byte (a new render) gives a new fingerprint, so an old review never covers a new picture or video.
The maker and the general manager never write this line. Faults still open: studio/reviews/gap-ledger.md.
"""
import glob
import hashlib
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


def main(argv):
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
