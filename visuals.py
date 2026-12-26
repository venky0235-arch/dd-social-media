"""Story graphics for reel scenes (reel.py, graphic style): a scene's "visual": {"type": ..., ...} replaces the icon ring.
Types: spend (rupee figure + silent phone), compare (wrong vs right card), form (long form shrinking), timer (countdown
ring + ringing phone), versus (two big numbers), cta (comment bubble). All animation is CSS keyed to scene time.
"""
import html

GOLD = "#E5AB33"
BOX = "position:absolute;left:84px;right:84px;top:800px;height:580px;display:flex;align-items:center;justify-content:center"
CSS = f"""<style>
@keyframes vin{{from{{opacity:0;transform:translateY(40px) scale(.96)}}to{{opacity:1;transform:none}}}}
@keyframes shake{{0%,100%{{transform:rotate(0)}}20%{{transform:rotate(-12deg)}}40%{{transform:rotate(10deg)}}60%{{transform:rotate(-8deg)}}80%{{transform:rotate(6deg)}}}}
@keyframes strike{{from{{width:0}}to{{width:110%}}}}
@keyframes pop{{0%{{opacity:0;transform:scale(.4)}}70%{{transform:scale(1.12)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes shrink{{from{{max-height:44px;margin-bottom:16px;opacity:1}}to{{max-height:0;margin-bottom:0;opacity:0}}}}
@keyframes dash{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:754}}}}
@keyframes ring{{0%,100%{{transform:rotate(0)}}25%{{transform:rotate(-14deg)}}75%{{transform:rotate(14deg)}}}}
.vc{{background:linear-gradient(160deg,rgba(255,255,255,.08),rgba(255,255,255,.02));border:1px solid rgba(243,238,230,.16);
  border-radius:30px;box-shadow:0 30px 80px rgba(0,0,0,.5)}}
.vl{{font-size:26px;letter-spacing:5px;text-transform:uppercase;font-weight:700;color:rgba(243,238,230,.6)}}
.vn{{font-weight:800;line-height:1;letter-spacing:-1px}}
.bad{{color:#E0614F}} .ok{{color:#5BBF8A}} .gd{{color:{GOLD}}}
</style>"""


def _phone(size, col):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{col}" stroke-width="1.7">'
            '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3'
            'a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>')


def spend(v):
    return f"""<div style="{BOX};flex-direction:column;gap:40px">
<div class="vc" style="padding:40px 60px;text-align:center;animation:vin .6s .2s both"><div class="vl">Ad spend</div>
<div class="vn gd" style="font-size:150px">{html.escape(v.get('amount', '₹2,00,000'))}</div></div>
<div style="display:flex;align-items:center;gap:30px;animation:vin .6s 1.1s both">
<div style="animation:shake .8s 1.6s 2 both">{_phone(120, '#F3EEE6')}</div>
<div class="vn bad" style="font-size:110px">{html.escape(v.get('calls', '0 calls'))}</div></div></div>"""


def compare(v):
    def card(lab, ok, delay):
        mark = '<span class="ok" style="font-size:70px">✓</span>' if ok else '<span class="bad" style="font-size:70px">✗</span>'
        btn = (f'<div style="margin:18px auto 0;width:70%;height:56px;border-radius:14px;background:{GOLD}"></div>' if ok else
               ''.join('<div style="height:16px;border-radius:8px;background:rgba(243,238,230,.18);margin:12px 0"></div>' for _ in range(5)))
        return (f'<div class="vc" style="width:400px;padding:30px;animation:vin .6s {delay}s both">'
                f'<div style="display:flex;justify-content:space-between;align-items:center"><span class="vl">{html.escape(lab)}</span>{mark}</div>'
                f'<div style="height:110px;border-radius:16px;background:rgba(243,238,230,.1);margin-top:18px"></div>{btn}</div>')
    return f'<div style="{BOX};gap:36px">{card(v.get("bad", "Homepage"), False, .3)}{card(v.get("good", "Landing page"), True, 1.4)}</div>'


def form(v):
    keep = v.get("keep", ["Name", "Phone", "Requirement"])
    extra = v.get("extra", ["Email", "Company", "City", "Budget", "Designation", "Website", "Message"])
    row = lambda lab, cls, st: (f'<div style="{st}overflow:hidden;max-height:44px;margin-bottom:16px;display:flex;gap:18px;align-items:center">'
                                f'<span style="width:190px;font-size:24px;color:rgba(243,238,230,.65)">{html.escape(lab)}</span>'
                                f'<span style="flex:1;height:40px;border-radius:10px;border:1px solid rgba(243,238,230,.22)"></span></div>')
    rows = [row(k, "", "") for k in keep[:1]] + [row(x, "", f"animation:shrink .3s {.6 + i * .1:.2f}s both;") for i, x in enumerate(extra)] \
        + [row(k, "", "") for k in keep[1:]]
    return (f'<div style="{BOX}"><div class="vc" style="width:640px;padding:34px 40px;animation:vin .5s .2s both">'
            f'<div style="display:flex;justify-content:space-between;margin-bottom:22px"><span class="vl">Enquiry form</span>'
            f'<span class="vn ok" style="font-size:44px;animation:pop .5s 1.5s both">3 fields</span></div>{"".join(rows)}'
            f'<div style="height:64px;border-radius:14px;background:{GOLD};margin-top:10px"></div></div></div>')


def timer(v, dur):
    return f"""<div style="{BOX};gap:70px">
<div style="position:relative;width:300px;height:300px;animation:vin .5s .2s both">
<svg width="300" height="300" viewBox="0 0 300 300" style="transform:rotate(-90deg)"><circle cx="150" cy="150" r="120" stroke="rgba(243,238,230,.12)" stroke-width="16" fill="none"/>
<circle cx="150" cy="150" r="120" stroke="{GOLD}" stroke-width="16" fill="none" stroke-linecap="round" stroke-dasharray="754"
 style="animation:dash {max(dur - .6, 1):.2f}s .3s linear both"/></svg>
<div class="vn gd" style="position:absolute;inset:0;display:grid;place-items:center;font-size:96px">{html.escape(v.get('label', '5:00'))}</div></div>
<div style="animation:vin .5s .9s both"><div style="animation:ring .25s 1.2s 8 both">{_phone(170, '#5BBF8A')}</div></div></div>"""


def delay(v):
    """Enquiry time vs call-back time: the gap is the point."""
    a, b, gap = v.get("enquiry", "10:04 PM"), v.get("called", "9:40 AM"), v.get("gap", "11 hours later")
    return f"""<div style="{BOX};flex-direction:column;gap:26px">
<div class="vc" style="padding:30px 44px;display:flex;gap:26px;align-items:center;animation:vin .5s .2s both">{_phone(80, GOLD)}
<div><div class="vl">New enquiry</div><div class="vn gd" style="font-size:88px">{html.escape(a)}</div></div></div>
<div class="vl bad" style="font-size:30px;animation:pop .4s 1s both">↓ {html.escape(gap)} ↓</div>
<div class="vc" style="padding:30px 44px;display:flex;gap:26px;align-items:center;animation:vin .5s 1.4s both">{_phone(80, '#7F95BD')}
<div><div class="vl">Called back</div><div class="vn" style="font-size:88px;color:#7F95BD">{html.escape(b)}</div></div></div></div>"""


def versus(v):
    fs = 96 if max(len(v['left'][1]), len(v['right'][1])) <= 6 else 72  # long words must fit two cards side by side
    return f"""<div style="{BOX};gap:40px">
<div class="vc" style="padding:40px 46px;text-align:center;animation:vin .5s .2s both"><div class="vl">{html.escape(v['left'][0])}</div>
<div class="vn gd" style="font-size:{fs}px">{html.escape(v['left'][1])}</div></div>
<div class="vn" style="font-size:90px;color:{GOLD};animation:pop .4s .9s both">≠</div>
<div class="vc" style="padding:40px 46px;text-align:center;animation:vin .5s 1.2s both"><div class="vl">{html.escape(v['right'][0])}</div>
<div class="vn bad" style="font-size:{fs}px">{html.escape(v['right'][1])}</div></div></div>"""


def cta(v):
    return f"""<div style="{BOX}"><div class="vc" style="padding:40px 50px;display:flex;gap:28px;align-items:center;animation:pop .6s .3s both">
<div style="width:96px;height:96px;border-radius:50%;background:{GOLD};display:grid;place-items:center;font-size:50px">💬</div>
<div><div class="vl">Comment</div><div class="vn gd" style="font-size:120px">{html.escape(v.get('word', 'AUDIT'))}</div></div></div></div>"""


def render(v, dur):
    t = v["type"]
    body = timer(v, dur) if t == "timer" else {"spend": spend, "compare": compare, "form": form, "versus": versus, "cta": cta, "delay": delay}[t](v)
    return CSS + body


if __name__ == "__main__":  # self-check: every type renders
    for v in [{"type": "spend"}, {"type": "compare"}, {"type": "form"}, {"type": "timer"},
              {"type": "versus", "left": ["Clicks", "2,340"], "right": ["Leads", "0"]}, {"type": "cta"}, {"type": "delay"}]:
        assert "<div" in render(v, 4.0), v
    print("ok")
