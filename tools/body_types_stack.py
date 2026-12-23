"""Round 2 sheets from the strips of body_types_render.py and jaw_render.py.   body_types_stack.py <work dir> <out dir>"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

W, O = sys.argv[1], sys.argv[2]
rows = [("front", "front"), ("tq", "three-quarter"), ("side", "side"), ("back", "back"), ("arms", "arms out 90"),
        ("sittq", "sitting, three-quarter"), ("sitside", "sitting, side")]
ims = [(Image.open(os.path.join(W, "new_%s.png" % k)).convert("RGB"), t) for k, t in rows]
w, h = ims[0][0].size
sheet = Image.new("RGB", (w, h * len(ims)), "white")
for i, (im, t) in enumerate(ims):
    sheet.paste(im, (0, i * h))
    ImageDraw.Draw(sheet).text((8, i * h + 6), "%s    nubi | moko | lolo | tali | mellow" % t, fill=(0, 0, 0))
sheet.save(os.path.join(O, "body-types-grey.jpg"), quality=90)
for a, b, nm in ((0, 4, "body-types-grey-stand.jpg"), (4, 7, "body-types-grey-poses.jpg")):
    sheet.crop((0, a * h, w, b * h)).save(os.path.join(O, nm), quality=90)
# jaw: rows = shut, half, open; columns = front, three-quarter, side; each cell = before | after
cells = [[Image.open(os.path.join(W, "jaw", "j_%s_%s.png" % (s, v))).convert("RGB") for v in ("front", "tq", "side")]
         for s in ("shut", "half", "open")]
cw, ch = cells[0][0].size
js = Image.new("RGB", (cw * 3, ch * 3), "white")
for r, row in enumerate(cells):
    for c, im in enumerate(row):
        js.paste(im, (c * cw, r * ch))
        ImageDraw.Draw(js).text((c * cw + 8, r * ch + 6), "%s, %s: before | after" % (("shut", "half", "open")[r], ("front", "three-quarter", "side")[c]), fill=(0, 0, 0))
js.save(os.path.join(O, "nubi-jaw.jpg"), quality=92)
for c, nm in enumerate(("front", "tq", "side")):
    js.crop((c * cw, 0, (c + 1) * cw, 3 * ch)).save(os.path.join(O, "nubi-jaw-%s.jpg" % nm), quality=92)
f = np.asarray(cells[0][0]).astype(int)
d = np.abs(f[:, :cw // 2] - f[:, cw // 2:])
print("shut front, before against after: pixels that differ by more than 8/255: %d of %d, largest %d" % ((d.max(2) > 8).sum(), d.shape[0] * d.shape[1], d.max()))
