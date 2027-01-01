"""Sheets of the finished stills drawn by look.py --final.   python3 studio/reviews/sparkly/colour_sheets.py
-> colour/1-shots-1-8.jpg, 2-shots-9-16.jpg, 3-shots-17-26.jpg, 4-phone-size.jpg; prints the seconds per still"""
import glob
import os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__))
SC = os.environ.get("STUDIO_SCRATCH", "/tmp/claude-0/s/391583893702/scratchpad")
NUMS = [n for n in range(1, 27) if n != 21]
P = {n: max(glob.glob("%s/sfv/fin_%d/*_graded.png" % (SC, n)), key=os.path.getmtime) for n in NUMS}


def sheet(name, ns, cols, w):
    h = w * 16 // 9
    im = Image.new("RGB", (cols * (w + 6), -(-len(ns) // cols) * (h + 20)), "white")
    for i, n in enumerate(ns):
        x, y = i % cols * (w + 6), i // cols * (h + 20)
        im.paste(Image.open(P[n]).resize((w, h), Image.LANCZOS), (x, y + 18))
        ImageDraw.Draw(im).text((x + 4, y + 3), "shot %d" % n, fill=(0, 0, 0))
    im.save(os.path.join(H, "colour", name), quality=88)


sheet("1-shots-1-8.jpg", NUMS[:8], 4, 540)
sheet("2-shots-9-16.jpg", NUMS[8:16], 4, 540)
sheet("3-shots-17-26.jpg", NUMS[16:], 5, 540)
sheet("4-phone-size.jpg", NUMS, 9, 180)
print(" ".join("%d:%s" % (n, open(os.path.join(os.path.dirname(P[n]), "seconds.txt")).read()) for n in NUMS))
