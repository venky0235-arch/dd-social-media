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


def t_dashboard(s):
    """Generic ad-report mock-up (platform names as plain text, no logos) vs the sales team's count.
    spec: tabs ['Google Ads','Meta Ads'], left {label, value, note}, right {label, value, note}; numbers are illustrative."""
    L, R = s["left"], s["right"]
    tabs = "".join(f'<span class="tab{" on" if i == 0 else ""}">{html.escape(t)}</span>' for i, t in enumerate(s.get("tabs", [])))
    spark = ('<svg viewBox="0 0 400 110" class="spark"><polyline fill="none" stroke="#D9A441" stroke-width="4" stroke-linejoin="round" '
             'points="0,96 50,88 100,90 150,70 200,74 250,52 300,46 350,26 400,14"/></svg>')
    return (f"""<style>
.c{{background:radial-gradient(80% 55% at 70% 30%,#20180c 0%,#0A0908 65%)}}
.mid{{flex:1;display:flex;flex-direction:column;padding:30px 0 34px}}
.board{{flex:1;display:grid;grid-template-columns:1.35fr auto 1fr;align-items:center;gap:26px}}
.panel{{background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(255,255,255,.02));border:1px solid rgba(243,238,230,.14);
  border-radius:26px;padding:40px 36px 36px;box-shadow:0 30px 80px rgba(0,0,0,.45)}}
.tabs{{display:flex;gap:10px;margin-bottom:26px}}
.tab{{font-size:18px;font-weight:600;padding:9px 16px;border-radius:30px;border:1px solid rgba(243,238,230,.2);color:rgba(243,238,230,.7)}}
.tab.on{{background:rgba(217,164,65,.16);border-color:{GOLD};color:#F3EEE6}}
.lab{{font-size:19px;letter-spacing:4px;text-transform:uppercase;color:rgba(243,238,230,.6);font-weight:600}}
.val{{font-family:Display,serif;font-size:180px;line-height:1;margin:14px 0 4px;font-variant-numeric:lining-nums}}
.note{{font-size:21px;color:rgba(243,238,230,.6)}}
.spark{{width:100%;height:86px;margin-top:16px}}
.ne{{font-family:Display,serif;font-size:110px;color:{GOLD};font-style:italic}}
.panel.r .val{{background:{GOLD_TEXT};-webkit-background-clip:text;background-clip:text;color:transparent}}
.ic{{width:58px;height:58px;border-radius:50%;border:1px solid {GOLD};display:grid;place-items:center;margin-bottom:22px}}
.kick{{font-size:19px;letter-spacing:6px;text-transform:uppercase;color:{GOLD};font-weight:600;margin-bottom:22px}}
h1{{font-size:{s.get('size', 112)}px}}
</style>""", f"""<div class="mid">
<div class="board">
 <div class="panel"><div class="tabs">{tabs}</div><div class="lab">{html.escape(L['label'])}</div>
  <div class="val">{html.escape(L['value'])}</div><div class="note">{html.escape(L.get('note', ''))}</div>{spark}</div>
 <div class="ne">≠</div>
 <div class="panel r"><div class="ic"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#D9A441" stroke-width="2"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg></div>
  <div class="lab">{html.escape(R['label'])}</div><div class="val">{html.escape(R['value'])}</div><div class="note">{html.escape(R.get('note', ''))}</div></div>
</div>
<div><div class="kick">{fmt(s.get('kicker'))}</div><h1>{fmt(s['headline'])}</h1></div>
</div>""")


TEMPLATES = {"editorial": t_editorial, "cinematic": t_cinematic, "arch": t_arch, "dashboard": t_dashboard}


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
