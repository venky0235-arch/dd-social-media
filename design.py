"""Digital Dignity creative system v2: HTML/CSS templates rendered with headless Chrome.

Cards (1080x1350):  python3 -c "import design; design.card(spec, 'media/x.jpg')"
spec['template'] is one of: statement, panel, myth, cta  (see README for fields).
Text markup in any field: *gold words*  and  _highlighted words_ .
"""
import base64, html, io, os, re, shutil
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-{}.ttf"
GOLD_GRAD = "linear-gradient(100deg,#B07F25 0%,#F6D27A 42%,#E5AB33 62%,#A9741E 100%)"

ICONS = {  # 24x24 line icons, stroke = currentColor
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "chart": '<polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/>',
    "page": '<rect x="3" y="4" width="18" height="16" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="7" y1="13" x2="13" y2="13"/><line x1="7" y1="16" x2="11" y2="16"/>',
    "search": '<circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.6" y2="16.6"/>',
    "users": '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M16 4a4 4 0 0 1 0 8"/><path d="M18 15a6 6 0 0 1 4 6"/>',
    "phone": '<rect x="6" y="2" width="12" height="20" rx="2.5"/><line x1="11" y1="18" x2="13" y2="18"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><line x1="3" y1="10" x2="21" y2="10"/><line x1="8" y1="3" x2="8" y2="7"/><line x1="16" y1="3" x2="16" y2="7"/>',
    "megaphone": '<path d="M3 11v2a1 1 0 0 0 1 1h3l6 4V6L7 10H4a1 1 0 0 0-1 1z"/><path d="M17 8a5 5 0 0 1 0 8"/>',
    "funnel": '<path d="M3 4h18l-7 8v6l-4 2v-8z"/>',
    "check": '<polyline points="4 12.5 9.5 18 20 6"/>',
    "x": '<line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/>',
    "arrow": '<line x1="4" y1="12" x2="19" y2="12"/><polyline points="13 6 19 12 13 18"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
}


def icon(name, size=40, sw=1.8):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def fmt(s, highlight=()):
    """Escape, then *x* -> gold, _x_ -> marker highlight; words in `highlight` -> gold."""
    s = html.escape((s or "").replace("'", "\u2019"), quote=False)
    s = re.sub(r"\*(.+?)\*", r'<span class="gold">\1</span>', s)
    s = re.sub(r"_(.+?)_", r'<span class="u">\1</span>', s)
    hl = {w.lower().strip(".,?!") for w in highlight}
    if hl:
        s = " ".join(f'<span class="gold">{w}</span>' if w.lower().strip(".,?!") in hl and "<" not in w else w
                     for w in s.split(" "))
    return s


@lru_cache
def _b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


@lru_cache
def logo_uri(src):
    import brand  # reuses the keyed (transparent) logo
    buf = io.BytesIO()
    brand.logo(src, full=False).save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def base_css(w, h):
    faces = "".join(f"@font-face{{font-family:P;font-weight:{wt};src:url(data:font/ttf;base64,{_b64(FONT.format(n))})}}"
                    for n, wt in (("Light", 300), ("Regular", 400), ("Medium", 500), ("Bold", 700)))
    noise = ("data:image/svg+xml;base64," + base64.b64encode(
        b'<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240"><filter id="n">'
        b'<feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" stitchTiles="stitch"/></filter>'
        b'<rect width="100%" height="100%" filter="url(#n)"/></svg>').decode())
    return faces + f"""
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{w}px;height:{h}px;overflow:hidden;background:#070605;font-family:P,sans-serif;color:#F5F2EC}}
.c{{position:relative;width:{w}px;height:{h}px;overflow:hidden;
  background:radial-gradient(110% 70% at 88% 0%,#2b1e09 0%,#100d09 52%,#060504 100%)}}
.glow{{position:absolute;border-radius:50%;filter:blur(90px)}}
.g1{{width:640px;height:640px;right:-220px;top:-200px;background:rgba(229,171,51,.22)}}
.g2{{width:560px;height:560px;left:-260px;bottom:-240px;background:rgba(229,171,51,.13)}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(229,171,51,.08) 1px,transparent 1px),
  linear-gradient(90deg,rgba(229,171,51,.08) 1px,transparent 1px);background-size:72px 72px;
  -webkit-mask-image:radial-gradient(ellipse 70% 55% at 78% 12%,#000 0%,transparent 70%)}}
.grain{{position:absolute;inset:0;background-image:url({noise});opacity:.10;mix-blend-mode:overlay;pointer-events:none}}
.ghost{{position:absolute;font-weight:700;line-height:.8;color:transparent;
  -webkit-text-stroke:2px rgba(229,171,51,.17);letter-spacing:-.04em;white-space:nowrap}}
.in{{position:absolute;inset:70px 80px 66px;display:flex;flex-direction:column}}
header{{display:flex;justify-content:space-between;align-items:center}}
header img{{height:66px}}
.pill{{display:inline-flex;align-items:center;gap:12px;border:1.5px solid rgba(229,171,51,.55);color:#E9B54A;
  padding:12px 24px 12px 20px;border-radius:999px;font-weight:500;font-size:21px;letter-spacing:4px;
  text-transform:uppercase;background:rgba(229,171,51,.07)}}
.pill i{{width:9px;height:9px;border-radius:50%;background:#E5AB33;box-shadow:0 0 12px #E5AB33}}
main{{flex:1;display:flex;flex-direction:column;justify-content:center}}
h1{{font-weight:700;font-size:92px;line-height:1.05;letter-spacing:-2.5px}}
.gold{{background:{GOLD_GRAD};-webkit-background-clip:text;background-clip:text;color:transparent}}
.u{{background:linear-gradient(transparent 46%,rgba(229,171,51,.40) 46%,rgba(229,171,51,.40) 80%,transparent 80%);
  padding:0 4px;margin:0 -4px}}
.kick{{color:#E5AB33;font-size:24px;font-weight:500;letter-spacing:5px;text-transform:uppercase;margin-bottom:28px;
  display:flex;align-items:center;gap:16px}}
.kick:before{{content:"";width:46px;height:2px;background:#E5AB33}}
.body{{font-size:33px;line-height:1.5;color:#C9C2B6;font-weight:300;max-width:880px;margin-top:34px}}
.body b{{color:#F5F2EC;font-weight:500}}
footer{{display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgba(229,171,51,.22);padding-top:28px}}
.site{{font-size:27px;font-weight:500;color:#EDE6D9;display:flex;gap:14px;align-items:center;letter-spacing:.5px}}
.site .dot{{width:12px;height:12px;border-radius:50%;background:#E5AB33}}
.cta{{background:{GOLD_GRAD};color:#140f06;font-weight:700;font-size:26px;padding:16px 26px 16px 30px;border-radius:999px;
  display:inline-flex;align-items:center;gap:12px;box-shadow:0 12px 40px rgba(229,171,51,.30)}}
.glass{{background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.02));border:1px solid rgba(255,255,255,.11);
  border-radius:28px;box-shadow:0 30px 80px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.08)}}
"""


# ---------- card templates: each returns the <main> inner HTML (+ optional ghost) ----------

def t_statement(s, hl):
    return f"""<div class="kick">{fmt(s.get('kicker'))}</div>
<h1>{fmt(s['headline'], hl)}</h1>
<p class="body">{fmt(s.get('body'))}</p>"""


def t_panel(s, hl):
    rows = "".join(
        f"""<div class="row"><div class="l"><div class="av">{html.escape(r.get('id', f'{i+1:02d}'))}</div>
<span>{fmt(r['label'])}</span></div><span class="tag {'good' if r.get('good') else 'bad'}">
{icon('check' if r.get('good') else 'x', 20, 2.4)}{html.escape(r['tag'])}</span></div>"""
        for i, r in enumerate(s["rows"]))
    return f"""<style>
.panel{{margin-top:44px;padding:26px 34px 10px}}
.ph{{display:flex;justify-content:space-between;align-items:center;font-size:21px;color:#9b9384;letter-spacing:3px;
  text-transform:uppercase;padding-bottom:18px;border-bottom:1px solid rgba(255,255,255,.08)}}
.ph i{{width:12px;height:12px;border-radius:50%;display:inline-block;background:#3a342b;margin-left:9px}}
.ph i:first-child{{background:#E5AB33}}
.row{{display:flex;align-items:center;justify-content:space-between;padding:19px 0;font-size:29px;
  border-bottom:1px dashed rgba(255,255,255,.08)}} .row:last-child{{border:0}}
.row .l{{display:flex;gap:20px;align-items:center;color:#E9E3D8}}
.av{{width:50px;height:50px;border-radius:14px;background:rgba(229,171,51,.12);display:grid;place-items:center;
  font-size:19px;color:#E5AB33;font-weight:500}}
.tag{{display:inline-flex;align-items:center;gap:8px;font-size:21px;padding:9px 18px;border-radius:999px;font-weight:500}}
.bad{{background:rgba(255,255,255,.05);color:#B9B1A3;border:1px solid rgba(255,255,255,.14)}}
.good{{background:rgba(229,171,51,.15);color:#F3C969;border:1px solid rgba(229,171,51,.5)}}
</style>
<div class="kick">{fmt(s.get('kicker'))}</div>
<h1 style="font-size:84px">{fmt(s['headline'], hl)}</h1>
<div class="panel glass"><div class="ph"><span>{html.escape(s.get('panel_title', 'Lead log'))}</span>
<span><i></i><i></i><i></i></span></div>{rows}</div>
<p class="body" style="margin-top:30px;font-size:30px">{fmt(s.get('body'))}</p>"""


def t_myth(s, hl):
    pts = "".join(f'<div class="pt"><div class="n">{i+1}</div><div>{fmt(p)}</div></div>'
                  for i, p in enumerate(s.get("points", [])))
    return f"""<style>
.lab{{display:inline-flex;gap:12px;align-items:center;font-size:22px;letter-spacing:5px;font-weight:700;
  padding:10px 20px;border-radius:12px}}
.lm{{color:#A59E92;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12)}}
.lr{{color:#140f06;background:{GOLD_GRAD}}}
.mq{{font-size:52px;font-weight:500;color:#8f897e;line-height:1.22;margin-top:22px;letter-spacing:-1px;
  text-decoration:line-through;text-decoration-color:rgba(229,171,51,.9);text-decoration-thickness:5px}}
.vs{{display:flex;align-items:center;gap:22px;margin:42px 0 38px;color:#E5AB33}}
.vs:before,.vs:after{{content:"";flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(229,171,51,.5),transparent)}}
.vs span{{width:76px;height:76px;border-radius:50%;border:1.5px solid rgba(229,171,51,.6);display:grid;place-items:center;
  transform:rotate(90deg);background:rgba(229,171,51,.06)}}
.pts{{margin-top:34px;display:grid;gap:20px}}
.pt{{display:flex;gap:22px;font-size:31px;color:#D8D1C4;align-items:center;line-height:1.35}}
.n{{min-width:52px;height:52px;border-radius:14px;border:1.5px solid rgba(229,171,51,.55);color:#E5AB33;font-weight:700;
  display:grid;place-items:center;font-size:23px}}
</style>
<div><span class="lab lm">{icon('x', 22, 2.6)}MYTH</span></div>
<div class="mq">{fmt(s['myth'])}</div>
<div class="vs"><span>{icon('arrow', 34, 2)}</span></div>
<div><span class="lab lr">{icon('check', 22, 2.8)}REALITY</span></div>
<h1 style="font-size:78px;margin-top:22px">{fmt(s['headline'], hl)}</h1>
<div class="pts">{pts}</div>"""


def t_cta(s, hl):
    tiles = "".join(f"""<div class="tile glass"><div class="ic">{icon(t.get('icon', 'spark'), 46)}</div>
<div class="tl">{html.escape(t['label'])}</div><div class="q">?</div></div>""" for t in s.get("tiles", []))
    return f"""<style>
.tiles{{display:grid;grid-template-columns:repeat({max(1, len(s.get('tiles', [])))},1fr);gap:20px;margin-top:46px}}
.tile{{position:relative;padding:30px 26px;border-radius:24px}}
.ic{{width:82px;height:82px;border-radius:22px;display:grid;place-items:center;color:#F3C969;
  background:radial-gradient(circle at 30% 20%,rgba(229,171,51,.35),rgba(229,171,51,.08));border:1px solid rgba(229,171,51,.35)}}
.tl{{font-size:29px;font-weight:500;margin-top:24px;line-height:1.2}}
.q{{position:absolute;top:18px;right:24px;font-size:44px;font-weight:700;color:rgba(229,171,51,.35)}}
.big{{margin-top:44px;font-size:32px;padding:24px 36px 24px 40px}}
</style>
<div class="kick">{fmt(s.get('kicker'))}</div>
<h1>{fmt(s['headline'], hl)}</h1>
<div class="tiles">{tiles}</div>
<p class="body" style="font-size:31px">{fmt(s.get('body'))}</p>
<div><span class="cta big">{html.escape(s.get('button', 'Book a Growth Consultation'))}{icon('arrow', 30, 2.6)}</span></div>"""


def t_photo(s, hl):
    """Full-bleed stock photo on top, fading into the dark brand canvas; headline below."""
    return f"""<style>
.ph-img{{position:absolute;left:0;right:0;top:0;height:68%;background:url({photo_uri(s['photo'])}) center/cover;
  filter:saturate(.85) contrast(1.05)}}
.ph-img:after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,5,4,.70) 0%,rgba(6,5,4,.05) 24%,
  rgba(6,5,4,.15) 55%,#080706 100%)}}
.ph-tint{{position:absolute;left:0;right:0;top:0;height:68%;background:linear-gradient(135deg,rgba(229,171,51,.20),transparent 55%);
  mix-blend-mode:soft-light}}
main.ph{{justify-content:flex-end;padding-bottom:34px}}
.pill{{background:rgba(8,7,6,.72);backdrop-filter:blur(8px)}}
</style>
<div class="kick">{fmt(s.get('kicker'))}</div>
<h1 style="font-size:84px">{fmt(s['headline'], hl)}</h1>
<p class="body" style="margin-top:24px;font-size:31px">{fmt(s.get('body'))}</p>"""


@lru_cache
def photo_uri(path):
    return "data:image/jpeg;base64," + _b64(path if os.path.isabs(path) else os.path.join(HERE, path))


TEMPLATES = {"photo": t_photo, "statement": t_statement, "panel": t_panel, "myth": t_myth, "cta": t_cta}


def card_html(spec, logo_src, size=(1080, 1350)):
    w, h = size
    hl = spec.get("highlight", [])
    tpl = spec.get("template", "statement")
    inner = TEMPLATES[tpl](spec, hl)
    ghost = spec.get("ghost", "")
    ghost_html = (f'<div class="ghost" style="font-size:{spec.get("ghost_size", 380)}px;right:-30px;bottom:215px">'
                  f'{html.escape(ghost)}</div>') if ghost else ""
    tag = spec.get("tag") or spec.get("kicker", "")
    footer_cta = "" if tpl == "cta" else \
        f'<span class="cta">{html.escape(spec.get("cta", "Learn more"))}{icon("arrow", 26, 2.6)}</span>'
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{base_css(w, h)}</style></head><body>
<div class="c">{'<div class="ph-img"></div><div class="ph-tint"></div>' if tpl == "photo" else ""}<div class="glow g1"></div><div class="glow g2"></div><div class="grid"></div>{ghost_html}
<div class="in"><header><img src="{logo_uri(logo_src)}"><span class="pill"><i></i>{html.escape(spec.get('series', tag))}</span></header>
<main class="{'ph' if tpl == 'photo' else ''}">{inner}</main>
<footer><span class="site"><span class="dot"></span>digitaldignity.in</span>{footer_cta}</footer></div>
<div class="grain"></div></div></body></html>"""


def chrome_path():
    return os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")


def shoot(html_str, out, size):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=chrome_path())  # None -> Playwright's bundled Chromium
        pg = b.new_page(viewport={"width": size[0], "height": size[1]})
        pg.set_content(html_str)
        pg.evaluate("document.fonts.ready.then(()=>1)")
        pg.screenshot(path=out, type="jpeg", quality=93)
        b.close()
    return out


def card(spec, out, logo_src=os.path.join(HERE, "logo.png"), size=(1080, 1350)):
    return shoot(card_html(spec, logo_src, size), out, size)
