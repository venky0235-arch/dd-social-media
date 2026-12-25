"""Festival greeting card (gold, hand-drawn SVG kites) — Makar Sankranti / Pongal.
python3 festive.py media/<date>-sankranti.jpg
"""
import sys, random
import design, pop

W, H = 1080, 1350


def kite(x, y, s, rot, fill, line="#121212", tail_seed=0):
    r = random.Random(tail_seed)
    tail = " ".join(f"{x + r.uniform(-30, 30):.0f},{y + s * 1.2 + i * 46:.0f}" for i in range(6))
    bows = "".join(f'<path d="M{x + r.uniform(-30, 30) - 14:.0f} {y + s * 1.2 + i * 46:.0f} l14 -8 l14 8 l-14 8z" fill="{fill}"/>'
                   for i in range(1, 6, 2))
    return (f'<g transform="rotate({rot} {x} {y})"><path d="M{x} {y - s} L{x + s * .75} {y} L{x} {y + s * 1.2} L{x - s * .75} {y}Z" '
            f'fill="{fill}" stroke="{line}" stroke-width="3"/><path d="M{x} {y - s} V{y + s * 1.2} M{x - s * .75} {y} H{x + s * .75}" '
            f'stroke="{line}" stroke-width="2" opacity=".55"/><polyline points="{x},{y + s * 1.2} {tail}" fill="none" stroke="{line}" '
            f'stroke-width="2"/>{bows}</g>')


def html():
    kites = (kite(780, 330, 120, 14, "#121212", "#121212", 1) + kite(300, 470, 80, -12, "#FFFFFF", "#121212", 2)
             + kite(870, 640, 60, 20, "#B3261E", "#121212", 3) + kite(170, 260, 50, -18, "#121212", "#121212", 4))
    strings = ('<path d="M780 474 C 700 800, 620 1000, 540 1180" stroke="#121212" stroke-width="2" fill="none" opacity=".5"/>'
               '<path d="M300 566 C 360 820, 460 1000, 540 1180" stroke="#121212" stroke-width="2" fill="none" opacity=".5"/>')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{pop.fonts()}
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:{W}px;height:{H}px;overflow:hidden}}
.c{{position:relative;width:{W}px;height:{H}px;background:radial-gradient(120% 90% at 50% 20%,#F6CD63 0%,#E5AB33 50%,#C98B1E 100%);overflow:hidden}}
.sun{{position:absolute;left:640px;top:120px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,#FFE7A3,rgba(255,231,163,0) 70%)}}
svg.k{{position:absolute;inset:0}}
.logo{{position:absolute;left:64px;top:56px;padding:14px 20px;border-radius:14px;background:#0d0c0a}} .logo img{{height:46px;display:block}}
.hd{{position:absolute;left:0;right:0;top:760px;text-align:center}}
.script{{font-family:Script,cursive;font-size:110px;line-height:.6;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.15)}}
h1{{font-family:Anton,sans-serif;font-weight:400;font-size:124px;line-height:.95;color:#121212;letter-spacing:1px}}
.sub{{margin-top:26px;font-family:Sans,sans-serif;font-size:34px;font-weight:700;color:#121212}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:78px;background:#0d0c0a;display:flex;align-items:center;justify-content:center;
  font-family:Sans,sans-serif;font-size:24px;font-weight:700;letter-spacing:4px;color:#E5AB33}}
</style></head><body><div class="c"><div class="sun"></div>
<svg class="k" viewBox="0 0 {W} {H}">{kites}</svg>
<div class="logo"><img src="{design.logo_uri(design.HERE + '/logo.png')}"></div>
<div class="hd"><div class="script">Happy</div><h1>MAKAR SANKRANTI</h1><div class="sub">May your business fly higher this year. Happy Pongal &amp; Lohri.</div></div>
<div class="bar">FROM ALL OF US AT DIGITAL DIGNITY · DIGITALDIGNITY.IN</div></div></body></html>"""


if __name__ == "__main__":
    design.shoot(html(), sys.argv[1], (W, H))
