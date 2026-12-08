"""Premium (editorial) card templates for Digital Dignity — v3.

python3 -c "import luxe; luxe.card(spec, 'media/x.jpg')"
spec['template']: editorial | cinematic | arch   (see README)
Markup: *gold italic words*.  Fonts: fonts/ (OFL, Playfair Display, Cormorant Garamond, Manrope).
"""
import html, os, re
from functools import lru_cache
import design  # shoot(), logo_uri(), photo_uri(), HERE

FONTS = os.path.join(design.HERE, "fonts")
GOLD = "#D9A441"
GOLD_TEXT = "linear-gradient(100deg,#C8913A 0%,#F1D08A 45%,#D9A441 70%,#B37D2C 100%)"


@lru_cache
def font_css():
    def face(fam, file, wt, style="normal"):
        return (f"@font-face{{font-family:'{fam}';font-weight:{wt};font-style:{style};"
                f"src:url(data:font/woff2;base64,{design._b64(os.path.join(FONTS, file))})}}")
    out = [face("Display", f"cormorant-garamond-latin-{w}-{s}.woff2", w, s) for w in (500, 600) for s in ("normal", "italic")]
    out += [face("Sans", f"manrope-latin-{w}-normal.woff2", w) for w in (300, 400, 500, 600, 700)]
    return "".join(out)


def fmt(s):
    s = html.escape((s or "").replace("'", "’"), quote=False)
    return re.sub(r"\*(.+?)\*", r'<em class="g">\1</em>', s).replace("\n", "<br>")


BASE = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:%(w)spx;height:%(h)spx;overflow:hidden;background:#0A0908;color:#F3EEE6;font-family:Sans,sans-serif}
.c{position:relative;width:100%%;height:100%%;overflow:hidden;background:#0A0908}
.frame{position:absolute;inset:34px;border:1px solid rgba(217,164,65,.38);pointer-events:none;z-index:5}
.in{position:absolute;inset:86px 92px;display:flex;flex-direction:column;z-index:4}
.top{display:flex;justify-content:space-between;align-items:center}
.top img{height:50px}
.meta{font-size:19px;letter-spacing:6px;text-transform:uppercase;color:rgba(243,238,230,.72);font-weight:500}
.meta b{color:%(gold)s;font-weight:600}
h1{font-family:Display,serif;font-weight:500;line-height:.98;letter-spacing:-1px}
em.g{font-style:italic;font-weight:500;background:%(gt)s;-webkit-background-clip:text;background-clip:text;color:transparent;padding-right:.06em}
.rule{width:84px;height:1px;background:%(gold)s}
.body{font-size:30px;line-height:1.6;font-weight:300;color:rgba(243,238,230,.78)}
.foot{display:flex;justify-content:space-between;align-items:flex-end;font-size:21px;letter-spacing:4px;text-transform:uppercase;
  color:rgba(243,238,230,.6);font-weight:500}
.cta{color:%(gold)s;border-bottom:1px solid %(gold)s;padding-bottom:6px;font-weight:600}
.grain{position:absolute;inset:0;z-index:6;pointer-events:none;opacity:.06;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3'/></filter><rect width='100%%' height='100%%' filter='url(%%23n)'/></svg>")}
"""


def t_editorial(s):
    """Pure typography: big serif headline, hairline frame, numbered points, lots of space."""
    pts = "".join(f'<div class="pt"><span class="n">{i+1:02d}</span><span>{fmt(p)}</span></div>'
                  for i, p in enumerate(s.get("points", [])))
    return (f"""<style>
.c{{background:radial-gradient(90% 60% at 80% 0%,#1d160b 0%,#0A0908 60%)}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:center}}
.kick{{font-family:Display,serif;font-style:italic;font-size:40px;color:{GOLD};margin-bottom:26px}}
h1{{font-size:{s.get('size', 122)}px}}
.pts{{margin-top:46px;border-top:1px solid rgba(243,238,230,.14)}}
.pt{{display:flex;gap:30px;align-items:baseline;padding:20px 0;border-bottom:1px solid rgba(243,238,230,.14);font-size:29px;
  font-weight:400;color:rgba(243,238,230,.86)}}
.n{{font-family:Display,serif;font-style:italic;font-size:34px;color:{GOLD};min-width:44px}}
</style>""", f"""<div class="mid"><div class="kick">{fmt(s.get('kicker'))}</div><h1>{fmt(s['headline'])}</h1>
{'<div class="pts">' + pts + '</div>' if pts else f'<div class="rule" style="margin:44px 0 30px"></div><p class="body">{fmt(s.get("body"))}</p>'}
</div>""")


def t_cinematic(s):
    """Full-bleed photo, warm-toned, headline at the bottom over a deep fade."""
    return (f"""<style>
.ph{{position:absolute;inset:0;background:url({design.photo_uri(s['photo'])}) center/cover;filter:grayscale(.35) contrast(1.08) brightness(.9)}}
.tone{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,9,8,.88) 0%,rgba(10,9,8,.35) 14%,rgba(10,9,8,0) 30%,rgba(10,9,8,.05) 44%,
  rgba(10,9,8,.9) 68%,#0A0908 86%)}}
.warm{{position:absolute;inset:0;background:linear-gradient(160deg,rgba(217,164,65,.22),transparent 50%);mix-blend-mode:soft-light}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:flex-end;padding-bottom:40px}}
.kick{{font-size:19px;letter-spacing:6px;text-transform:uppercase;color:{GOLD};font-weight:600;margin-bottom:24px}}
h1{{font-size:{s.get('size', 104)}px}}
.body{{margin-top:26px;max-width:820px}}
</style>
<div class="ph"></div><div class="warm"></div><div class="tone"></div>""", f"""<div class="mid"><div class="kick">{fmt(s.get('kicker'))}</div><h1>{fmt(s['headline'])}</h1><p class="body">{fmt(s.get('body'))}</p></div>""")


def t_arch(s):
    """Photo in a tall arch, offset gold outline, serif headline beneath — magazine feel."""
    return (f"""<style>
.archwrap{{position:relative;margin:70px auto 0;width:540px;height:640px}}
.archline{{position:absolute;inset:0;transform:translate(22px,-22px);border:1px solid {GOLD};border-radius:280px 280px 0 0}}
.arch{{position:absolute;inset:0;border-radius:280px 280px 0 0;background:url({design.photo_uri(s['photo'])}) center/cover;
  filter:grayscale(.25) contrast(1.05)}}
.arch:after{{content:"";position:absolute;inset:0;border-radius:inherit;background:linear-gradient(180deg,transparent 60%,rgba(10,9,8,.55))}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:flex-start;padding-top:64px;text-align:center;align-items:center}}
.kick{{font-family:Display,serif;font-style:italic;font-size:36px;color:{GOLD};margin-bottom:14px}}
h1{{font-size:{s.get('size', 84)}px;max-width:860px}}
</style>""", f"""<div class="archwrap"><div class="archline"></div><div class="arch"></div></div>
<div class="mid"><div class="kick">{fmt(s.get('kicker'))}</div><h1>{fmt(s['headline'])}</h1></div>""")


TEMPLATES = {"editorial": t_editorial, "cinematic": t_cinematic, "arch": t_arch}


def card_html(spec, logo_src, size):
    w, h = size
    css = font_css() + BASE % dict(w=w, h=h, gold=GOLD, gt=GOLD_TEXT)
    if h > 1500:  # 9:16 Story: keep text clear of Instagram's top bar and reply/link-sticker area
        css += ".in{inset:220px 92px 330px}"
    bg, content = TEMPLATES[spec.get("template", "editorial")](spec)
    no = spec.get("no", "")
    meta = f'<span class="meta">{"N° " + html.escape(no) + " &nbsp;·&nbsp; " if no else ""}<b>{html.escape(spec.get("series", ""))}</b></span>'
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="c">
{bg}
<div class="frame"></div>
<div class="in"><div class="top"><img src="{design.logo_uri(logo_src)}">{meta}</div>
{content}
<div class="foot"><span>digitaldignity.in</span><span class="cta">{html.escape(spec.get('cta', 'Learn more'))} &nbsp;→</span></div></div>
<div class="grain"></div></div></body></html>"""


def card(spec, out, logo_src=os.path.join(design.HERE, "logo.png"), size=(1080, 1350)):
    return design.shoot(card_html(spec, logo_src, size), out, size)
