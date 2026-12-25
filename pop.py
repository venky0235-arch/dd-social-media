"""'Pop-out' concept cards (reference style the owner shared on 8 Dec 2026): bold condensed headline with a script
accent, a phone mock-up holding a stock photo whose subject breaks out of the frame, tagline, website bar.

python3 -c "import pop; pop.card(spec, 'media/x.jpg')"
spec: bg ("gold" | "black"), script (accent words, e.g. "Keep your"), headline (2 short lines, \n allowed,
*word* = contrast colour), tagline, photo (photos/<slug>.jpg), zoom (photo width / screen width, default 1.25), pop_y (how far down the screen the cut-out
layer reaches, 0-1, default .5),
dx, dy (photo offset in px inside the screen; negative dy lifts the subject so it pops out the top), cta.
chips (optional): floating UI cards that tell the story by graphics, each {x, y, label, value, icon (design.ICONS name),
tone: gold|cold|down|ok (value colour), rot (deg)}; numbers in chips are illustrative unless they are a real result.
"""
import base64, html, io, os, re
from functools import lru_cache
from PIL import Image
import design, luxe

W, H = 1080, 1350


@lru_cache
def fonts():
    f = lambda fam, file: (f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,"
                           f"{design._b64(os.path.join(luxe.FONTS, file))})}}")
    return luxe.font_css() + f("Anton", "anton-latin-400-normal.woff2") + f("Script", "great-vibes-latin-400-normal.woff2")


@lru_cache
def cut_uri(photo):
    """Full-size (untrimmed) cut-out so it lines up pixel-for-pixel with the photo; cached next to the photo."""
    import cutout
    src = photo if os.path.isabs(photo) else os.path.join(design.HERE, photo)
    out = os.path.splitext(src)[0] + "-cut.png"
    if not os.path.exists(out):
        cutout.cutout(src, out, trim=False)
    buf = io.BytesIO()
    Image.open(out).save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def fmt(s, accent):
    s = html.escape((s or "").replace("'", "’"), quote=False)
    return re.sub(r"\*(.+?)\*", rf'<span style="color:{accent}">\1</span>', s).replace("\n", "<br>")


def card_html(spec, logo_src):
    gold = spec.get("bg", "gold") == "gold"
    bg = ("radial-gradient(120% 90% at 50% 30%,#F2C14E 0%,#E5AB33 45%,#C98B1E 100%)" if gold
          else "radial-gradient(110% 80% at 70% 20%,#2a2418 0%,#14110c 55%,#0a0908 100%)")
    ink, accent = ("#121212", "#FFFFFF") if gold else ("#F3EEE6", "#E5AB33")
    head_col = "#121212" if gold else "#E5AB33"
    # phone + screen geometry
    pw, ph, px, py = 450, 720, (W - 450) // 2, 410
    sx, sy, sw, sh = px + 16, py + 16, pw - 32, ph - 32
    p = os.path.join(design.HERE, spec["photo"]) if not os.path.isabs(spec["photo"]) else spec["photo"]
    iw, ih = Image.open(p).size
    dw = sw * spec.get("zoom", 1.25)
    dh = dw * ih / iw
    left, top = sx + (sw - dw) / 2 + spec.get("dx", 0), sy + spec.get("dy", -60)
    img_css = f"position:absolute;left:{left:.0f}px;top:{top:.0f}px;width:{dw:.0f}px;height:{dh:.0f}px"
    photo_uri = design.photo_uri(spec["photo"])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{fonts()}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;font-family:Sans,sans-serif}}
.c{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:{bg}}}
.tex{{position:absolute;inset:0;opacity:.07;background-image:repeating-linear-gradient(115deg,rgba(0,0,0,.6) 0 1px,transparent 1px 22px)}}
.logo{{position:absolute;left:64px;top:56px;padding:14px 20px;border-radius:14px;background:{'#0d0c0a' if gold else 'transparent'}}}
.logo img{{height:46px;display:block}}
.web{{position:absolute;right:64px;top:74px;font-size:20px;letter-spacing:5px;font-weight:700;color:{ink};text-transform:uppercase}}
.hd{{position:absolute;left:0;right:0;top:150px;text-align:center}}
.script{{font-family:Script,cursive;font-size:92px;line-height:.6;color:{accent};position:relative;z-index:2;
  text-shadow:{'0 2px 10px rgba(0,0,0,.18)' if gold else 'none'}}}
h1{{font-family:Anton,sans-serif;font-weight:400;font-size:{spec.get('size', 128)}px;line-height:.95;letter-spacing:1px;
  text-transform:uppercase;color:{head_col}}}
.shadow{{position:absolute;left:{px + 30}px;top:{py + ph - 10}px;width:{pw - 60}px;height:40px;border-radius:50%;
  background:rgba(0,0,0,.45);filter:blur(18px)}}
.phone{{position:absolute;left:{px}px;top:{py}px;width:{pw}px;height:{ph}px;border-radius:58px;background:#0d0d0f;
  box-shadow:0 0 0 3px #3a3a3f,0 30px 60px rgba(0,0,0,.45)}}
.screen{{position:absolute;left:{sx}px;top:{sy}px;width:{sw}px;height:{sh}px;border-radius:44px;overflow:hidden;background:#222}}
.screen img{{{img_css.replace(f'left:{left:.0f}px;top:{top:.0f}px', f'left:{left - sx:.0f}px;top:{top - sy:.0f}px')}}}
.notch{{position:absolute;left:{px + pw / 2 - 60:.0f}px;top:{py + 26}px;width:120px;height:32px;border-radius:20px;background:#0d0d0f;z-index:3}}
.cut{{{img_css};z-index:4;clip-path:inset(0 {max(0, left + dw - (sx + sw + spec.get("side", 40))):.0f}px {top + dh - (sy + sh * spec.get("pop_y", .5)):.0f}px {max(0, sx - spec.get("side", 40) - left):.0f}px);filter:drop-shadow(0 14px 18px rgba(0,0,0,.35))}}
.tag{{position:absolute;left:100px;right:100px;top:{py + ph + 34}px;text-align:center;font-size:29px;line-height:1.38;font-weight:700;color:{ink}}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:78px;background:{'#0d0c0a' if gold else '#E5AB33'};display:flex;
  align-items:center;justify-content:center;gap:40px;font-size:24px;font-weight:700;letter-spacing:2px;color:{'#E5AB33' if gold else '#0d0c0a'}}}
.bar span{{display:flex;align-items:center;gap:12px}}
.chipx{{position:absolute;z-index:6;display:flex;align-items:center;gap:18px;padding:20px 26px 20px 20px;border-radius:22px;
  background:{'rgba(255,255,255,.94)' if gold else 'rgba(28,24,18,.92)'};border:1px solid {'rgba(0,0,0,.06)' if gold else 'rgba(229,171,51,.45)'};
  box-shadow:0 18px 40px rgba(0,0,0,.32);white-space:nowrap}}
.chipx .ci{{width:58px;height:58px;border-radius:16px;display:grid;place-items:center;background:{'#121212' if gold else 'rgba(229,171,51,.16)'};color:#E5AB33}}
.chipx .cl{{font-size:17px;letter-spacing:2.5px;text-transform:uppercase;font-weight:700;color:{'#6b6253' if gold else 'rgba(243,238,230,.62)'}}}
.chipx .cv{{font-family:Anton,sans-serif;font-size:44px;line-height:1.05;color:{'#121212' if gold else '#F3EEE6'};letter-spacing:.5px}}
.chipx .cv.gold{{color:#C98B1E}} .chipx .cv.cold{{color:#5B7299}} .chipx .cv.down{{color:#C0392B}} .chipx .cv.ok{{color:#2E8B57}}
</style></head><body><div class="c"><div class="tex"></div>
<div class="logo"><img src="{design.logo_uri(logo_src)}"></div>
<div class="hd"><div class="script">{html.escape(spec.get('script', ''))}</div><h1>{fmt(spec['headline'], accent)}</h1></div>
<div class="shadow"></div><div class="phone"></div><div class="screen"><img src="{photo_uri}"></div><div class="notch"></div>
<img class="cut" src="{cut_uri(spec['photo'])}">
{chips_html(spec)}
<div class="tag">{fmt(spec.get('tagline'), accent if not gold else '#121212')}</div>
<div class="bar"><span>{design.icon('arrow', 26, 2.6)} {html.escape(spec.get('cta', 'Book a free growth consultation'))}</span>
<span>{design.icon('search', 24, 2.4)} digitaldignity.in</span></div>
</div></body></html>"""


def chips_html(spec):
    out = []
    for c in spec.get("chips", []):
        ic = design.icon(c["icon"], 32, 2.4) if c.get("icon") else ""
        out.append(f'<div class="chipx" style="left:{c["x"]}px;top:{c["y"]}px;transform:rotate({c.get("rot", 0)}deg)">'
                   f'{"<div class=ci>" + ic + "</div>" if ic else ""}<div><div class="cl">{html.escape(c.get("label", ""))}</div>'
                   f'<div class="cv {c.get("tone", "")}">{html.escape(c.get("value", ""))}</div></div></div>')
    return "".join(out)


def card(spec, out, logo_src=os.path.join(design.HERE, "logo.png")):
    return design.shoot(card_html(spec, logo_src), out, (W, H))
