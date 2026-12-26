"""Concept cards (26 Dec 2026 references): a rendered hero scene + short headline, logo, outlined CTA pill.
usage: python concept.py spec.json   (spec: {"bg","out","small","big","sub","cta","labels":[[text,x,y],...]})"""
import json, sys
from PIL import Image, ImageDraw, ImageFilter
from brand import font, logo, GOLD, WHITE, SOFT

W, H = 1080, 1350


def card(s):
    img = Image.open(s["bg"]).convert("RGB")
    sc = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * sc), round(img.height * sc)), Image.LANCZOS)
    img = img.crop(((img.width - W) // 2, (img.height - H) // 2, (img.width - W) // 2 + W, (img.height - H) // 2 + H))
    # dark fades top and bottom so text reads on any scene
    shade = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(shade)
    for y in range(H):
        t = max(0, 1 - y / 520) * 190 + max(0, (y - (H - 300)) / 300) * 170
        d.line((0, y, W, y), fill=int(min(t, 230)))
    img = Image.composite(Image.new("RGB", (W, H), (8, 7, 5)), img, shade)
    d = ImageDraw.Draw(img)

    lg = logo("logo.png", full=False)
    lg = lg.resize((300, round(lg.height * 300 / lg.width)), Image.LANCZOS)
    img.paste(lg, ((W - lg.width) // 2, 50), lg)

    y = 50 + lg.height + 40
    f1, f2 = font("Medium", 44), font("Bold", s.get("big_size", 96))
    d.text((W // 2, y), s["small"].upper(), font=f1, fill=WHITE, anchor="mt")
    y += 64
    for line in s["big"].split("\n"):
        d.text((W // 2, y), line.upper(), font=f2, fill=GOLD, anchor="mt")
        y += round(f2.size * 1.08)
    if s.get("sub"):
        d.text((W // 2, y + 10), s["sub"], font=font("Regular", 34), fill=SOFT, anchor="mt")

    fl = font("Bold", 28)
    for text, x, ly, tx in s.get("labels", []):  # callout: gold dot on the object, line to a dark label at tx
        d.ellipse((x - 7, ly - 7, x + 7, ly + 7), fill=GOLD)
        tw = d.textlength(text, font=fl)
        left = tx  # box left edge; line runs to the nearer edge
        d.line((x, ly, left if tx > x else left + tw + 28, ly), fill=GOLD, width=2)
        d.rounded_rectangle((left, ly - 24, left + tw + 28, ly + 24), radius=10, fill=(10, 9, 7), outline=GOLD, width=2)
        d.text((left + 14, ly), text, font=fl, fill=WHITE, anchor="lm")

    fc = font("Bold", 34)
    tw = d.textlength(s["cta"], font=fc)
    bx, by = (W - tw) // 2 - 50, H - 150
    d.rounded_rectangle((bx, by, W - bx, by + 76), radius=14, outline=GOLD, width=3)
    d.text((W // 2, by + 38), s["cta"], font=fc, fill=WHITE, anchor="mm")
    img.save(s["out"], quality=94)
    return s["out"]


if __name__ == "__main__":
    for s in json.load(open(sys.argv[1])):
        print(card(s))
