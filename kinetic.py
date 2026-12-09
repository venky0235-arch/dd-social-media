"""Beat-cut kinetic typography reel: one word per beat, cream/black flashes, synced to a music track.
python3 kinetic.py spec.json media/<date>-<slug>.mp4
Spec: music (audio file), cuts (beat times in s, first 0), beats: [{word, top?, bg: cream|dark, gold?, logo?}].
"""
import json, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import brand

W, H, FPS = 1080, 1920, 30
CREAM, INK = (243, 238, 227), (17, 17, 17)
FONT = brand.__file__.rsplit("/", 1)[0] + "/fonts/outfit-latin-700-normal.woff2"
font = lambda size: ImageFont.truetype(FONT, size)


def tracked(d, xy, text, f, fill, track=-0.04):
    """Draw centred text with tight letter-spacing (keeps kerning via prefix widths)."""
    t = track * f.size
    text = text.replace(" ", "\u2004")  # wider word gap to offset the tight tracking
    w = f.getlength(text) + t * (len(text) - 1)
    for i, ch in enumerate(text):
        d.text((xy[0] - w / 2 + f.getlength(text[:i]) + t * i, xy[1]), ch, font=f, fill=fill, anchor="ls")
    return w


def bg(kind):
    base, glow_c, box = ((CREAM, (226, 205, 160), (-0.5, 0.55, 0.7, 1.45)) if kind == "cream"
                         else ((10, 10, 10), (60, 44, 16), (0.35, -0.45, 1.5, 0.45)))
    img = Image.new("RGB", (W, H), base)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([box[0] * W, box[1] * H, box[2] * W, box[3] * H], fill=200)
    return Image.composite(Image.new("RGB", (W, H), glow_c), img, m.filter(ImageFilter.GaussianBlur(260)))


def card(b):
    img = bg(b["bg"])
    d = ImageDraw.Draw(img)
    fg = INK if b["bg"] == "cream" else CREAM
    if b.get("logo"):
        lg = brand.logo(b["logo"])
        lg = lg.resize((800, int(800 * lg.height / lg.width)))
        img.paste(lg, ((W - lg.width) // 2, (H - lg.height) // 2), lg)
        return img
    big = font(300 if b.get("gold") else 250)
    while big.getlength(b["word"]) * 0.96 > W - 260:  # shrink long words to fit
        big = font(big.size - 10)
    base = H / 2 + big.size * 0.36  # baseline so the x-height sits on centre
    w = tracked(d, (W / 2, base), b["word"], big, brand.GOLD if b.get("gold") else fg)
    if b.get("top"):  # small word tucked over the left of the big one, like the reference
        top = font(int(big.size * 0.42))
        tw = top.getlength(b["top"])
        tracked(d, (W / 2 - w / 2 + tw / 2 + big.size * 0.06, base - big.size * 0.78), b["top"], top, fg)
    return img


def main(spec_path, out):
    s = json.load(open(spec_path))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", s["music"]]))
    cuts = s["cuts"] + [dur]
    assert len(cuts) == len(s["beats"]) + 1, "need one beat per cut"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", s["music"], "-map", "0:v", "-map", "1:a",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
                          "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    cards = [card(b) for b in s["beats"]]
    for f in range(int(dur * FPS)):
        t = f / FPS
        i = max(k for k in range(len(cards)) if cuts[k] <= t)
        k = min((t - cuts[i]) * FPS / 4, 1)  # 4-frame snap-in: blur + slight zoom out
        frame = cards[i]
        if k < 1:
            z = 1 + 0.06 * (1 - k)
            frame = frame.resize((int(W * z), int(H * z))).crop(
                (int((W * z - W) / 2), int((H * z - H) / 2), int((W * z - W) / 2) + W, int((H * z - H) / 2) + H))
            frame = frame.filter(ImageFilter.GaussianBlur(14 * (1 - k)))
        p.stdin.write(np.asarray(frame, dtype=np.uint8).tobytes())
    p.stdin.close()
    assert p.wait() == 0


if __name__ == "__main__":
    main(*sys.argv[1:])
