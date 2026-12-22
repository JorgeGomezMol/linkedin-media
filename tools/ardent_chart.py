#!/usr/bin/env python3
"""Ardent Lake 'research note' line charts (static PNG and animated MP4).

Usage: python3 tools/ardent_chart.py spec.json [--video out.mp4]
spec = {
  "file": "ardentlake/AL-Chart-....png",
  "title": "Takeaway headline (\\n for a 2nd line)",
  "subtitle": "Series name, frequency, units",
  "csv": "path/to/two-column csv (date YYYY-MM-DD, value)",
  "y": {"min": 0, "max": 16, "ticks": [0,4,8,12,16]},
  "x_ticks": [1960, 1970, ...],
  "refline": {"value": 4.73, "label": "Median: 4.73", "label_date": "1953-06-01", "above": true},   (optional)
  "shade": {"from": "2008-01-01", "label": "Post-2008 window"},                                       (optional)
  "annotations": [{"date": "1981-09-01", "value": 15.32, "label": "Sep 1981: 15.32", "dx": 60, "dy": 30, "anchor": "start", "ember": false}],
  "takeaway": "Plain sentence; **bold** allowed",
  "source": "Source: ... Educational content only; not investment advice."
}
Every number shown must come from the data file or a cited source.
"""
import csv, html, json, os, re, subprocess, sys, shutil, tempfile
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BR = os.path.join(ROOT, "ardentlake", "brand")
W = H = 1200
X0, X1, Y0, Y1 = 80, 1060, 300, 930
E = html.escape


def load(path):
    rows = []
    for r in csv.reader(open(path)):
        try:
            rows.append((r[0][:10], float(r[1])))
        except (ValueError, IndexError):
            pass
    return rows


def build(s, anim=False):
    data = load(s["csv"])
    d0, d1 = data[0][0], data[-1][0]
    def frac(d):
        y, m = int(d[:4]), int(d[5:7]); return y + (m - 1) / 12
    t0, t1 = frac(d0), frac(d1)
    xv = lambda d: X0 + (frac(d) - t0) / (t1 - t0) * (X1 - X0)
    ymin, ymax = s["y"]["min"], s["y"]["max"]
    yv = lambda v: Y1 - (v - ymin) / (ymax - ymin) * (Y1 - Y0)
    pts = [(xv(d), yv(v)) for d, v in data]
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    L = sum(((pts[i][0] - pts[i-1][0]) ** 2 + (pts[i][1] - pts[i-1][1]) ** 2) ** .5 for i in range(1, len(pts)))
    g = ""
    for v in s["y"]["ticks"]:
        base = v == ymin
        g += (f'<line x1="{X0}" x2="{X1}" y1="{yv(v):.1f}" y2="{yv(v):.1f}" stroke="{"#1A1A1A" if base else "#D9DDE2"}" stroke-width="{1.5 if base else 1}"/>'
              f'<text x="{X1+12}" y="{yv(v)+6:.1f}" class="ax">{E(str(v))}</text>')
    for yr in s.get("x_ticks", []):
        x = xv(f"{yr}-01-01")
        g += f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y1}" y2="{Y1+8}" stroke="#1A1A1A"/><text x="{x:.1f}" y="{Y1+32}" text-anchor="middle" class="ax">{yr}</text>'
    sh = ""
    if s.get("shade"):
        xs = xv(s["shade"]["from"]); xe = xv(s["shade"].get("to", d1))
        sh = (f'<rect class="fade" x="{xs:.1f}" y="{Y0}" width="{xe-xs:.1f}" height="{Y1-Y0}" fill="#EEF2F5"/>'
              f'<text class="fade an" x="{xs+12:.1f}" y="{Y0+30}" style="fill:#12324F">{E(s["shade"]["label"])}</text>')
    ref = ""
    if s.get("refline"):
        r = s["refline"]; yy = yv(r["value"]); lx = xv(r.get("label_date", d0)) + 4
        ly = yy - 12 if r.get("above", True) else yy + 28
        ref = (f'<line x1="{X0}" x2="{X1}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="#1A1A1A" stroke-dasharray="3 5" stroke-width="1.5"/>'
               f'<text x="{lx:.1f}" y="{ly:.1f}" class="an" style="fill:#555">{E(r["label"])}</text>')
    an = ""
    for a in s.get("annotations", []):
        x, y = xv(a["date"]), yv(a["value"]); dx, dy = a.get("dx", 50), a.get("dy", -40)
        anchor = a.get("anchor", "start" if dx >= 0 else "end")
        tx = x + dx + (6 if anchor == "start" else -6)
        col = "#E2552D" if a.get("ember") else "#12324F"
        an += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{7 if a.get("ember") else 5}" fill="{col}"/>'
               f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x+dx:.1f}" y2="{y+dy:.1f}" stroke="#1A1A1A"/>'
               f'<text x="{tx:.1f}" y="{y+dy+6:.1f}" text-anchor="{anchor}" class="an">{E(a["label"])}</text>')
    title = "<br>".join(E(t) for t in s["title"].split("\n"))
    take = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", E(s.get("takeaway", "")))
    css_anim = f".ln{{stroke-dasharray:{L:.0f};stroke-dashoffset:var(--o,0)}} .fade{{opacity:var(--f,1)}}" if anim else ""
    page = f"""<html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:#FFFFFF;color:#1A1A1A;font-family:'Inter','Inter Display',sans-serif;position:relative;overflow:hidden;-webkit-font-smoothing:antialiased}}
.ax{{font-size:19px;fill:#555;font-feature-settings:"tnum"}} .an{{font-size:19px;fill:#1A1A1A;font-weight:500}}
{css_anim}</style></head><body>
<div style="position:absolute;left:80px;top:0;width:110px;height:10px;background:#12324F"></div>
<div style="position:absolute;left:80px;right:80px;top:64px">
<div style="font-size:50px;font-weight:700;letter-spacing:-.02em;line-height:1.1">{title}</div>
<div style="font-size:24px;color:#555;margin-top:16px">{E(s["subtitle"])}</div></div>
<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">{sh}{g}{ref}
<path class="ln" d="{line}" fill="none" stroke="#12324F" stroke-width="3"/><g class="fade">{an}</g></svg>
<div class="fade" style="position:absolute;left:80px;right:80px;top:990px;font-size:22px;line-height:1.45">{take}</div>
<div style="position:absolute;left:80px;right:80px;bottom:44px;display:flex;justify-content:space-between;align-items:flex-end;gap:24px">
<div style="font-size:16px;color:#555;line-height:1.5">{E(s["source"])}</div>
<img src="file://{BR}/wordmark-ink-v2.svg" style="height:26px;flex:none"></div></body></html>"""
    return page, L


def render(spec_path, video=None):
    s = json.load(open(spec_path))
    tmp = os.path.join(tempfile.gettempdir(), f"_ardent_chart_{os.getpid()}.html")
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        page, L = build(s)
        open(tmp, "w").write(page); pg.goto("file://" + tmp); pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(ROOT, s["file"]))
        if video:
            page, L = build(s, anim=True); open(tmp, "w").write(page); pg.goto("file://" + tmp); pg.wait_for_timeout(400)
            fd = tempfile.mkdtemp(); fps, draw, hold = 30, 180, 90
            for i in range(draw + hold):
                t = min(i / draw, 1); e = 1 - (1 - t) ** 3; f = max(0, min(1, (i - draw * .85) / (fps * .8)))
                pg.evaluate(f"document.documentElement.style.setProperty('--o','{L*(1-e):.1f}');document.documentElement.style.setProperty('--f','{f:.3f}')")
                pg.screenshot(path=f"{fd}/f{i:04d}.png")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{fd}/f%04d.png",
                            "-vf", "scale=1080:1080,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                            "-movflags", "+faststart", os.path.join(ROOT, video)], check=True)
            shutil.rmtree(fd)
        b.close()
    os.remove(tmp)


if __name__ == "__main__":
    v = sys.argv[sys.argv.index("--video") + 1] if "--video" in sys.argv else None
    render(sys.argv[1], v)
