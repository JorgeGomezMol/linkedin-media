#!/usr/bin/env python3
"""Render Ardent Lake LinkedIn post graphics — v2 "research note" style (approved 21-dic-2026).

Usage: python3 tools/render_ardent.py specs.json [contact_sheet.png]   (run anywhere)
Each spec: {"file": "ardentlake/....png", "type": ...} with fields:
  market  : title, sub, bullets[<=3], source
  desk    : title, accent (formula / short line), sub
  numbers : big, title, sub, source
  read    : title, org, sub
  ledger  : layout pack {title, items[4]} | vs {left_title,left[],right_title,right[]} | caption {setup, punch}
  tier    : title, subtitle, tiers[{label, items[]}]   (1080x1350)
Square 1200x1200 except tier. White editorial look: navy top tab, plain Inter,
no monospace labels, no italic serif. Ember (#E2552D) only as a single accent.
Charts use tools/ardent_chart.py.
"""
import html, json, os, sys, tempfile
from playwright.sync_api import sync_playwright

E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BR = os.path.join(ROOT, "ardentlake", "brand")
INK, NAVY, STEEL, EMBER, GRAY = "#1A1A1A", "#12324F", "#9DB8D0", "#E2552D", "#555555"
CAT = {"market": "Market Notes", "desk": "The Desk", "numbers": "By the Numbers", "read": "Worth a read", "ledger": "Off the Ledger"}

BASE = """*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Inter','Inter Display',sans-serif;-webkit-font-smoothing:antialiased;position:relative;overflow:hidden}
.main{position:absolute;left:80px;right:80px;top:150px;bottom:150px;display:flex;flex-direction:column;justify-content:center;overflow:hidden}
.title{font-weight:700;letter-spacing:-.02em;line-height:1.08}
.sub{font-size:30px;line-height:1.45}
ul{list-style:none;margin-top:34px}
li{font-size:29px;line-height:1.4;margin-top:14px;padding-left:36px;position:relative}
li:before{content:'';position:absolute;left:0;top:.5em;width:13px;height:13px;background:#12324F}
.box{border:4px solid #1A1A1A;padding:24px 26px;background:#FFFFFF}
.fit{}
"""
FIT = """() => {const m=document.querySelector('.main');let g=0;
const els=[...document.querySelectorAll('.fit')];
while(m.scrollHeight>m.clientHeight+1&&g<40){els.forEach(e=>{e.style.fontSize=(parseFloat(getComputedStyle(e).fontSize)*0.95)+'px'});g++}
return g}"""


def page(w, h, bg, fg, cat, inner, foot_left, logo="wordmark-ink-v2", tabc=NAVY, catc=NAVY, footc=GRAY):
    return f"""<html><head><meta charset="utf-8"><style>{BASE}
body{{width:{w}px;height:{h}px;background:{bg};color:{fg}}}</style></head><body>
<div style="position:absolute;left:80px;top:0;width:110px;height:10px;background:{tabc}"></div>
<div style="position:absolute;left:80px;top:70px;font-size:26px;font-weight:600;color:{catc}">{E(cat)}</div>
<div class="main">{inner}</div>
<div style="position:absolute;left:80px;right:80px;bottom:56px;display:flex;justify-content:space-between;align-items:flex-end;gap:30px">
<div style="font-size:18px;line-height:1.5;color:{footc}">{E(foot_left)}</div>
<img src="file://{BR}/{logo}.svg" style="height:30px;flex:none"></div></body></html>"""


DISC = "Educational content only; not investment, tax or legal advice."


def build(s):
    t = s["type"]
    if t == "market":
        inner = f'<div class="title fit" style="font-size:74px">{E(s["title"])}</div>'
        if s.get("sub"): inner += f'<div class="sub fit" style="color:#333;margin-top:30px">{E(s["sub"])}</div>'
        if s.get("bullets"): inner += "<ul>" + "".join(f'<li class="fit">{E(b)}</li>' for b in s["bullets"][:3]) + "</ul>"
        foot = (s.get("source") or "") + (". " if s.get("source") and not s["source"].endswith(".") else " ") + DISC
        return page(1200, 1200, "#FFFFFF", INK, CAT[t], inner, foot.strip()), (1200, 1200)
    if t == "desk":
        inner = f'<div class="title fit" style="font-size:84px">{E(s["title"])}</div>'
        if s.get("accent"): inner += f'<div class="fit" style="margin-top:34px;align-self:flex-start;background:#EEF2F5;border-left:8px solid {NAVY};padding:22px 28px;font-size:36px;font-weight:500;font-feature-settings:\'tnum\';color:{NAVY}">{E(s["accent"])}</div>'
        if s.get("sub"): inner += f'<div class="sub fit" style="color:#333;margin-top:34px">{E(s["sub"])}</div>'
        return page(1200, 1200, "#FFFFFF", INK, CAT[t], inner, DISC), (1200, 1200)
    if t == "numbers":
        inner = (f'<div class="title fit" style="font-size:250px;letter-spacing:-.045em;line-height:.95;color:#FFFFFF">{E(s["big"])}</div>'
                 f'<div style="width:90px;height:10px;background:{EMBER};margin:40px 0 34px"></div>'
                 f'<div class="title fit" style="font-size:56px;color:#FFFFFF">{E(s["title"])}</div>')
        if s.get("sub"): inner += f'<div class="sub fit" style="color:#C9D6E2;margin-top:24px">{E(s["sub"])}</div>'
        foot = (s.get("source") or "") + (". " if s.get("source") and not s["source"].endswith(".") else " ") + DISC
        return page(1200, 1200, NAVY, "#FFFFFF", CAT[t], inner, foot.strip(), "wordmark-white-v2", tabc="#FFFFFF", catc=STEEL, footc="#C9D6E2"), (1200, 1200)
    if t == "read":
        inner = f'<div class="title fit" style="font-size:78px">{E(s["title"])}</div>'
        if s.get("org"): inner += f'<div class="fit" style="font-size:34px;font-weight:500;color:{GRAY};margin-top:20px">{E(s["org"])}</div>'
        if s.get("sub"): inner += f'<div class="sub fit" style="color:#333;margin-top:40px;border-top:2px solid {INK};padding-top:30px">{E(s["sub"])}</div>'
        inner += f'<div class="fit" style="margin-top:34px;font-size:26px;font-weight:600;color:{NAVY}">Link in the first comment</div>'
        return page(1200, 1200, "#FFFFFF", INK, CAT[t], inner, DISC), (1200, 1200)
    if t == "ledger":
        lay = s.get("layout")
        if lay == "pack":
            cells = "".join(f'<div class="box" style="{"background:"+EMBER+";color:#FFFFFF;" if i == 3 else ""}"><div class="fit" style="font-size:36px;font-weight:700;line-height:1.2">{E(x)}</div></div>' for i, x in enumerate(s["items"][:4]))
            inner = (f'<div class="title fit" style="font-size:76px;font-weight:900;letter-spacing:-.01em">{E(s["title"])}</div>'
                     f'<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;margin-top:44px">{cells}</div>')
        elif lay == "vs":
            def col(title, items, c):
                return (f'<div style="flex:1;border:4px solid {INK}"><div class="fit" style="background:{c};color:#FFFFFF;font-size:30px;font-weight:800;padding:18px 24px">{E(title)}</div>'
                        + "".join(f'<div class="fit" style="font-size:34px;font-weight:600;padding:20px 24px;border-top:3px solid {INK};line-height:1.25">{E(x)}</div>' for x in items[:3]) + "</div>")
            inner = f'<div style="display:flex;gap:26px;align-items:stretch">{col(s["left_title"], s["left"], NAVY)}{col(s["right_title"], s["right"], EMBER)}</div>'
        else:
            inner = (f'<div class="fit" style="font-size:46px;font-weight:500;color:{GRAY};line-height:1.3">{E(s["setup"])}</div>'
                     f'<div class="title fit" style="font-size:92px;font-weight:900;letter-spacing:-.015em;margin-top:40px">{E(s["punch"])}</div>')
        return page(1200, 1200, "#FFFFFF", INK, CAT[t], inner, "Chicago · Tampa · Latin America · Dubai"), (1200, 1200)
    if t == "tier":
        cols = {"S": (EMBER, "#FFFFFF"), "A": (NAVY, "#FFFFFF"), "B": (STEEL, INK), "C": ("#C5D0DA", INK), "F": ("#D9DDE2", INK)}
        rows = ""
        for tr in s["tiers"]:
            bg, fg = cols.get(tr["label"], ("#D9DDE2", INK))
            chips = "".join(f'<span class="fit" style="display:inline-block;border:3px solid {INK};background:#FFFFFF;padding:10px 16px;margin:7px 12px 7px 0;font-size:25px;font-weight:600">{E(i)}</span>' for i in tr["items"])
            rows += (f'<div style="display:flex;min-height:232px;border-bottom:4px solid {INK}"><div style="width:170px;flex:none;background:{bg};color:{fg};display:flex;align-items:center;justify-content:center;font-size:96px;font-weight:900;border-right:4px solid {INK}">{E(tr["label"])}</div>'
                     f'<div style="flex:1;display:flex;flex-wrap:wrap;align-content:center;padding:16px 24px;background:#FAFAF7">{chips}</div></div>')
        h = f"""<html><head><meta charset="utf-8"><style>{BASE}
body{{width:1080px;height:1350px;background:#FFFFFF;color:{INK}}} .main{{left:56px;right:56px;top:250px;bottom:110px;justify-content:flex-start}}</style></head><body>
<div style="position:absolute;left:56px;right:56px;top:60px"><div style="font-size:74px;font-weight:900;letter-spacing:-.01em;line-height:1">{E(s["title"])}</div>
<div style="font-size:30px;font-weight:500;color:{GRAY};margin-top:12px">{E(s.get("subtitle",""))}</div></div>
<div class="main"><div style="border:4px solid {INK};border-bottom:0">{rows}</div></div>
<div style="position:absolute;left:56px;right:56px;bottom:44px;display:flex;justify-content:flex-end"><img src="file://{BR}/wordmark-ink-v2.svg" style="height:28px"></div></body></html>"""
        return h, (1080, 1350)
    raise ValueError(t)


def main():
    specs = json.load(open(sys.argv[1]))
    sheet = sys.argv[2] if len(sys.argv) > 2 else None
    tmp = os.path.join(tempfile.gettempdir(), f"_ardent_post_{os.getpid()}.html")
    with sync_playwright() as p:
        b = p.chromium.launch()
        for s in specs:
            h, (w, hh) = build(s)
            open(tmp, "w").write(h)
            pg = b.new_page(viewport={"width": w, "height": hh})
            pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(120)
            g = pg.evaluate(FIT)
            pg.screenshot(path=os.path.join(ROOT, s["file"])); pg.close()
            print(s["file"], f"shrink {g}" if g else "")
        b.close()
    os.remove(tmp)
    if sheet:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        from render_brand import make_sheet
        make_sheet([os.path.join(ROOT, s["file"]) for s in specs], sheet)


if __name__ == "__main__":
    main()
