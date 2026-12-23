"""Side-by-side comparison sheet for looks (studio/reviews/looks). Readable on a phone: big labels, no small text.

    python tools/look_sheet.py out.jpg "제목" A.png "A 지금" B.png "B 만화 같은 3D" C.png "C 그림책 만화"
"""
import sys

from PIL import Image, ImageDraw, ImageFont

FONTS = ("/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
         "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", "C:/Windows/Fonts/malgunbd.ttf",
         "/System/Library/Fonts/AppleSDGothicNeo.ttc")


def font(size):
    for p in FONTS:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def sheet(out, title, items, w=540, pad=14):
    ims = [Image.open(p).convert("RGB") for p, _ in items]
    h = int(round(w * ims[0].height / ims[0].width))
    ims = [im.resize((w, h), Image.LANCZOS) for im in ims]
    top, band = 92, 84
    W = pad + (w + pad) * len(ims)
    S = Image.new("RGB", (W, top + h + band + pad), "#fffaf0")
    d = ImageDraw.Draw(S)
    d.text((pad, 18), title, font=font(50), fill="#3a2a22")
    cols = ("#8a8f98", "#2f7fd6", "#e2413c")
    for i, (im, (_p, label)) in enumerate(zip(ims, items)):
        x = pad + i * (w + pad)
        S.paste(im, (x, top))
        d.rounded_rectangle((x, top + h + 8, x + w, top + h + band - 4), 18, fill=cols[i % 3])
        f = font(46)
        tw = d.textlength(label, font=f)
        d.text((x + (w - tw) / 2, top + h + 16), label, font=f, fill="white")
    S.save(out, quality=92)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    print(sheet(a[0], a[1], list(zip(a[2::2], a[3::2]))))
