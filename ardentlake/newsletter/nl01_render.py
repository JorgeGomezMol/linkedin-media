import json
SITE='/tmp/claude-0/-home-claude-linkedin-media/ed2bddeb-e46a-5f24-a4b0-e3d50728276e/scratchpad/site/assets'
BR='/home/claude/linkedin-media/ardentlake/brand'
d=json.load(open('example.json')); R=d['rows']
FONT=f"""@font-face{{font-family:I;font-weight:400;src:url(file://{SITE}/fonts/Inter-Regular.woff2)}}
@font-face{{font-family:I;font-weight:500;src:url(file://{SITE}/fonts/Inter-Medium.woff2)}}
@font-face{{font-family:I;font-weight:600;src:url(file://{SITE}/fonts/Inter-SemiBold.woff2)}}
@font-face{{font-family:I;font-weight:700;src:url(file://{SITE}/fonts/Inter-Bold.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{font-family:I;-webkit-font-smoothing:antialiased}}"""
NAVY,INK,EMB,STEEL,GRAY='#12324F','#1A1A1A','#E2552D','#9DB8D0','#555'
pages={}
# 1) J-curve chart 1200x760
W,H=1200,760; X0,X1,Y0,Y1=110,1110,250,630
vmin,vmax=-8,8
y=lambda v:Y0+(vmax-v)/(vmax-vmin)*(Y1-Y0)
bw=(X1-X0)/10
svg=[]
for t in range(-8,9,4):
    svg.append(f'<line x1="{X0}" x2="{X1}" y1="{y(t)}" y2="{y(t)}" stroke="#E3E7EC"/><text x="{X0-14}" y="{y(t)+6}" text-anchor="end" font-size="18" fill="{GRAY}">{t:+d}</text>'.replace('+0','0'))
svg.append(f'<line x1="{X0}" x2="{X1}" y1="{y(0)}" y2="{y(0)}" stroke="{INK}" stroke-width="1.5"/>')
pts=[]
for i,r in enumerate(R):
    cx=X0+bw*i+bw/2; n=r['net']
    top=y(max(n,0)); hh=abs(y(n)-y(0))
    svg.append(f'<rect x="{cx-bw*0.28}" y="{top}" width="{bw*0.56}" height="{hh}" fill="{STEEL}"/>')
    svg.append(f'<text x="{cx}" y="{Y1+34}" text-anchor="middle" font-size="18" fill="{GRAY}">Y{r["year"]}</text>')
    pts.append((cx,y(r['cum'])))
svg.append('<polyline fill="none" stroke="%s" stroke-width="4" points="%s"/>'%(NAVY,' '.join(f'{a:.1f},{b:.1f}' for a,b in pts)))
for i,(a,b) in enumerate(pts): svg.append(f'<circle cx="{a}" cy="{b}" r="5" fill="{NAVY}"/>')
a,b=pts[3]; svg.append(f'<circle cx="{a}" cy="{b}" r="8" fill="{EMB}"/><text x="{a+16}" y="{b+28}" font-size="19" font-weight="600" fill="{INK}">Year 4: −7.2 (deepest point)</text>')
a,b=pts[6]; svg.append(f'<text x="{a+16}" y="{b+34}" font-size="19" font-weight="600" fill="{INK}">Year 7: back above zero</text>')
a,b=pts[9]; svg.append(f'<text x="{a}" y="{b-18}" text-anchor="end" font-size="19" font-weight="600" fill="{INK}">+7.3</text>')
pages['nl01-jcurve']=(W,H,f'''<div style="width:{W}px;height:{H}px;background:#fff;position:relative">
<div style="position:absolute;left:60px;top:0;width:84px;height:10px;background:{NAVY}"></div>
<div style="position:absolute;left:60px;top:44px;right:60px;font-size:40px;font-weight:700;letter-spacing:-.02em;line-height:1.1;color:{INK}">The J-curve: cash goes out for years before it comes back</div>
<div style="position:absolute;left:60px;top:150px;font-size:21px;color:{GRAY}">Illustrative fund, $10M LP commitment. Net cash flow to the LP by year (bars) and cumulative (line), $M</div>
<svg style="position:absolute;left:0;top:0" width="{W}" height="{H}">{''.join(svg)}</svg>
<div style="position:absolute;left:60px;bottom:30px;font-size:16px;color:{GRAY}">Illustrative example, not actual fund data. Educational content only; not investment advice.</div>
<img src="file://{BR}/wordmark-ink-v4.svg" style="position:absolute;right:60px;bottom:26px;height:30px"></div>''')
# 2) Scorecard table 1200x760
rows=''.join(f'<tr style="background:{"#F4F6F8" if r["year"]%2 else "#fff"}"><td>Year {r["year"]}</td><td>{r["call"]:.1f}</td><td>{r["dist"]:.1f}</td><td>{r["nav"]:.1f}</td><td>{r["DPI"]:.2f}x</td><td>{r["RVPI"]:.2f}x</td><td style="font-weight:700">{r["TVPI"]:.2f}x</td></tr>' for r in R)
pages['nl01-scorecard']=(1200,900,f'''<div style="width:1200px;height:900px;background:#fff;position:relative">
<div style="position:absolute;left:60px;top:0;width:84px;height:10px;background:{NAVY}"></div>
<div style="position:absolute;left:60px;top:44px;right:60px;font-size:40px;font-weight:700;letter-spacing:-.02em;color:{INK}">Same fund, three scorecards</div>
<div style="position:absolute;left:60px;top:104px;font-size:21px;color:{GRAY}">DPI is cash returned. RVPI is value still on paper. TVPI = DPI + RVPI. All per dollar paid in.</div>
<table style="position:absolute;left:60px;right:60px;top:170px;width:1080px;border-collapse:collapse;font-size:22px;color:{INK}">
<tr style="border-bottom:3px solid {INK};font-weight:600;font-size:18px;color:{NAVY}"><td style="padding:10px 12px">Year</td><td>Called</td><td>Distributed</td><td>NAV</td><td>DPI</td><td>RVPI</td><td>TVPI</td></tr>
{rows}</table>
<div style="position:absolute;left:60px;bottom:30px;font-size:16px;color:{GRAY}">Illustrative example, $M, year-end; not actual fund data. Not investment advice.</div>
<img src="file://{BR}/wordmark-ink-v4.svg" style="position:absolute;right:60px;bottom:26px;height:30px"></div>
<style>td{{padding:10px 12px}}</style>''')
# 3) Cover 1920x1080
pages['nl01-cover']=(1920,1080,f'''<div style="width:1920px;height:1080px;background:#0E1116;position:relative;overflow:hidden">
<svg style="position:absolute;right:120px;bottom:-40px;height:900px" viewBox="0 -1490 1420 1490"><path d="M13 0H297L565 -783C610 -920 655 -1063 711 -1251C767 -1063 811 -920 855 -783L1116 0H1407L877 -1490H545Z" fill="#1A2028"/><polygon points="419,-356 997,-356 925,-573 493,-573" fill="{EMB}"/></svg>
<div style="position:absolute;left:140px;top:130px;font-size:30px;font-weight:500;letter-spacing:.28em;color:{STEEL}">THE ARDENT LEDGER · NO. 01</div>
<div style="position:absolute;left:140px;top:200px;width:110px;height:8px;background:{EMB}"></div>
<div style="position:absolute;left:140px;top:260px;width:1100px;font-size:118px;font-weight:700;letter-spacing:-.035em;line-height:1.0;color:#fff">How private equity keeps score</div>
<div style="position:absolute;left:140px;top:560px;width:1000px;font-size:40px;line-height:1.35;color:#C9D6E2">IRR, multiples, DPI and the J-curve, worked through one fund.</div>
<img src="file://{BR}/wordmark-white-v4.svg" style="position:absolute;left:140px;bottom:120px;height:56px"></div>''')
# 4) Newsletter logo 600x600
pages['nl-logo']=(600,600,f'''<div style="width:600px;height:600px;background:{NAVY};position:relative;display:flex;align-items:center;justify-content:center">
<svg style="height:330px" viewBox="0 -1490 1420 1490"><path d="M13 0H297L565 -783C610 -920 655 -1063 711 -1251C767 -1063 811 -920 855 -783L1116 0H1407L877 -1490H545Z" fill="#fff"/><polygon points="419,-356 997,-356 925,-573 493,-573" fill="{EMB}"/></svg>
<div style="position:absolute;bottom:52px;left:0;right:0;text-align:center;font-size:30px;font-weight:600;letter-spacing:.32em;color:{STEEL}">LEDGER</div></div>''')
for k,(w,h,body) in pages.items():
    open(k+'.html','w').write(f'<html><head><style>{FONT}</style></head><body>{body}</body></html>')
print(list(pages))
