"""Concept cards (26 Dec 2026 references): one picture that tells the story + 3-6 words + short CTA.
Every day must look different, so the layout is chosen per post:
  theme: dark (fades, white/gold text) | light (ink text on a light scene) | bar (scene on top, headline in a bottom band)
  align: center | left        bg: image path, or "#rrggbb" for a solid slide (carousels)
usage: python concept.py spec.json   (spec keys: bg,out,small,big,big_size,sub,cta,labels,theme,align,accent,ink)"""
import json, sys
from PIL import Image, ImageDraw
from brand import font, logo, GOLD, WHITE, SOFT

W, H = 1080, 1350
INK = (18, 16, 13)
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def scene(src):
    if src.startswith("#"):
        return Image.new("RGB", (W, H), hexc(src))
    img = Image.open(src).convert("RGB")
    sc = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * sc), round(img.height * sc)), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def fade(img):
    """dark fades top and bottom so light text reads on any scene"""
    shade = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(shade)
    for y in range(H):
        t = max(0, 1 - y / 520) * 190 + max(0, (y - (H - 300)) / 300) * 170
        d.line((0, y, W, y), fill=int(min(t, 230)))
    return Image.composite(Image.new("RGB", (W, H), (8, 7, 5)), img, shade)


def card(s):
    theme, align = s.get("theme", "dark"), s.get("align", "center")
    img = scene(s["bg"])
    if theme == "dark":
        img = fade(img)
    d = ImageDraw.Draw(img)
    ink = hexc(s["ink"]) if "ink" in s else (WHITE if theme == "dark" else INK)
    accent = hexc(s["accent"]) if "accent" in s else (GOLD if theme == "dark" else INK)

    # logo: keyed for dark grounds; on light grounds it sits in a small black badge
    lg = logo("logo.png", full=False)
    lw = 300 if theme == "dark" else 220
    lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
    lx = (W - lw) // 2 if align == "center" else 70
    if theme != "dark":
        d.rounded_rectangle((lx - 18, 42, lx + lw + 18, 58 + lg.height), radius=16, fill=INK)
    img.paste(lg, (lx, 50), lg)

    f1, f2 = font("Medium", s.get("small_size", 44)), font("Bold", s.get("big_size", 96))
    x, anc = (W // 2, "mt") if align == "center" else (70, "lt")
    if theme == "bar":  # headline band at the bottom, scene stays clean
        lines = s["big"].split("\n")
        band = 60 + 64 + len(lines) * round(f2.size * 1.08) + 150
        d.rectangle((0, H - band, W, H), fill=hexc(s.get("band", "#F5F2EC")))
        y = H - band + 40
    else:
        y = s.get("y0", 50 + lg.height + 40)
    if s.get("small"):
        d.text((x, y), s["small"].upper(), font=f1, fill=ink, anchor=anc)
        y += round(f1.size * 1.45)
    for line in s.get("big", "").split("\n") if s.get("big") else []:
        d.text((x, y), line.upper(), font=f2, fill=accent, anchor=anc)
        y += round(f2.size * 1.08)
    if s.get("sub"):
        fs = font("Regular", s.get("sub_size", 34))
        for line in s["sub"].split("\n"):
            d.text((x, y + 10), line, font=fs, fill=ink if theme != "dark" else SOFT, anchor=anc)
            y += round(fs.size * 1.3)

    fl = font("Bold", 28)
    for text, lx2, ly, tx in s.get("labels", []):  # gold dot on the object, line to a label box whose left edge is tx
        d.ellipse((lx2 - 7, ly - 7, lx2 + 7, ly + 7), fill=GOLD)
        tw = d.textlength(text, font=fl)
        d.line((lx2, ly, tx if tx > lx2 else tx + tw + 28, ly), fill=GOLD, width=2)
        d.rounded_rectangle((tx, ly - 24, tx + tw + 28, ly + 24), radius=10, fill=(10, 9, 7), outline=GOLD, width=2)
        d.text((tx + 14, ly), text, font=fl, fill=WHITE, anchor="lm")

    if s.get("cta"):
        fc = font("Bold", 34)
        tw = d.textlength(s["cta"], font=fc)
        bx = (W - tw) // 2 - 50 if align == "center" else 70
        by = H - 140
        if theme == "dark" or s.get("cta_style") == "outline":
            d.rounded_rectangle((bx, by, bx + tw + 100, by + 76), radius=14, outline=GOLD, width=3)
            d.text((bx + 50 + tw / 2, by + 38), s["cta"], font=fc, fill=WHITE, anchor="mm")
        else:  # solid pill reads on light / gold grounds
            d.rounded_rectangle((bx, by, bx + tw + 100, by + 76), radius=38, fill=INK)
            d.text((bx + 50 + tw / 2, by + 38), s["cta"], font=fc, fill=GOLD, anchor="mm")
    for t, tx, ty, size, col, anc in s.get("texts", []):  # free-placed words, e.g. one per side of a split scene
        d.text((tx, ty), t, font=font("Bold", size), fill=hexc(col), anchor=anc)
    if s.get("page"):  # carousel counter, top right
        d.text((W - 70, 70), s["page"], font=font("Medium", 30), fill=ink, anchor="rt")
    img.save(s["out"], quality=94)
    return s["out"]


if __name__ == "__main__":
    for s in json.load(open(sys.argv[1])):
        print(card(s))
