"""Render a 9:16 Digital Dignity reel: per-scene Kokoro voice + animated text, ffmpeg per scene, concat."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
from kokoro_onnx import Kokoro
import brand
from brand import GOLD, WHITE, SOFT, font, wrap, text_block, spaced

W, H, FPS = 1080, 1920, 30
WORK = os.environ.get("KOKORO_DIR", os.path.expanduser("~/dd/work"))  # holds kokoro.onnx + voices.bin


def ease(t):  # 0..1 -> eased 0..1
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def layer(draw_fn):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(im))
    return im


def render_scene(i, sc, base, voice, kokoro, outdir):
    audio, sr = kokoro.create(sc["say"], voice=voice, speed=1.0, lang="en-us")
    pad = int(sr * 0.35)
    audio = np.concatenate([np.zeros(int(sr * 0.1)), audio, np.zeros(pad)])
    wav = f"{outdir}/a{i}.wav"
    sf.write(wav, audio, sr)
    dur = len(audio) / sr
    hl_set = set(x.lower() for x in sc.get("highlight", []))

    # static text layers built once; animated by offset/alpha per frame
    def kicker(d):
        spaced(d, (0, 560), sc["kicker"].upper(), font("Bold", 38), GOLD, 9, W)

    def headline(d):
        f = font("Bold", 92)
        text_block(d, wrap(d, sc["headline"], f, W - 140), f, WHITE, 650, W, 18, hl_set)

    items = []
    for j, it in enumerate(sc.get("items", [])):
        def item(d, it=it, j=j):
            f = font("Medium", 52)
            y = 1060 + j * 110
            d.ellipse((150, y + 8, 200, y + 58), outline=GOLD, width=5)
            d.line((162, y + 34, 173, y + 46, 190, y + 20), fill=GOLD, width=6)
            d.text((230, y), it, font=f, fill=WHITE)
        items.append(layer(item))

    def caption(d):
        f = font("Bold", 50)
        lines = wrap(d, sc.get("cap", sc["say"]), f, W - 160)
        y = H - 330 - (len(lines) - 1) * 66
        for ln in lines:
            tw = d.textlength(ln, font=f)
            d.rounded_rectangle(((W - tw) / 2 - 22, y - 8, (W + tw) / 2 + 22, y + 64), 14, fill=(0, 0, 0, 150))
            d.text((W / 2, y + 28), ln, font=f, fill=WHITE, anchor="mm")
            y += 76

    L_k, L_h, L_c = layer(kicker), layer(headline), layer(caption)
    n = int(round(dur * FPS))
    tmp = f"{outdir}/s{i}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-shortest", tmp],
                         stdin=subprocess.PIPE)
    item_times = sc.get("item_times") or [0.6 + k * (dur - 1.0) / max(1, len(items)) for k in range(len(items))]
    for fno in range(n):
        t = fno / FPS
        frame = base.copy()
        for L, start, rise in ((L_k, 0.0, 30), (L_h, 0.15, 60), (L_c, 0.0, 0)):
            e = ease((t - start) / 0.45)
            if e <= 0:
                continue
            a = L.getchannel("A").point(lambda v, e=e: int(v * e))
            shifted = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            shifted.paste(L, (0, int(rise * (1 - e))))
            m = Image.new("L", (W, H), 0); m.paste(a, (0, int(rise * (1 - e))))
            frame.paste(shifted.convert("RGB"), (0, 0), m)
        for L, st in zip(items, item_times):
            e = ease((t - st) / 0.35)
            if e > 0:
                m = L.getchannel("A").point(lambda v, e=e: int(v * e))
                frame.paste(L.convert("RGB"), (int(-40 * (1 - e)), 0), m)
        p.stdin.write(frame.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit(f"scene {i} failed")
    final = f"{outdir}/s{i}.mp4"
    os.replace(tmp, final)
    return final


def make_base(logo_src):
    bg = brand.background(W, H).convert("RGB")
    lg = brand.logo(logo_src, full=False)
    lw = 560
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    bg.paste(lg, ((W - lw) // 2, 170), lg)
    d = ImageDraw.Draw(bg)
    d.text((W / 2, H - 120), "digitaldignity.in", font=font("Medium", 40), fill=SOFT, anchor="mm")
    return bg


def main(spec_path, out):
    spec = json.load(open(spec_path))
    outdir = os.path.splitext(out)[0] + "_parts"
    os.makedirs(outdir, exist_ok=True)
    kokoro = Kokoro(f"{WORK}/kokoro.onnx", f"{WORK}/voices.bin")
    base = make_base(spec["logo"])
    files = [render_scene(i, sc, base, spec.get("voice", "am_michael"), kokoro, outdir)
             for i, sc in enumerate(spec["scenes"])]
    with open(f"{outdir}/list.txt", "w") as fh:
        fh.writelines(f"file '{os.path.abspath(f)}'\n" for f in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", f"{outdir}/list.txt", "-c", "copy", "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
