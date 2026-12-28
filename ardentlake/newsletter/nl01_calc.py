import json
def irr(cfs):
    lo,hi=-0.99,5.0
    f=lambda r:sum(c/(1+r)**t for t,c in enumerate(cfs))
    for _ in range(200):
        m=(lo+hi)/2
        if f(m)>0: lo=m
        else: hi=m
    return m
# LP commitment $10M; year-end cash flows, years 1..10 (t index 0 = end of year 1)
calls=[2.5,2.5,2.0,1.5,0.5,0,0,0,0,0]
dist =[0,0,0.3,1.0,2.0,3.0,3.5,3.0,2.0,1.5]
nav  =[2.2,4.4,6.4,7.6,7.4,6.0,4.2,2.4,1.1,0.0]   # illustrative year-end NAV
net=[d-c for c,d in zip(calls,dist)]
cum=[];s=0
for x in net: s+=x; cum.append(round(s,2))
pi=sum(calls); D=sum(dist)
rows=[]
cp=cd=0
for y in range(10):
    cp+=calls[y]; cd+=dist[y]
    rows.append(dict(year=y+1,call=calls[y],dist=dist[y],net=round(net[y],2),cum=cum[y],nav=nav[y],DPI=round(cd/cp,2),RVPI=round(nav[y]/cp,2),TVPI=round((cd+nav[y])/cp,2)))
full_irr=irr(net)
# Subscription line: each call financed by the line for 1 year, interest 6% on drawn amounts, LP calls shift 1 year later (incl. interest)
r=0.06
calls_s=[0]+[c*(1+r) for c in calls[:-1]]
net_s=[d-c for c,d in zip(calls_s,dist)]
pi_s=sum(calls_s)
out=dict(paid_in=pi,dist=D,moic=round(D/pi,2),irr=round(full_irr*100,1),
 sub=dict(paid_in=round(pi_s,2),moic=round(D/pi_s,2),irr=round(irr(net_s)*100,1)),
 min_cum=min(cum),min_year=cum.index(min(cum))+1,
 breakeven_year=next(i+1 for i,v in enumerate(cum) if v>=0), rows=rows)
print(json.dumps(out,indent=1))
json.dump(out,open('example.json','w'))
