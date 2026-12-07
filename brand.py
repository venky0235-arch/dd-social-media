"""Digital Dignity brand renderer: image cards and reel frames (Pillow only)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

F = "/usr/share/fonts/truetype/google-fonts/Poppins-{}.ttf"
GOLD = (229, 171, 51)
WHITE = (245, 242, 236)
SOFT = (196, 190, 180)
BG = (16, 14, 11)


def font(weight, size):
    return ImageFont.truetype(F.format(weight), size)


def logo(src, full=True):
    """Key the logo off its dark background -> RGBA. full=False drops the taglines."""
    im = Image.open(src).convert("RGB")
    if not full:
        im = im.crop((0, 0, im.width, 280))
    a = np.asarray(im).astype(np.float32)
    lum = a.max(axis=2)
    alpha = np.clip((lum - 55) / 70, 0, 1) * 255  # bg glow sits below ~55
    out = np.dstack([a, alpha]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def background(w, h):
    """Near-black with a soft warm glow behind the logo area."""
    img = Image.new("RGB", (w, h), BG)
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse((w * 0.05, -h * 0.12, w * 0.95, h * 0.38), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(w // 6))
    warm = Image.new("RGB", (w, h), (70, 48, 16))
    return Image.composite(warm, img, glow)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def spaced(draw, xy, text, fnt, fill, tracking, anchor_center_w=None):
    """Letter-spaced text; if anchor_center_w given, centre it in that width."""
    widths = [draw.textlength(c, font=fnt) for c in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x, y = xy
    if anchor_center_w:
        x = (anchor_center_w - total) / 2
    for c, cw in zip(text, widths):
        draw.text((x, y), c, font=fnt, fill=fill)
        x += cw + tracking


def text_block(draw, lines, fnt, fill, y, w, gap, highlight=None):
    """Centred lines; words in `highlight` set are drawn gold."""
    lh = fnt.size + gap
    for ln in lines:
        words = ln.split()
        total = draw.textlength(ln, font=fnt)
        x = (w - total) / 2
        for i, word in enumerate(words):
            token = word + (" " if i < len(words) - 1 else "")
            col = GOLD if highlight and word.strip(".,?!").lower() in highlight else fill
            draw.text((x, y), token, font=fnt, fill=col)
            x += draw.textlength(token, font=fnt)
        y += lh
    return y


def card(spec, logo_src, out, size=(1080, 1350)):
    """spec: kicker, headline, body, cta, highlight(list of words)."""
    w, h = size
    img = background(w, h)
    lg = logo(logo_src, full=False)
    lw = 430
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    img.paste(lg, ((w - lw) // 2, 80), lg)
    d = ImageDraw.Draw(img)
    hl, bf = font("Bold", 74), font("Regular", 36)
    hlines = wrap(d, spec["headline"], hl, w - 150)
    blines = wrap(d, spec["body"], bf, w - 200)
    block = 30 + 50 + len(hlines) * 88 + 40 + len(blines) * 52  # kicker+gap+headline+gap+body
    top = 300 + (h - 230 - 300 - block) // 2  # centre between logo and footer
    spaced(d, (0, top), spec["kicker"].upper(), font("Bold", 30), GOLD, 7, w)
    y = text_block(d, hlines, hl, WHITE, top + 80, w, 14,
                   set(x.lower().strip(".,?!") for x in spec.get("highlight", [])))
    # short gold divider between headline and body
    d.line((w / 2 - 40, y + 32, w / 2 + 40, y + 32), fill=GOLD, width=4)
    text_block(d, blines, bf, SOFT, y + 70, w, 16)
    # footer
    d.line((w * 0.3, h - 190, w * 0.7, h - 190), fill=GOLD, width=3)
    cf = font("Bold", 38)
    d.text((w / 2, h - 140), spec["cta"], font=cf, fill=GOLD, anchor="mm")
    d.text((w / 2, h - 85), "digitaldignity.in", font=font("Medium", 32), fill=WHITE, anchor="mm")
    img.save(out, quality=92)
    return out
