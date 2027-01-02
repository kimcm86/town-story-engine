"""Does every voice file say exactly its words? Run it before a take goes into a film or a listening file.

    python audio_tools/check_words.py list.json        [{"file": "a.wav", "text": "the words of the script"}, ...]
    python audio_tools/check_words.py <clip>           all lines of <clip>/voice_lines.json as used (audio/lines/<id>.wav), then the whole audio/vo.wav

Needs the listening program of hear.py (same python). Prints OK or LOOK with the words that are extra or missing, ends with code 1 when anything is to be looked at.
Names are compared by sound, because the listener spells them its own way. Symbols a voice tool may read aloud ("~" became "tilde", film 4) are refused.
"""
import difflib
import json
import os
import re
import subprocess
import sys

SAME = {"peepo": "pipo", "pipo": "pipo", "people": "pipo", "peebo": "pipo", "bomi": "bomi", "bohmee": "bomi", "tally": "tali", "talley": "tali", "tali": "tali",
        "pahdoh": "pado", "pato": "pado", "paddo": "pado", "padau": "pado", "duro": "duru", "meeso": "miso", "1": "one", "2": "two", "3": "three", "woah": "whoa", "hmm": "hm"}
ODD = re.compile(r"[~*_#@^<>|=+&%$/\\\[\]{}]")


def words(t):
    t = re.sub(r"pee ?-?[pb]o\b", "pipo", re.sub(r"\bbo ?-?me\b", "bomi", t.lower())).replace("’", "'")
    return [SAME.get(q, q) for q in re.findall(r"[a-z']+|[0-9]+", t)]


def main(arg):
    if os.path.isdir(arg):
        L = [ln for ln in json.load(open(os.path.join(arg, "voice_lines.json"), encoding="utf8"))["lines"] if not ln.get("off")]
        T = [{"file": os.path.join(arg, "audio", "lines", ln["id"] + ".wav"), "text": ln.get("spoken", ln["text"])} for ln in L]
        T.append({"file": os.path.join(arg, "audio", "vo.wav"), "text": " ".join(q["text"] for q, ln in zip(T, L) if "together" not in ln)})      # a word called together is heard once
    else:
        T = json.load(open(arg, encoding="utf8"))
    out = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "hear.py")] + [q["file"] for q in T], capture_output=True, text=True).stdout
    H = {b.split("\n", 1)[0].strip(): re.sub(r"-?\d+\.\d+ ", " ", b.split("\n", 1)[1]) for b in out.split("== ")[1:]}
    bad = 0
    for q in T:
        a, b, note = words(q["text"]), words(H.get(q["file"], "")), []
        if ODD.search(q["text"]):
            note.append("symbol in the text: " + " ".join(ODD.findall(q["text"])))
        for op, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op != "equal":
                note.append("script [%s] heard [%s]" % (" ".join(a[i:j]), " ".join(b[k:m])))
        bad += bool(note)
        print("%-5s %-28s %s" % ("LOOK" if note else "OK", os.path.basename(q["file"]), "; ".join(note)), flush=True)
    print("%d files, %d to look at" % (len(T), bad))
    return bad


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(1 if main(sys.argv[1]) else 0)
