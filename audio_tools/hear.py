"""Write down what a finished narration really says, so a wrong name is found before the CEO hears it.

    python audio_tools/hear.py <vo.wav> [more.wav ...]

Whisper small.en through faster-whisper (MIT, free, runs on this computer, nothing is sent out). Approved by the CEO on
2026-12-25 together with earshot (sound effects and listening, MIT). Install both in their own folder:
    python3 -m venv ~/ears && ~/ears/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
    ~/ears/bin/pip install faster-whisper "earshot[listen] @ git+https://github.com/Leonxlnx/earshot@613c86743cc912c1dbbbf7a8c54ac472184b5b05"
then run this file with ~/ears/bin/python. Read the names by sound: "Nubie" or "Newbie" is right, "Nubai" is wrong.
Tested on film 1: the old voice was heard as "Nubai", the corrected one as "Nubie".
"""
import os
import sys
from math import gcd

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly

if len(sys.argv) < 2:
    sys.exit(__doc__)
model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("OMP_NUM_THREADS", 3)))
for f in sys.argv[1:]:
    a, sr = sf.read(f, dtype="float32")
    if a.ndim > 1:
        a = a.mean(1)
    g = gcd(sr, 16000)
    a = resample_poly(a, 16000 // g, sr // g).astype(np.float32)
    seg, _ = model.transcribe(a, language="en", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    print("==", f)
    print("  ".join("%.1f %s" % (w.start, w.word.strip()) for s in seg for w in s.words), flush=True)
