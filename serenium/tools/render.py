"""Render Serenium Finance LinkedIn graphics (1200x627) in the "Ledger" identity.

Usage:  python3 render.py specs.json OUTPUT_DIR

specs.json is a list of objects. Common fields:
  file     output file name, e.g. "Serenium-Post-2026-11-02.png"
  layout   "concept" | "number" | "checklist" | "quote"
  kicker   small label above the title (mono, oxblood), e.g. "Concepto clave"
Layout fields:
  concept    title (the term), body (1-2 sentence plain definition)
  number     number (e.g. "7", "40%"), title (short line), body (optional source/explanation)
  checklist  title, items (3-5 short strings)
  quote      title (one strong sentence), body (optional attribution / context)
Optional: footer (defaults to "Fractional controller  ·  English / Español")
          format  "li" (default, 1200x627 LinkedIn) | "ig" (1080x1350 Instagram/Facebook feed)
          theme   "ledger" (default, cream paper) | "glass" (v2 brand: dark mesh, sage accent, Inter + Caslon,
                  matches sereniumfinance.com and the v2 LinkedIn banners; "li" format only)
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
FONTS = (HERE / "fonts").as_uri()

CSS = f"""
@font-face {{ font-family: 'CaslonDisplay'; src: url('{FONTS}/LibreCaslonDisplay-Regular.ttf'); }}
@font-face {{ font-family: 'CaslonText'; src: url('{FONTS}/LibreCaslonText.ttf'); font-weight: 400 700; }}
@font-face {{ font-family: 'CaslonText'; src: url('{FONTS}/LibreCaslonText-Italic.ttf'); font-style: italic; }}
@font-face {{ font-family: 'PlexMono'; src: url('{FONTS}/IBMPlexMono-Regular.ttf'); }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1200px; height: 627px; }}
body {{
  background-color: #F5F3EE;
  background-image: repeating-linear-gradient(to bottom, transparent 0 32px, #E2DDD3 32px 33px);
  color: #1C1A17; font-family: 'CaslonText', Georgia, serif; position: relative; overflow: hidden;
  font-feature-settings: "liga" 1, "dlig" 0, "hlig" 0;
}}
.margin {{ position: absolute; top: 0; bottom: 0; left: 104px; width: 7px;
  border-left: 1.5px solid #C98A90; border-right: 1.5px solid #C98A90; }}
.page {{ position: absolute; left: 160px; right: 88px; top: 66px; bottom: 66px; display: flex; flex-direction: column; }}
.kicker {{ font-family: 'PlexMono', monospace; font-size: 18px; color: #7A2430; letter-spacing: .02em; }}
.content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px; }}
.title {{ font-family: 'CaslonDisplay', Georgia, serif; font-size: 66px; line-height: 1.05; letter-spacing: -.01em; text-wrap: balance; }}
.title.long {{ font-size: 52px; }}
.body {{ font-size: 26px; line-height: 1.45; color: #3E3A35; max-width: 860px; text-wrap: pretty; }}
.dbl {{ border-bottom: 5px double #7A2430; padding-bottom: 2px; }}
.num {{ font-family: 'CaslonDisplay', Georgia, serif; font-size: 190px; line-height: .9; color: #7A2430; display: inline-block;
  border-bottom: 9px double #7A2430; padding-bottom: 6px; align-self: flex-start; }}
.row {{ display: flex; gap: 48px; align-items: center; }}
.list {{ display: grid; grid-template-columns: 56px 1fr; border-top: 2px solid #1C1A17; font-size: 27px; }}
.list span {{ padding: 13px 0; border-bottom: 1px solid #CFCAC0; }}
.list .n {{ font-family: 'PlexMono', monospace; font-size: 18px; color: #7A2430; padding-top: 18px; }}
.list span.last {{ border-bottom: 4px double #1C1A17; }}
.quote {{ font-family: 'CaslonText', Georgia, serif; font-style: italic; font-size: 50px; line-height: 1.2; color: #1C1A17; text-wrap: balance; }}
.foot {{ display: flex; justify-content: space-between; align-items: baseline; font-family: 'PlexMono', monospace; font-size: 15px; color: #5E5850; }}
.mark {{ font-family: 'CaslonDisplay', Georgia, serif; font-size: 26px; color: #1C1A17; border-bottom: 3px double #1C1A17; line-height: 1.15; }}
.body.small {{ font-size: 22px; }}
.title.listtitle {{ font-size: 44px; }}
.body.attr {{ font-size: 22px; font-family: 'PlexMono', monospace; color: #5E5850; }}
/* Instagram / Facebook feed 1080x1350 */
html.ig, html.ig body {{ width: 1080px; height: 1350px; }}
html.ig body {{ background-image: repeating-linear-gradient(to bottom, transparent 0 44px, #E2DDD3 44px 45px); }}
html.ig .margin {{ left: 84px; width: 9px; }}
html.ig .page {{ left: 140px; right: 84px; top: 110px; bottom: 100px; }}
html.ig .kicker {{ font-size: 28px; }}
html.ig .content {{ gap: 40px; }}
html.ig .title {{ font-size: 104px; line-height: 1.02; }}
html.ig .title.long {{ font-size: 84px; }}
html.ig .body {{ font-size: 38px; line-height: 1.42; max-width: none; }}
html.ig .dbl {{ border-bottom-width: 8px; }}
html.ig .row {{ flex-direction: column; align-items: flex-start; gap: 44px; }}
html.ig .num {{ font-size: 260px; border-bottom-width: 12px; }}
html.ig .list {{ grid-template-columns: 80px 1fr; font-size: 40px; }}
html.ig .list span {{ padding: 22px 0; }}
html.ig .list .n {{ font-size: 26px; padding-top: 32px; }}
html.ig .quote {{ font-size: 78px; }}
html.ig .foot {{ font-size: 22px; }}
html.ig .body.small {{ font-size: 34px; }}
html.ig .title.listtitle {{ font-size: 64px; }}
html.ig .body.attr {{ font-size: 30px; }}
html.ig .mark {{ font-size: 42px; border-bottom-width: 5px; }}
"""

def esc(s):
    return html.escape(s or "")

GLASS_MARK = ('<circle cx="32" cy="32" r="29" fill="#0C1017" stroke="#9CC3AE" stroke-width="2.4"/>'
              '<path transform="matrix(-1 0 0 1 64 0)" d="M32 3a14.5 14.5 0 0 1 0 29a14.5 14.5 0 0 0 0 29" fill="none" stroke="#F2F4F7" stroke-width="2.6" stroke-linecap="round"/>')

GLASS_CSS = f"""
@font-face {{ font-family: 'CaslonDisplay'; src: url('{FONTS}/LibreCaslonDisplay-Regular.ttf'); }}
@font-face {{ font-family: 'CaslonText'; src: url('{FONTS}/LibreCaslonText-Italic.ttf'); font-style: italic; }}
@font-face {{ font-family: 'InterL'; src: url('{FONTS}/Inter-Regular.ttf'); font-weight: 400; }}
@font-face {{ font-family: 'InterL'; src: url('{FONTS}/Inter-Medium.ttf'); font-weight: 500; }}
@font-face {{ font-family: 'InterL'; src: url('{FONTS}/Inter-SemiBold.ttf'); font-weight: 600; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1200px; height: 627px; }}
body {{ background: #0C1017; color: #F2F4F7; font-family: 'InterL', sans-serif; position: relative; overflow: hidden; }}
.m {{ position: absolute; border-radius: 50%; filter: blur(110px); }}
.page {{ position: absolute; left: 92px; right: 92px; top: 62px; bottom: 56px; display: flex; flex-direction: column; }}
.kicker {{ font-weight: 600; font-size: 16px; letter-spacing: .16em; text-transform: uppercase; color: #9CC3AE; }}
.content {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 22px; }}
.title {{ font-family: 'CaslonDisplay', Georgia, serif; font-size: 64px; line-height: 1.06; letter-spacing: -.005em; text-wrap: balance; max-width: 960px; }}
.title.long {{ font-size: 52px; }}
.body {{ font-size: 25px; line-height: 1.45; color: #C3CAD4; max-width: 900px; text-wrap: pretty; }}
.rule {{ width: 72px; height: 3px; background: #9CC3AE; border-radius: 2px; }}
.num {{ font-family: 'CaslonDisplay', Georgia, serif; font-size: 176px; line-height: .9; color: #9CC3AE; white-space: nowrap; }}
.row {{ display: flex; gap: 52px; align-items: center; }}
.list {{ display: grid; grid-template-columns: 54px 1fr; font-size: 26px; color: #E3E7EC; }}
.list span {{ padding: 12px 0; border-top: 1px solid rgba(255,255,255,.14); }}
.list .n {{ font-weight: 600; font-size: 15px; letter-spacing: .1em; color: #9CC3AE; padding-top: 18px; }}
.quote {{ font-family: 'CaslonText', Georgia, serif; font-style: italic; font-size: 48px; line-height: 1.22; text-wrap: balance; max-width: 980px; }}
.body.small {{ font-size: 22px; }}
.title.listtitle {{ font-size: 42px; }}
.body.attr {{ font-size: 19px; color: #9AA3AF; letter-spacing: .02em; }}
.foot {{ display: flex; justify-content: space-between; align-items: center; font-size: 15px; color: #9AA3AF; }}
.chip {{ display: flex; align-items: center; gap: 12px; padding: 9px 16px 9px 10px; border-radius: 14px;
  background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.16); }}
.chip svg {{ width: 30px; height: 30px; }}
.chip b {{ font-family: 'CaslonDisplay', Georgia, serif; font-weight: 400; font-size: 22px; color: #F2F4F7; }}
"""

def build_glass(spec):
    lay = spec.get("layout", "concept")
    title = esc(spec.get("title"))
    body = esc(spec.get("body"))
    long_cls = " long" if len(spec.get("title", "")) > 42 else ""
    if lay == "concept":
        inner = f'<div class="rule"></div><p class="title{long_cls}">{title}</p>' + (f'<p class="body">{body}</p>' if body else "")
    elif lay == "number":
        inner = (f'<div class="row"><span class="num">{esc(spec.get("number"))}</span>'
                 f'<div style="display:flex;flex-direction:column;gap:16px;min-width:0">'
                 f'<p class="title long">{title}</p>' + (f'<p class="body small">{body}</p>' if body else "") + '</div></div>')
    elif lay == "checklist":
        items = spec.get("items", [])
        rows = "".join(f'<span class="n">{i + 1:02d}</span><span>{esc(t)}</span>' for i, t in enumerate(items))
        inner = f'<p class="title listtitle">{title}</p><div class="list">{rows}</div>'
    elif lay == "quote":
        inner = f'<div class="rule"></div><p class="quote">{title}</p>' + (f'<p class="body attr">{body}</p>' if body else "")
    else:
        raise ValueError(f"unknown layout {lay}")
    footer = esc(spec.get("footer", "Bookkeeping & accounting  ·  sereniumfinance.com"))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{GLASS_CSS}</style></head><body>
<div class="m" style="width:640px;height:520px;left:-220px;top:-260px;background:#1F3B66;opacity:.62"></div>
<div class="m" style="width:560px;height:480px;right:-160px;bottom:-280px;background:#2E5A4A;opacity:.6"></div>
<div class="page">
  <p class="kicker">{esc(spec.get("kicker"))}</p>
  <div class="content">{inner}</div>
  <div class="foot"><span class="chip"><svg viewBox="0 0 64 64">{GLASS_MARK}</svg><b>Serenium</b></span><span>{footer}</span></div>
</div></body></html>"""

def build(spec):
    if spec.get("theme") == "glass":
        return build_glass(spec)
    lay = spec.get("layout", "concept")
    title = esc(spec.get("title"))
    body = esc(spec.get("body"))
    long_cls = " long" if len(spec.get("title", "")) > 42 else ""
    if lay == "concept":
        inner = f'<p class="title{long_cls}"><span class="dbl">{title}</span></p>' + (f'<p class="body">{body}</p>' if body else "")
    elif lay == "number":
        inner = (f'<div class="row"><span class="num">{esc(spec.get("number"))}</span>'
                 f'<div style="display:flex;flex-direction:column;gap:16px">'
                 f'<p class="title long">{title}</p>' + (f'<p class="body small">{body}</p>' if body else "") + '</div></div>')
    elif lay == "checklist":
        items = spec.get("items", [])
        rows = "".join(
            f'<span class="n{" last" if i == len(items) - 1 else ""}">{i + 1:02d}</span><span class="{"last" if i == len(items) - 1 else ""}">{esc(t)}</span>'
            for i, t in enumerate(items))
        inner = f'<p class="title listtitle">{title}</p><div class="list">{rows}</div>'
    elif lay == "quote":
        inner = f'<p class="quote">{title}</p>' + (f'<p class="body attr">{body}</p>' if body else "")
    else:
        raise ValueError(f"unknown layout {lay}")
    footer = esc(spec.get("footer", "Fractional controller  ·  English / Español"))
    cls = ' class="ig"' if spec.get("format") == "ig" else ""
    return f"""<!doctype html><html{cls}><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="margin"></div>
<div class="page">
  <p class="kicker">{esc(spec.get("kicker"))}</p>
  <div class="content">{inner}</div>
  <div class="foot"><span class="mark">Serenium</span><span>{footer}</span></div>
</div></body></html>"""

def main():
    specs = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pages = {}
        for s in specs:
            fmt = s.get("format", "li")
            if fmt not in pages:
                w, h = (1080, 1350) if fmt == "ig" else (1200, 627)
                pages[fmt] = b.new_page(viewport={"width": w, "height": h})
            pg = pages[fmt]
            pg.set_content(build(s), wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(150)
            pg.screenshot(path=str(out / s["file"]))
            print("rendered", s["file"])
        b.close()

if __name__ == "__main__":
    main()
