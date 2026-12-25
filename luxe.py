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


# ---- Infographic cards: the graphic tells the story; kicker names who it is for; headline <= 8 words ----
VIS_CSS = f"""
.c{{background:radial-gradient(80% 55% at 70% 30%,#20180c 0%,#0A0908 65%)}}
.mid{{flex:1;display:flex;flex-direction:column;padding:30px 0 34px}}
.vis{{flex:1;display:flex;align-items:center;justify-content:center;position:relative}}
.panel{{background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(255,255,255,.02));border:1px solid rgba(243,238,230,.14);
  border-radius:26px;box-shadow:0 30px 80px rgba(0,0,0,.45)}}
.lab{{font-size:19px;letter-spacing:4px;text-transform:uppercase;color:rgba(243,238,230,.62);font-weight:600}}
.num{{font-family:Display,serif;font-variant-numeric:lining-nums;line-height:1}}
.gold{{color:{GOLD}}}
.ex{{position:absolute;right:0;bottom:0;font-size:15px;letter-spacing:2px;text-transform:uppercase;color:rgba(243,238,230,.38)}}
.kick{{font-size:19px;letter-spacing:6px;text-transform:uppercase;color:{GOLD};font-weight:600;margin-bottom:22px}}
.chip{{display:inline-block;font-size:19px;font-weight:600;padding:10px 18px;border-radius:30px;border:1px solid {GOLD};color:#F3EEE6;background:rgba(217,164,65,.14)}}
"""
PHONE = ('<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 '
         '19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 '
         '2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>')


def _vis(s, css, visual):
    ex = '<div class="ex">Illustrative example</div>' if s.get("example") else ""
    return (f"<style>{VIS_CSS}{css}h1{{font-size:{s.get('size', 108)}px}}</style>",
            f'<div class="mid"><div class="vis">{visual}{ex}</div><div><div class="kick">{fmt(s.get("kicker"))}</div>'
            f'<h1>{fmt(s["headline"])}</h1></div></div>')


def t_funnel(s):
    """Leaky funnel: stages [{label, value}] narrowing, with drips between them."""
    st = s["stages"]
    rows = []
    for i, x in enumerate(st):
        w = 100 - i * (62 / max(len(st) - 1, 1))
        last = i == len(st) - 1
        rows.append(f'<div class="st{" last" if last else ""}" style="width:{w}%"><span>{html.escape(x["label"])}</span>'
                    f'<b class="num">{html.escape(x["value"])}</b></div>')
        if not last:
            rows.append('<div class="leak"><i></i><i></i><i></i><em>leak</em></div>')
    css = f"""
.fun{{width:100%;display:flex;flex-direction:column;align-items:center;gap:0}}
.st{{display:flex;justify-content:space-between;align-items:center;padding:22px 34px;border-radius:18px;
  background:linear-gradient(90deg,rgba(255,255,255,.08),rgba(255,255,255,.03));border:1px solid rgba(243,238,230,.16)}}
.st span{{font-size:24px;font-weight:600;letter-spacing:3px;text-transform:uppercase;color:rgba(243,238,230,.75)}}
.st b{{font-size:64px;font-weight:500}}
.st.last{{border-color:{GOLD};background:rgba(217,164,65,.14)}} .st.last b{{color:{GOLD}}}
.leak{{height:64px;position:relative;width:60%;display:flex;justify-content:flex-end;align-items:center;gap:10px;padding-right:6px}}
.leak i{{width:10px;height:14px;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;background:{GOLD};opacity:.75}}
.leak i:nth-child(2){{transform:translateY(12px);opacity:.5}} .leak i:nth-child(3){{transform:translateY(24px);opacity:.3}}
.leak em{{font-style:normal;font-size:16px;letter-spacing:3px;text-transform:uppercase;color:{GOLD};margin-left:8px}}
"""
    return _vis(s, css, f'<div class="fun">{"".join(rows)}</div>')


def t_bars(s):
    """Before/after bars (relative heights, no invented absolutes): bars [{label, pct, gold?}], badge, chip."""
    bars = "".join(f'<div class="bc"><div class="bar{" g" if b.get("gold") else ""}" style="height:{b["pct"]}%"></div>'
                   f'<div class="bl">{html.escape(b["label"])}</div></div>' for b in s["bars"])
    css = f"""
.wrap{{width:100%;height:100%;display:flex;flex-direction:column;justify-content:center;gap:26px;padding:10px 0}}
.top2{{display:flex;justify-content:space-between;align-items:center}}
.chart{{height:520px;display:flex;align-items:flex-end;justify-content:center;gap:120px;border-bottom:1px solid rgba(243,238,230,.25);padding:0 60px}}
.bc{{height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;width:200px}}
.bar{{width:100%;border-radius:16px 16px 0 0;background:linear-gradient(180deg,rgba(243,238,230,.32),rgba(243,238,230,.12))}}
.bar.g{{background:linear-gradient(180deg,#F1D08A,#B37D2C)}}
.bl{{position:absolute;transform:translateY(46px);font-size:22px;letter-spacing:4px;text-transform:uppercase;color:rgba(243,238,230,.7);font-weight:600}}
.badge{{font-family:Display,serif;font-size:66px;line-height:1}} .badge small{{display:block;font-family:Sans;font-size:19px;letter-spacing:4px;text-transform:uppercase;color:rgba(243,238,230,.62);margin-top:8px}}
"""
    vis = (f'<div class="wrap"><div class="top2"><div class="lab">{html.escape(s.get("label", ""))}</div>'
           f'<span class="chip">{html.escape(s.get("chip", ""))}</span></div><div class="chart">{bars}</div>'
           f'<div style="height:34px"></div></div>')
    if s.get("badge"):
        note = f'<small>{html.escape(s["badge_note"])}</small>' if s.get("badge_note") else ""
        vis = vis.replace('<div class="chart">', f'<div class="badge gold" style="text-align:right">{html.escape(s["badge"])}{note}</div><div class="chart">', 1)
    return _vis(s, css, vis)


def t_timeline(s):
    """Lead going cold: points [{t, label}] from hot (gold) to cold (grey), phone icon at each."""
    pts = s["points"]
    n = len(pts)
    items = []
    for i, p in enumerate(pts):
        k = i / max(n - 1, 1)  # 0 hot -> 1 cold
        col = f"rgb({int(229 - 120 * k)},{int(171 - 40 * k)},{int(51 + 120 * k)})"
        items.append(f'<div class="pt"><div class="dot" style="border-color:{col};box-shadow:0 0 {int(40 * (1 - k))}px {col}">'
                     f'{PHONE.format(s=40, c=col)}</div><div class="t num" style="color:{col}">{html.escape(p["t"])}</div>'
                     f'<div class="pl">{html.escape(p.get("label", ""))}</div></div>')
    css = """
.tl{width:100%;position:relative;display:flex;justify-content:space-between;padding:0 10px}
.tl:before{content:"";position:absolute;left:60px;right:60px;top:56px;height:4px;border-radius:4px;
  background:linear-gradient(90deg,#E5AB33,#6D83A8)}
.pt{position:relative;display:flex;flex-direction:column;align-items:center;width:200px}
.dot{width:112px;height:112px;border-radius:50%;border:3px solid;background:#0F0D0B;display:grid;place-items:center}
.t{font-size:64px;margin-top:26px} .pl{font-size:20px;letter-spacing:3px;text-transform:uppercase;color:rgba(243,238,230,.62);margin-top:8px;font-weight:600}
.therm{position:absolute;top:-150px;left:0;right:0;display:flex;justify-content:space-between;font-size:22px;letter-spacing:5px;text-transform:uppercase;font-weight:700}
"""
    vis = (f'<div class="tl"><div class="therm"><span style="color:#E5AB33">Hot lead</span><span style="color:#6D83A8">Cold lead</span></div>'
           f'{"".join(items)}</div>')
    return _vis(s, css, vis)


def t_checklist(s):
    """Scorecard panel: rows [{label, ok}] with gold ticks / empty rings."""
    tick = ('<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#0A0908" stroke-width="3"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>')
    rows = "".join(f'<div class="row"><span class="ck{" on" if r.get("ok") else ""}">{tick if r.get("ok") else ""}</span>'
                   f'<span>{html.escape(r["label"])}</span></div>' for r in s["rows"])
    css = f"""
.card{{width:100%;padding:44px 52px}}
.hd{{display:flex;justify-content:space-between;align-items:center;margin-bottom:24px}}
.row{{display:flex;align-items:center;gap:30px;padding:24px 0;border-top:1px solid rgba(243,238,230,.12);font-size:36px;font-weight:500}}
.ck{{width:56px;height:56px;border-radius:50%;border:2px solid rgba(243,238,230,.35);display:grid;place-items:center;flex:none}}
.ck.on{{background:{GOLD};border-color:{GOLD}}}
.score{{font-family:Display,serif;font-size:60px;font-variant-numeric:lining-nums}}
"""
    ok = sum(1 for r in s["rows"] if r.get("ok"))
    vis = (f'<div class="panel card"><div class="hd"><span class="lab">{html.escape(s.get("label", "Marketing check"))}</span>'
           f'<span class="score gold">{ok}/{len(s["rows"])}</span></div>{rows}</div>')
    return _vis(s, css, vis)


def t_tiles(s):
    """One tired ad vs several fresh angles: left {label}, tiles [{icon, label}] (icons: star, tag, play, heart)."""
    ic = {"star": '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
          "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
          "play": '<path d="M7 4l13 8-13 8z"/>',
          "heart": '<path d="M12 20s-7-4.4-9-9a5 5 0 0 1 9-3 5 5 0 0 1 9 3c-2 4.6-9 9-9 9z"/>'}
    svg = lambda k, c, sz=54: f'<svg width="{sz}" height="{sz}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.6">{ic[k]}</svg>'
    tiles = "".join(f'<div class="tile panel">{svg(t["icon"], GOLD)}<span>{html.escape(t["label"])}</span></div>' for t in s["tiles"])
    css = f"""
.tw{{width:100%;display:grid;grid-template-columns:1fr auto 1.25fr;align-items:center;gap:34px}}
.one{{padding:30px;text-align:center;opacity:.75}}
.one .ad{{height:300px;border-radius:16px;background:rgba(243,238,230,.08);display:grid;place-items:center;margin:18px 0}}
.down{{width:100%;height:70px}}
.arr{{font-size:70px;color:{GOLD}}}
.grid4{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.tile{{height:190px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;font-size:22px;font-weight:600;
  letter-spacing:3px;text-transform:uppercase}}
"""
    left = s.get("left", {})
    vis = (f'<div class="tw"><div class="panel one"><div class="lab">{html.escape(left.get("label", "One ad"))}</div>'
           f'<div class="ad">{svg("play", "rgba(243,238,230,.5)", 70)}</div>'
           f'<svg viewBox="0 0 200 60" class="down"><polyline fill="none" stroke="#8a8a8a" stroke-width="4" points="0,8 50,14 100,26 150,40 200,54"/></svg>'
           f'<div class="lab" style="font-size:16px">{html.escape(left.get("note", ""))}</div></div>'
           f'<div class="arr">→</div><div class="grid4">{tiles}</div></div>')
    return _vis(s, css, vis)


def t_roadmap(s):
    """Rising steps: phases [{days, label}] with a growth line over them."""
    ph = s["phases"]
    steps = "".join(f'<div class="step" style="height:{36 + i * 26}%"><div class="dy num">{html.escape(p["days"])}</div>'
                    f'<div class="pl">{html.escape(p["label"])}</div></div>' for i, p in enumerate(ph))
    css = f"""
.rm{{width:100%;height:600px;position:relative;display:flex;align-items:flex-end;gap:22px}}
.step{{flex:1;border-radius:22px 22px 0 0;background:linear-gradient(180deg,rgba(255,255,255,.09),rgba(255,255,255,.02));
  border:1px solid rgba(243,238,230,.16);border-bottom:none;padding:30px 28px;display:flex;flex-direction:column;justify-content:flex-start}}
.step:last-child{{border-color:{GOLD};background:linear-gradient(180deg,rgba(217,164,65,.22),rgba(217,164,65,.04))}}
.dy{{font-size:56px}} .step:last-child .dy{{color:{GOLD}}}
.pl{{font-size:24px;letter-spacing:4px;text-transform:uppercase;color:rgba(243,238,230,.75);font-weight:600;margin-top:12px}}
.gl{{position:absolute;left:0;right:0;top:-40px;height:200px}}
"""
    vis = (f'<div class="rm"><svg class="gl" viewBox="0 0 900 200" preserveAspectRatio="none"><polyline fill="none" stroke="{GOLD}" '
           f'stroke-width="5" stroke-linejoin="round" points="0,190 150,180 300,170 420,150 560,120 700,70 820,30 900,8"/></svg>{steps}</div>')
    return _vis(s, css, vis)


TEMPLATES = {"editorial": t_editorial, "cinematic": t_cinematic, "arch": t_arch, "dashboard": t_dashboard,
             "funnel": t_funnel, "bars": t_bars, "timeline": t_timeline, "checklist": t_checklist, "tiles": t_tiles, "roadmap": t_roadmap}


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
{chips_html(spec)}<div class="grain"></div></div></body></html>"""


CHIP_CSS = """<style>
.chipx{position:absolute;z-index:7;display:flex;align-items:center;gap:18px;padding:20px 26px 20px 20px;border-radius:22px;
  background:rgba(20,17,13,.88);border:1px solid rgba(217,164,65,.5);box-shadow:0 18px 44px rgba(0,0,0,.5);white-space:nowrap;
  backdrop-filter:blur(6px)}
.chipx.light{background:rgba(255,255,255,.95);border-color:rgba(0,0,0,.06)}
.chipx .ci{width:58px;height:58px;border-radius:16px;display:grid;place-items:center;background:rgba(217,164,65,.16);color:#D9A441}
.chipx.light .ci{background:#121212}
.chipx .cl{font-size:17px;letter-spacing:2.5px;text-transform:uppercase;font-weight:700;color:rgba(243,238,230,.65)}
.chipx.light .cl{color:#6b6253}
.chipx .cv{font-family:Display,serif;font-size:50px;line-height:1.02;color:#F3EEE6;font-variant-numeric:lining-nums}
.chipx.light .cv{color:#121212}
.chipx .cv.gold{color:#E5AB33} .chipx .cv.cold{color:#7F95BD} .chipx .cv.down{color:#E0614F} .chipx .cv.ok{color:#5BBF8A}
.chipx.tile{flex-direction:column;gap:10px;padding:22px 26px;min-width:170px}
</style>"""


def chips_html(spec):
    if not spec.get("chips"):
        return ""
    out = [CHIP_CSS]
    for c in spec["chips"]:
        ic = design.icon(c["icon"], 32, 2.2) if c.get("icon") else ""
        cls = "chipx" + (" light" if c.get("light") else "") + (" tile" if c.get("tile") else "")
        out.append(f'<div class="{cls}" style="left:{c["x"]}px;top:{c["y"]}px;transform:rotate({c.get("rot", 0)}deg)">'
                   f'{"<div class=ci>" + ic + "</div>" if ic else ""}<div><div class="cl">{html.escape(c.get("label", ""))}</div>'
                   f'<div class="cv {c.get("tone", "")}">{html.escape(c.get("value", ""))}</div></div></div>')
    return "".join(out)


def t_stat(s):
    """One giant number on gold: value, arrow (down|up), line under it, chip."""
    arrow = {"down": "↓", "up": "↑"}.get(s.get("arrow"), "")
    css = """<style>
.c{background:radial-gradient(120% 90% at 50% 30%,#F2C14E 0%,#E5AB33 45%,#C98B1E 100%)}
.c .meta,.c .meta b,.c .foot,.c .cta{color:#121212;border-color:#121212}
.frame{border-color:rgba(18,18,18,.35)}
.mid{flex:1;display:flex;flex-direction:column;justify-content:center}
.kick{font-size:20px;letter-spacing:6px;text-transform:uppercase;color:#121212;font-weight:700;margin-bottom:18px}
.big{font-family:Display,serif;font-variant-numeric:lining-nums;font-size:420px;line-height:.82;color:#121212;letter-spacing:-12px;display:flex;align-items:flex-start}
.big .ar{font-family:Sans;font-size:180px;margin:40px 0 0 24px;color:#fff}
.under{font-family:Display,serif;font-size:92px;line-height:1;color:#121212;margin-top:20px}
.under em{font-style:italic;color:#fff}
.chip2{display:inline-flex;margin-top:46px;font-size:24px;font-weight:700;letter-spacing:3px;text-transform:uppercase;padding:16px 26px;border-radius:40px;background:#121212;color:#E5AB33;align-self:flex-start}
.top img{background:#0d0c0a;padding:12px 18px;border-radius:12px;height:74px}
</style>"""
    return (css, f"""<div class="mid"><div class="kick">{fmt(s.get('kicker'))}</div>
<div class="big">{html.escape(s['value'])}<span class="ar">{arrow}</span></div>
<div class="under">{fmt(s['headline']).replace('class="g"', '')}</div><div class="chip2">{html.escape(s.get('chip', ''))}</div></div>""")


TEMPLATES["stat"] = t_stat


def card(spec, out, logo_src=os.path.join(design.HERE, "logo.png"), size=(1080, 1350)):
    return design.shoot(card_html(spec, logo_src, size), out, size)
