#!/usr/bin/env python3
"""Render 1200x627 LinkedIn post graphics for Dorsch, Inc. and BR Latam.

Usage: python3 tools/render_brand.py specs.json [contact_sheet.png]

specs.json is a list of objects:
  file     output path (e.g. dorsch/Dorsch-Post-2026-12-01.png)
  brand    "dorsch" | "br"
  theme    "dark" | "light"   (Dorsch only; default dark)
  kicker   small label above the title (e.g. "REAL ESTATE GLOSSARY")
  title    main headline
  accent   optional second headline part (BR: gold italic; Dorsch: mint)
  sub      optional supporting line
  bullets  optional list of up to 4 short lines
  year     optional big number for Business Stories / IP Stories
Only use facts that appear in the post text.
"""
import html, json, sys
from playwright.sync_api import sync_playwright

E = html.escape

DORSCH_FOOT = "Lakeland, Florida · Since 1993 · dorschinc.com"
BR_FOOT = "Attorney Advertising · General information · Not legal advice"

BASE_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1200px;height:627px;overflow:hidden}
body{font-family:'Inter',sans-serif;position:relative;-webkit-font-smoothing:antialiased}
.wrap{position:absolute;left:76px;top:62px;right:76px;bottom:40px;display:flex;flex-direction:column}
.main{flex:1;display:flex;flex-direction:column;justify-content:flex-end;padding-bottom:30px;max-width:760px;overflow:hidden}
.kicker{font-size:14px;font-weight:600;letter-spacing:.24em;text-transform:uppercase;margin-bottom:14px}
.title{font-size:46px;line-height:1.12;letter-spacing:-.01em}
.sub{font-size:21px;line-height:1.45;margin-top:18px;max-width:680px}
ul{list-style:none;margin-top:20px}
li{font-size:19px;line-height:1.35;margin-top:9px;padding-left:40px;position:relative;max-width:700px}
li:before{content:'';position:absolute;left:0;top:.68em;width:24px;height:2px}
.year{font-weight:700;font-size:150px;line-height:.9;letter-spacing:-.02em;margin-bottom:18px}
.foot{font-size:12px;letter-spacing:.2em;text-transform:uppercase}
"""

FIT_JS = """
() => {
  const m = document.querySelector('.main');
  const els = [...document.querySelectorAll('.title,.sub,li,.year')];
  let guard = 0;
  while (m.scrollHeight > m.clientHeight + 1 && guard < 40) {
    els.forEach(e => {
      const fs = parseFloat(getComputedStyle(e).fontSize);
      e.style.fontSize = (fs * 0.95) + 'px';
    });
    guard++;
  }
  return guard;
}
"""


def rings(cx, cy, color, op):
    out = []
    for r, o in [(60, 1), (120, .85), (190, .65), (270, .45), (345, .3)]:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" '
                   f'stroke-opacity="{op*o:.2f}" stroke-width="1.5"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="{color}" fill-opacity="{min(1, op*3):.2f}"/>')
    return ('<svg width="1200" height="627" style="position:absolute;left:0;top:0">'
            + "".join(out) + "</svg>")


def body_parts(s):
    parts = []
    if s.get("year"):
        parts.append(f'<div class="year">{E(str(s["year"]))}</div>')
    if s.get("kicker"):
        parts.append(f'<div class="kicker">{E(s["kicker"])}</div>')
    title = E(s["title"])
    if s.get("accent"):
        title += f'<br><span class="accent">{E(s["accent"])}</span>'
    parts.append(f'<div class="title">{title}</div>')
    if s.get("sub"):
        parts.append(f'<div class="sub">{E(s["sub"])}</div>')
    if s.get("bullets"):
        parts.append("<ul>" + "".join(f"<li>{E(b)}</li>" for b in s["bullets"][:4]) + "</ul>")
    return "".join(parts)


def dorsch_html(s):
    light = s.get("theme") == "light"
    if light:
        bg = "#ffffff"; fg = "#0e4a30"; muted = "#3d6b55"; accent = "#16603f"; ring = "#16603f"; rop = .22
        logo_c = "#0e4a30"; foot_c = "#5d8a74"
    else:
        bg = "linear-gradient(135deg,#16603f 0%,#0e4a30 50%,#0a3824 100%)"; fg = "#ffffff"
        muted = "rgba(255,255,255,.82)"; accent = "#9fd3b4"; ring = "#9fd3b4"; rop = .32
        logo_c = "#ffffff"; foot_c = "rgba(159,211,180,.85)"
    css = BASE_CSS + f"""
body{{background:{bg};color:{fg}}}
.logo{{font-size:26px;color:{logo_c}}}
.logo b{{font-weight:700;letter-spacing:.22em}}
.logo span{{font-weight:300;letter-spacing:.18em}}
.kicker{{color:{accent}}}
.title{{font-weight:600}}
.accent{{color:{accent}}}
.sub,li{{color:{muted}}}
li:before{{background:{accent}}}
.year{{color:{accent}}}
.foot{{color:{foot_c}}}
"""
    return f"""<html><head><meta charset="utf-8"><style>{css}</style></head><body>
{rings(1020, 200, ring, rop)}
<div class="wrap"><div class="logo"><b>DORSCH</b> <span>INC.</span></div>
<div class="main">{body_parts(s)}</div>
<div class="foot">{E(DORSCH_FOOT)}</div></div></body></html>"""


def br_html(s):
    css = BASE_CSS + """
body{background:#13294b;color:#fff}
.mono{position:absolute;right:62px;top:34px;font-family:'Lora',serif;font-weight:600;font-size:330px;
      line-height:1;color:#b08d57;opacity:.07;letter-spacing:-.02em}
.logo{display:flex;align-items:center;gap:18px}
.logo .br{font-family:'Lora',serif;font-weight:600;font-size:40px;color:#fff;line-height:1}
.logo .bar{width:2px;height:44px;background:#b08d57}
.logo .l1{font-size:12px;font-weight:600;letter-spacing:.32em;color:#b08d57}
.logo .l2{font-size:11px;font-weight:400;letter-spacing:.30em;color:#fff;margin-top:8px}
.kicker{color:#b08d57}
.title{font-family:'Lora',serif;font-weight:600;font-size:48px}
.accent{font-style:italic;font-weight:500;color:#b08d57}
.sub,li{color:rgba(255,255,255,.86)}
li:before{background:#b08d57}
.year{font-family:'Lora',serif;color:#b08d57}
.foot{color:rgba(255,255,255,.5)}
"""
    return f"""<html><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="mono">BR</div>
<div class="wrap"><div class="logo"><div class="br">BR</div><div class="bar"></div>
<div><div class="l1">LATIN AMERICA</div><div class="l2">INTELLECTUAL PROPERTY</div></div></div>
<div class="main">{body_parts(s)}</div>
<div class="foot">{E(BR_FOOT)}</div></div></body></html>"""


def main():
    specs = json.load(open(sys.argv[1]))
    sheet = sys.argv[2] if len(sys.argv) > 2 else None
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 627})
        for s in specs:
            h = dorsch_html(s) if s["brand"] == "dorsch" else br_html(s)
            pg.set_content(h)
            pg.evaluate("document.fonts.ready")
            shrinks = pg.evaluate(FIT_JS)
            pg.screenshot(path=s["file"])
            print(s["file"], "shrink" if shrinks else "", shrinks or "")
        b.close()
    if sheet:
        make_sheet([s["file"] for s in specs], sheet)


def make_sheet(files, out, w=390):
    from PIL import Image, ImageDraw
    h = int(w * 627 / 1200)
    cols = 4
    rows = (len(files) + cols - 1) // cols
    W, H = cols * (w + 10) + 10, rows * (h + 26) + 10
    im = Image.new("RGB", (W, H), "#eeeeee")
    d = ImageDraw.Draw(im)
    for i, f in enumerate(files):
        x, y = 10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 26)
        im.paste(Image.open(f).convert("RGB").resize((w, h)), (x, y))
        d.text((x, y + h + 4), f.split("/")[-1], fill="#333333")
    im.save(out)


if __name__ == "__main__":
    main()
