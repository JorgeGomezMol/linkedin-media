#!/usr/bin/env python3
"""Render 1200x627 LinkedIn post graphics for Ardent Lake.

Usage: python3 tools/render_ardent.py specs.json [contact_sheet.png]
Run from the repo root. specs.json is a list of objects with "file" plus an
image spec (see AL brief): type market | desk | numbers | read | ledger
(layout pack | vs | caption). Only use text that appears in the post.
Palette: Ink #0E1116, Mist #EEF2F5, Deep Lake #12324F, Steel #9DB8D0,
Ember #E2552D (accent only). Fonts: Inter Display (system), Newsreader
Italic and JetBrains Mono (tools/fonts).
"""
import html, json, os, sys
from playwright.sync_api import sync_playwright

E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "tools", "fonts")
BRAND = os.path.join(ROOT, "ardentlake", "brand")
INK, MIST, DEEP, STEEL, EMBER = "#0E1116", "#EEF2F5", "#12324F", "#9DB8D0", "#E2552D"
LABEL = {"market": "AL/01 · MARKET NOTES", "desk": "AL/02 · THE DESK", "numbers": "AL/03 · BY THE NUMBERS",
         "read": "AL/04 · WORTH A READ", "ledger": "AL/05 · OFF THE LEDGER"}
FOOT = "Chicago · Tampa · Bogotá"
DISC = "Educational content only. Not investment, tax or legal advice."

CSS = f"""
@font-face{{font-family:NR;src:url('file://{FONTS}/Newsreader-Italic[opsz,wght].ttf');font-style:italic}}
@font-face{{font-family:JB;src:url('file://{FONTS}/JetBrainsMono[wght].ttf')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1200px;height:627px;overflow:hidden}}
body{{font-family:'Inter Display','Inter',sans-serif;-webkit-font-smoothing:antialiased;position:relative}}
.top{{position:absolute;left:72px;right:72px;top:52px;display:flex;justify-content:space-between;align-items:center}}
.lab{{font-family:JB;font-size:15px;letter-spacing:.12em}}
.wm{{height:24px}}
.main{{position:absolute;left:72px;right:72px;top:118px;bottom:96px;display:flex;flex-direction:column;justify-content:center;overflow:hidden}}
.foot{{position:absolute;left:72px;right:72px;bottom:44px;display:flex;justify-content:space-between;align-items:center;font-family:JB;font-size:12px;letter-spacing:.06em;padding-top:14px}}
.title{{font-weight:600;letter-spacing:-.025em;line-height:1.06}}
.accent{{font-family:NR;font-style:italic;line-height:1.2}}
.sub{{font-size:23px;line-height:1.42}}
.bar{{width:72px;height:6px;background:{EMBER};margin:22px 0}}
ul{{list-style:none;margin-top:22px}}
li{{font-size:22px;line-height:1.35;margin-top:10px;padding-left:38px;position:relative}}
li:before{{content:'';position:absolute;left:0;top:.62em;width:22px;height:3px;background:{EMBER}}}
.big{{font-weight:600;letter-spacing:-.04em;line-height:.9}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:26px}}
.cell{{padding:20px 22px;min-height:96px}}
.cell .i{{font-family:JB;font-size:13px}}
.cell .t{{font-size:25px;font-weight:600;margin-top:6px;line-height:1.2}}
"""

FIT = """() => {const m=document.querySelector('.main');let g=0;
const els=[...document.querySelectorAll('.title,.accent,.sub,li,.big,.cell .t,.punch,.setup,.col p')];
while(m.scrollHeight>m.clientHeight+1&&g<40){els.forEach(e=>{e.style.fontSize=(parseFloat(getComputedStyle(e).fontSize)*0.95)+'px'});g++}
return g}"""


def frame(bg, fg, labc, footc, rule, wm, inner, left_foot=FOOT):
    wmsrc = f"file://{BRAND}/{wm}.svg"
    return f"""<html><head><meta charset="utf-8"><style>{CSS}
body{{background:{bg};color:{fg}}} .foot{{border-top:1px solid {rule};color:{footc}}}</style></head><body>
<div class="top"><span class="lab" style="color:{labc}">{{LABEL}}</span><img class="wm" src="{wmsrc}"></div>
<div class="main">{inner}</div>
<div class="foot"><span>{E(left_foot)}</span><span>{E(DISC)}</span></div></body></html>"""


def build(s):
    t = s["type"]
    if t == "market":
        inner = f'<div class="title" style="font-size:54px">{E(s["title"])}</div><div class="bar"></div>'
        if s.get("sub"): inner += f'<div class="sub" style="color:#C9D6E2;max-width:960px">{E(s["sub"])}</div>'
        if s.get("bullets"): inner += "<ul>" + "".join(f'<li style="color:#FFFFFF">{E(b)}</li>' for b in s["bullets"][:3]) + "</ul>"
        h = frame(INK, "#FFFFFF", STEEL, "#7D8B99", "#26313D", "wordmark-white", inner, s.get("source") or FOOT)
    elif t == "desk":
        inner = f'<div class="title" style="font-size:66px">{E(s["title"])}</div>'
        if s.get("accent"): inner += f'<div class="accent" style="font-size:34px;color:{DEEP};margin-top:12px">{E(s["accent"])}</div>'
        inner += '<div class="bar"></div>'
        if s.get("sub"): inner += f'<div class="sub" style="color:#3E4C5A;max-width:960px">{E(s["sub"])}</div>'
        h = frame(MIST, INK, DEEP, "#5B6B7A", "#C5D0DA", "wordmark-ink", inner)
    elif t == "numbers":
        inner = f'<div class="big" style="font-size:150px;color:#FFFFFF">{E(s["big"])}</div><div class="bar"></div>'
        inner += f'<div class="title" style="font-size:40px">{E(s["title"])}</div>'
        if s.get("sub"): inner += f'<div class="sub" style="color:#C9D6E2;margin-top:14px;max-width:980px">{E(s["sub"])}</div>'
        h = frame(DEEP, "#FFFFFF", STEEL, "#9DB8D0", "#2A4A69", "wordmark-white", inner, s.get("source") or FOOT)
    elif t == "read":
        inner = f'<div class="title" style="font-size:56px">{E(s["title"])}</div>'
        if s.get("org"): inner += f'<div class="accent" style="font-size:32px;color:{DEEP};margin-top:12px">{E(s["org"])}</div>'
        inner += '<div class="bar"></div>'
        if s.get("sub"): inner += f'<div class="sub" style="color:#3E4C5A;max-width:960px">{E(s["sub"])}</div>'
        h = frame("#FFFFFF", INK, DEEP, "#5B6B7A", "#DCE3EA", "wordmark-ink", inner)
    elif t == "ledger":
        lay = s.get("layout")
        if lay == "pack":
            cells = ""
            for i, it in enumerate(s["items"][:4]):
                bc = EMBER if i == 3 else "#3B5876"
                ic = EMBER if i == 3 else STEEL
                cells += f'<div class="cell" style="border:1.5px solid {bc}"><div class="i" style="color:{ic}">0{i+1}</div><div class="t">{E(it)}</div></div>'
            inner = f'<div class="accent" style="font-size:38px;color:#FFFFFF">{E(s["title"])}</div><div class="grid">{cells}</div>'
            h = frame(DEEP, "#FFFFFF", STEEL, "#9DB8D0", "#2A4A69", "wordmark-white", inner)
        elif lay == "vs":
            def col(title, items, c):
                return (f'<div class="col" style="flex:1;display:flex;flex-direction:column;gap:14px">'
                        f'<div style="font-family:JB;font-size:15px;letter-spacing:.12em;color:{c}">{E(title.upper())}</div>'
                        + "".join(f'<p style="font-size:30px;font-weight:600;line-height:1.2">{E(x)}</p>' for x in items[:3]) + "</div>")
            inner = (f'<div style="display:flex;gap:56px;align-items:flex-start">{col(s["left_title"], s["left"], STEEL)}'
                     f'<div style="width:2px;align-self:stretch;background:#26313D;position:relative"><div style="position:absolute;left:-5px;top:0;width:12px;height:40px;background:{EMBER}"></div></div>'
                     f'{col(s["right_title"], s["right"], EMBER)}</div>')
            h = frame(INK, "#FFFFFF", STEEL, "#7D8B99", "#26313D", "wordmark-white", inner)
        else:  # caption
            inner = (f'<div class="setup accent" style="font-size:40px;color:{DEEP}">{E(s["setup"])}</div><div class="bar"></div>'
                     f'<div class="punch title" style="font-size:64px">{E(s["punch"])}</div>')
            h = frame(MIST, INK, DEEP, "#5B6B7A", "#C5D0DA", "wordmark-ink", inner)
    else:
        raise ValueError(t)
    return h.replace("{LABEL}", E(LABEL[t]))


def main():
    specs = json.load(open(sys.argv[1]))
    sheet = sys.argv[2] if len(sys.argv) > 2 else None
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 627})
        for s in specs:
            path = os.path.join(ROOT, "_render_tmp.html")
            open(path, "w").write(build(s))
            pg.goto("file://" + path)
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(150)
            g = pg.evaluate(FIT)
            pg.screenshot(path=os.path.join(ROOT, s["file"]))
            print(s["file"], f"shrink {g}" if g else "")
        os.remove(path)
        b.close()
    if sheet:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        from render_brand import make_sheet
        make_sheet([os.path.join(ROOT, s["file"]) for s in specs], sheet)


if __name__ == "__main__":
    main()
