"""Render Serenium v2 LinkedIn assets (logo + banners) in the glass style."""
import pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path("serenium/brand-v2"); OUT.mkdir(exist_ok=True)
MARK = ('<circle cx="32" cy="32" r="29" fill="#0C1017" stroke="#9CC3AE" stroke-width="2.4"/>'
        '<path transform="matrix(-1 0 0 1 64 0)" d="M32 3a14.5 14.5 0 0 1 0 29a14.5 14.5 0 0 0 0 29" fill="none" stroke="#F2F4F7" stroke-width="2.6" stroke-linecap="round"/>')
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Libre+Caslon+Display&display=swap" rel="stylesheet">'
BASE = """*{box-sizing:border-box;margin:0;padding:0}
body{background:#0C1017;color:#F2F4F7;font-family:Inter,sans-serif;overflow:hidden;position:relative}
.m{position:absolute;border-radius:50%;filter:blur(var(--b,90px))}
.serif{font-family:'Libre Caslon Display',Georgia,serif;font-weight:400}
.k{font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:#9CC3AE}"""

def html(w, h, body, extra=""):
    return f"<!doctype html><html><head><meta charset='utf-8'>{FONTS}<style>html,body{{width:{w}px;height:{h}px}}{BASE}{extra}</style></head><body>{body}</body></html>"

ASSETS = {
 "Serenium-LinkedIn-banner-empresa-1128x191-v3-cpa.png": (1128, 191, html(1128, 191, f"""
   <div class="m" style="--b:70px;width:520px;height:420px;left:-120px;top:-220px;background:#1F3B66;opacity:.6"></div>
   <div class="m" style="--b:70px;width:420px;height:360px;right:-60px;top:-160px;background:#2E5A4A;opacity:.55"></div>
   <div style="position:absolute;left:300px;right:56px;top:0;bottom:0;display:flex;align-items:center;justify-content:space-between;gap:28px">
     <div><p class="serif" style="font-size:33px;line-height:1.12">Your offshore accounting team,<br>on your hours.</p>
       <p class="k" style="font-size:11px;margin-top:12px">For U.S. CPA firms · Bookkeeping · Close · Tax-season support</p></div>
     <div style="display:flex;align-items:center;gap:12px;padding:12px 18px;border-radius:16px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.16)">
       <svg viewBox="0 0 64 64" style="width:38px;height:38px">{MARK}</svg>
       <div><p class="serif" style="font-size:22px;line-height:1">Serenium</p><p style="font-size:12px;color:#C3CAD4;margin-top:5px">sereniumfinance.com</p></div></div>
   </div>""")),
}

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, (w, h, content) in ASSETS.items():
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.set_content(content, wait_until="networkidle"); pg.wait_for_timeout(800)
        pg.screenshot(path=str(OUT / name)); pg.close(); print("rendered", name)
    b.close()
