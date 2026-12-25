"""Render a 9:16 Digital Dignity reel (v2): Kokoro voice per scene + HTML/CSS motion design
captured frame by frame in headless Chrome, encoded with ffmpeg, scenes concatenated.

Usage: python3 reel.py spec.json out.mp4   (spec format: see example_reel.json / README)
Spec keys: logo, voice, series (top-right label), style ("cinematic" = premium photo style, the default for posts), scenes.
Scene keys: kicker, headline (*gold* markup ok), highlight, say, cap, items, button, icon (design.ICONS name), photo (photos/<slug>.jpg, full-screen background).
"""
import html, json, os, re, subprocess, sys
import numpy as np
import soundfile as sf
import design
from design import fmt, icon

W, H, FPS = 1080, 1920, 30
WORK = os.environ.get("KOKORO_DIR", os.path.expanduser("~/kokoro"))  # holds kokoro.onnx + voices.bin


def words_html(text, hl=()):
    """Split into per-word spans, keeping *gold* runs gold across words."""
    hl = {w.lower().strip(".,?!") for w in hl}
    out, gold = [], False
    for tok in text.replace("'", "’").split():
        start, end = tok.startswith("*"), tok.endswith("*") and len(tok) > 1
        word = tok.strip("*")
        g = gold or start or word.lower().strip(".,?!’") in hl
        cls = "gold" if g else ""
        out.append(f'<span class="w {cls}">{html.escape(word, quote=False)}</span>')
        gold = (gold or start) and not end
    return out


def scene_html(sc, dur, speech, t0, total, logo_src, last, idx=0, series=""):
    hw = words_html(sc["headline"], sc.get("highlight", []))
    head = " ".join(f'<span style="animation-delay:{.25 + i * .07:.2f}s">{w}</span>' for i, w in enumerate(hw))
    n_items = len(sc.get("items", []))
    times = sc.get("item_times") or [0.7 + k * max(.5, dur - 1.6) / max(1, n_items) for k in range(n_items)]
    items = "".join(
        f'<div class="it glass" style="animation-delay:{st:.2f}s"><span class="ck">{icon("check", 34, 2.6)}</span>'
        f'{fmt(it)}</div>' for it, st in zip(sc.get("items", []), times))
    cap_words = (sc.get("cap") or sc["say"]).split()
    lens = np.cumsum([0] + [len(w) + 1 for w in cap_words])
    span = max(.5, speech - .15)
    cap = " ".join(
        f'<span class="cw" style="animation-delay:{.1 + span * lens[i] / lens[-1]:.2f}s;'
        f'animation-duration:{max(.12, span * (lens[i + 1] - lens[i]) / lens[-1]):.2f}s">'
        f'{html.escape(w, quote=False)}</span>' for i, w in enumerate(cap_words))
    button = sc.get("button") or ""
    btn = (f'<div class="btnwrap"><span class="cta big">{html.escape(button)}{icon("arrow", 34, 2.6)}</span></div>'
           if button else "")
    ghost = "" if (n_items or button) else (
        f'<div class="ghost gh">{idx + 1:02d}</div>' if not sc.get("icon") else
        f'<div class="ring">{icon(sc["icon"], 220, 1.2)}</div>')
    bgphoto = (f'<div class="bgp" style="background-image:url({design.photo_uri(sc["photo"])})"></div>'
               if sc.get("photo") else "")
    if bgphoto:
        ghost = ""
    if sc.get("visual"):
        import visuals
        ghost = visuals.render(sc["visual"], dur)
    p0, p1 = t0 / total * 100, (t0 + dur) / total * 100
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{design.base_css(W, H)}
@keyframes drift{{from{{background-position:0 0,0 0}}to{{background-position:0 -72px,-72px 0}}}}
@keyframes float{{0%{{transform:translate(0,0)}}100%{{transform:translate(-90px,70px)}}}}
@keyframes zoom{{from{{transform:scale(1)}}to{{transform:scale(1.035)}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(46px);filter:blur(10px)}}to{{opacity:1;transform:none;filter:blur(0)}}}}
@keyframes slide{{from{{opacity:0;transform:translateX(-70px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes bar{{from{{width:{p0:.2f}%}}to{{width:{p1:.2f}%}}}}
@keyframes say{{0%{{color:rgba(245,242,236,.42)}}1%{{color:#F6CB61;text-shadow:0 0 24px rgba(229,171,51,.6)}}
  99%{{color:#F6CB61;text-shadow:0 0 24px rgba(229,171,51,.6)}}100%{{color:#F5F2EC;text-shadow:none}}}}
@keyframes pulse{{0%,100%{{box-shadow:0 12px 40px rgba(229,171,51,.30)}}50%{{box-shadow:0 12px 70px rgba(229,171,51,.65)}}}}
.grid{{animation:drift {dur:.2f}s linear both;-webkit-mask-image:radial-gradient(ellipse 80% 45% at 70% 18%,#000,transparent 72%)}}
.g1{{animation:float {dur:.2f}s ease-in-out both}}
.stage{{position:absolute;inset:0;animation:zoom {dur:.2f}s linear both}}
.in{{inset:120px 84px 90px}}
.prog{{position:absolute;left:0;top:0;height:8px;background:{design.GOLD_GRAD};animation:bar {dur:.2f}s linear both;
  box-shadow:0 0 18px rgba(229,171,51,.7)}}
header img{{height:84px}}
main{{justify-content:flex-start;padding-top:190px}}
.kick{{font-size:30px;animation:fade .5s both}}
h1{{font-size:{108 if len(sc['headline']) < 34 else 94}px;line-height:1.06}}
h1>span{{display:inline-block;animation:rise .55s cubic-bezier(.2,.8,.2,1) both}}
.its{{display:grid;gap:22px;margin-top:60px}}
.it{{display:flex;align-items:center;gap:26px;font-size:44px;font-weight:500;padding:28px 32px;border-radius:26px;
  animation:slide .45s cubic-bezier(.2,.8,.2,1) both}}
.ck{{width:64px;height:64px;border-radius:18px;display:grid;place-items:center;color:#140f06;background:{design.GOLD_GRAD};flex:none}}
.capbox{{position:absolute;left:84px;right:84px;bottom:250px;text-align:center;font-weight:700;font-size:54px;line-height:1.32;
  padding:30px 34px;border-radius:30px;background:rgba(6,5,4,.62);border:1px solid rgba(229,171,51,.22);animation:fade .3s both}}
.cw{{animation-name:say;animation-fill-mode:both;animation-timing-function:linear}}
.btnwrap{{margin-top:70px;animation:rise .6s .6s both}}
.big{{font-size:40px;padding:30px 44px 30px 50px;animation:pulse 1.6s ease-in-out infinite}}
.gh{{font-size:620px;right:-40px;top:900px;animation:fade 1s .3s both}}
.ring{{position:absolute;left:50%;top:1010px;margin-left:-190px;width:380px;height:380px;border-radius:50%;display:grid;
  place-items:center;color:#F3C969;border:1.5px solid rgba(229,171,51,.45);animation:rise .7s .4s both;
  background:radial-gradient(circle,rgba(229,171,51,.22),rgba(229,171,51,.02) 70%);box-shadow:0 0 120px rgba(229,171,51,.25)}}
.bgp{{position:absolute;inset:0;background-size:cover;background-position:center;animation:fade .6s both}}
.bgp:after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.88) 0%,rgba(6,5,4,.55) 35%,
  rgba(6,5,4,.45) 60%,rgba(6,5,4,.92) 100%)}}
footer{{border:0;justify-content:center}} .site{{font-size:36px;color:#BFB7A9}}
</style></head><body><div class="c"><div class="glow g1"></div><div class="glow g2"></div><div class="grid"></div>{ghost}
<div class="stage">{bgphoto}<div class="in"><header><img src="{design.logo_uri(logo_src)}">
<span class="pill"><i></i>{html.escape(series or sc.get('kicker', ''))}</span></header>
<main><div class="kick">{'Stop guessing. Start growing.' if last else html.escape(sc.get('kicker', ''))}</div>
<h1>{head}</h1><div class="its">{items}</div>{btn}</main>
<footer><span class="site"><span class="dot"></span>digitaldignity.in</span></footer></div></div>
<div class="capbox">{cap}</div><div class="prog"></div><div class="grain"></div></div></body></html>"""


def scene_html_cine(sc, dur, speech, t0, total, logo_src, last, idx=0, series=""):
    """Premium 'B Cinematic' scene: full-bleed photo (slow push-in), serif headline, hairline frame, karaoke captions."""
    import luxe
    hw = words_html(sc["headline"], sc.get("highlight", []))  # per-word spans; gold runs keep class "gold"
    head = " ".join(f'<span style="animation-delay:{.3 + i * .08:.2f}s">{w}</span>' for i, w in enumerate(hw))
    n_items = len(sc.get("items", []))
    times = sc.get("item_times") or [0.8 + k * max(.5, dur - 1.8) / max(1, n_items) for k in range(n_items)]
    items = "".join(f'<div class="it" style="animation-delay:{st:.2f}s"><span class="n">{k + 1:02d}</span>{luxe.fmt(it)}</div>'
                    for k, (it, st) in enumerate(zip(sc.get("items", []), times)))
    cap_words = (sc.get("cap") or sc["say"]).split()
    lens = np.cumsum([0] + [len(w) + 1 for w in cap_words])
    span = max(.5, speech - .15)
    cap = " ".join(
        f'<span class="cw" style="animation-delay:{.1 + span * lens[i] / lens[-1]:.2f}s;'
        f'animation-duration:{max(.12, span * (lens[i + 1] - lens[i]) / lens[-1]):.2f}s">'
        f'{html.escape(w, quote=False)}</span>' for i, w in enumerate(cap_words))
    photo = (f'<div class="ph" style="background-image:url({design.photo_uri(sc["photo"])})"></div>'
             if sc.get("photo") else '<div class="ph plain"></div>')
    btn = (f'<div class="btn">{html.escape(sc["button"])} &nbsp;→</div>' if sc.get("button") else "")
    p0, p1 = t0 / total * 100, (t0 + dur) / total * 100
    G = luxe.GOLD
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{luxe.font_css()}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#0A0908;color:#F3EEE6;font-family:Sans,sans-serif}}
@keyframes push{{from{{transform:scale(1.02)}}to{{transform:scale(1.12)}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(40px);filter:blur(8px)}}to{{opacity:1;transform:none;filter:blur(0)}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes line{{from{{width:0}}to{{width:96px}}}}
@keyframes bar{{from{{width:{p0:.2f}%}}to{{width:{p1:.2f}%}}}}
@keyframes say{{0%{{color:rgba(243,238,230,.5)}}1%{{color:#F1D08A}}99%{{color:#F1D08A}}100%{{color:#F3EEE6}}}}
.c{{position:relative;width:{W}px;height:{H}px;overflow:hidden}}
.ph{{position:absolute;inset:0;background-size:cover;background-position:center;filter:grayscale(.3) contrast(1.08) brightness(.88);
  animation:push {dur:.2f}s linear both}}
.ph.plain{{background:radial-gradient(90% 60% at 80% 10%,#241a0b,#0A0908 65%)}}
.warm{{position:absolute;inset:0;background:linear-gradient(160deg,rgba(217,164,65,.22),transparent 55%);mix-blend-mode:soft-light}}
.tone{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,9,8,.85) 0%,rgba(10,9,8,.2) 14%,rgba(10,9,8,0) 30%,
  rgba(10,9,8,.55) 50%,rgba(10,9,8,.92) 68%,#0A0908 100%)}}
.frame{{position:absolute;inset:40px;border:1px solid rgba(217,164,65,.4)}}
.prog{{position:absolute;left:40px;top:40px;height:2px;background:{G};animation:bar {dur:.2f}s linear both;max-width:calc(100% - 80px)}}
.top{{position:absolute;left:96px;right:96px;top:104px;display:flex;justify-content:space-between;align-items:center}}
.top img{{height:60px}}
.meta{{font-size:22px;letter-spacing:7px;text-transform:uppercase;color:{G};font-weight:600}}
.main{{position:absolute;left:96px;right:96px;top:{'760' if n_items else '980'}px}}
.kick{{font-size:24px;letter-spacing:7px;text-transform:uppercase;color:{G};font-weight:600;animation:fade .6s .1s both}}
.rule{{height:1px;background:{G};margin:30px 0 34px;animation:line .7s .2s both}}
h1{{font-family:Display,serif;font-weight:500;font-size:{116 if len(sc['headline']) < 30 else 100}px;line-height:1.0;letter-spacing:-1px}}
h1>span{{display:inline-block;animation:rise .7s cubic-bezier(.2,.8,.2,1) both}}
em.g,.w.gold{{font-style:italic;background:{luxe.GOLD_TEXT};-webkit-background-clip:text;background-clip:text;color:transparent;padding-right:.06em}}
.its{{margin-top:40px;border-top:1px solid rgba(243,238,230,.2)}}
.it{{display:flex;gap:30px;align-items:baseline;padding:24px 0;border-bottom:1px solid rgba(243,238,230,.2);font-size:40px;font-weight:500;
  animation:rise .55s cubic-bezier(.2,.8,.2,1) both}}
.it .n{{font-family:Display,serif;font-style:italic;font-size:44px;color:{G};min-width:56px}}
.btn{{margin-top:48px;display:inline-block;font-size:30px;letter-spacing:6px;text-transform:uppercase;font-weight:600;color:{G};
  border-bottom:2px solid {G};padding-bottom:10px;animation:rise .6s .8s both}}
.cap{{position:absolute;left:96px;right:96px;bottom:150px;font-size:44px;font-weight:600;line-height:1.35;
  text-shadow:0 2px 18px rgba(0,0,0,.85);animation:fade .3s both}}
.cw{{animation-name:say;animation-fill-mode:both;animation-timing-function:linear}}
.site{{position:absolute;left:96px;bottom:92px;font-size:22px;letter-spacing:7px;text-transform:uppercase;color:rgba(243,238,230,.6);font-weight:500}}
</style></head><body><div class="c">{photo}<div class="warm"></div><div class="tone"></div><div class="frame"></div><div class="prog"></div>
<div class="top"><img src="{design.logo_uri(logo_src)}"><span class="meta">{html.escape(series)}</span></div>
<div class="main"><div class="kick">{html.escape(sc.get('kicker', ''))}</div><div class="rule"></div><h1>{head}</h1>
{'<div class="its">' + items + '</div>' if items else ''}{btn}</div>
<div class="cap">{cap}</div><div class="site">digitaldignity.in</div></div></body></html>"""


def voice(kokoro, text, v, path):
    audio, sr = kokoro.create(text, voice=v, speed=1.0, lang="en-us")
    speech = .1 + len(audio) / sr
    audio = np.concatenate([np.zeros(int(sr * .1)), audio, np.zeros(int(sr * .45))])
    sf.write(path, audio, sr)
    return len(audio) / sr, speech


def recorded(src, path):
    """Use a recorded voice clip as-is (it already has its lead-in and tail)."""
    audio, sr = sf.read(src)
    sf.write(path, audio, sr)
    dur = len(audio) / sr
    return dur, max(dur - .3, .5)


def capture(page, html_str, dur, wav, out):
    page.set_content(html_str)
    page.evaluate("document.fonts.ready.then(()=>1)")
    page.evaluate("document.getAnimations().forEach(a=>a.pause())")
    n = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                          "-c:v", "mjpeg", "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k",
                          "-ar", "48000", "-ac", "2", "-shortest", out], stdin=subprocess.PIPE)
    for f in range(n):
        page.evaluate("t=>document.getAnimations().forEach(a=>a.currentTime=t)", f * 1000 / FPS)
        p.stdin.write(page.screenshot(type="jpeg", quality=92))
    p.stdin.close()
    if p.wait() != 0:
        sys.exit(f"encode failed: {out}")
    return out


def main(spec_path, out):
    from playwright.sync_api import sync_playwright
    spec = json.load(open(spec_path))
    logo_src = spec.get("logo", os.path.join(design.HERE, "logo.png"))
    outdir = os.path.splitext(out)[0] + "_parts"
    os.makedirs(outdir, exist_ok=True)
    scenes = spec["scenes"]
    # a scene's "audio" is a recorded human voice clip; only scenes without one use Kokoro
    kokoro = None
    if any("audio" not in sc for sc in scenes):
        from kokoro_onnx import Kokoro
        kokoro = Kokoro(f"{WORK}/kokoro.onnx", f"{WORK}/voices.bin")
    audio = [recorded(sc["audio"], f"{outdir}/a{i}.wav") if "audio" in sc
             else voice(kokoro, sc["say"], spec.get("voice", "am_michael"), f"{outdir}/a{i}.wav")
             for i, sc in enumerate(scenes)]
    total, t0, files = sum(d for d, _ in audio), 0.0, []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=design.chrome_path())
        page = b.new_page(viewport={"width": W, "height": H})
        for i, (sc, (dur, speech)) in enumerate(zip(scenes, audio)):
            render = scene_html_cine if spec.get("style") == "cinematic" else scene_html
            h = render(sc, dur, speech, t0, total, logo_src, i == len(scenes) - 1, i,
                       spec.get("series", "Stop Guessing"))
            files.append(capture(page, h, dur, f"{outdir}/a{i}.wav", f"{outdir}/s{i}.mp4"))
            t0 += dur
        b.close()
    with open(f"{outdir}/list.txt", "w") as fh:
        fh.writelines(f"file '{os.path.abspath(f)}'\n" for f in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{outdir}/list.txt",
                    "-c", "copy", "-movflags", "+faststart", out], check=True)
    return out


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
