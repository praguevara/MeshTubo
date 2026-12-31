"""Every month of 2016 to 2025, by panel angle and shade. Usage as winter.py. Writes year.csv."""
from winter import *
Y=[(D>=pd.Timestamp(f'{y}-01-01',tz='UTC'))&(D<pd.Timestamp(f'{y+1}-01-01',tz='UTC')) for y in range(2016,2026)]
ANGLE=[(90,180),(75,180),(60,180),(75,225)]; PANEL={'1.5 W':{},'2 W':dict(W=2.),'1.5 W, timer reset':dict(timer=1e9),'1.5 W, grey pipe':dict(absorb=.70)}; LIGHT=(1.,.8,.7,.6,.5,.4,.35)
def go(c):
    r=[]
    for f in ANGLE:
        s=site(c,f)
        for n,k in PANEL.items():
            for l in LIGHT:
                o=sim(s,l,**k); r.append(dict(site=c,tilt=f[0],facing={180:'S',225:'SW'}[f[1]],panel=n,light=l,years_with_outage=sum((60-o[m,2]).sum()/60>.5 for m in Y),lowest_charge_pct=round(100*min(o[m,0].min() for m in Y)),hottest_cell_C=round(o[:,5].max(),1)))
    return r
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex: d=pd.DataFrame(sum(ex.map(go,SITES),[]))
    d.to_csv(HERE/'year.csv',index=False)
    for n in PANEL: print('\n'+n+': years with an outage, of 10'); print(d[(d.panel==n)&(d.facing=='S')].pivot(index='site',columns=['tilt','light'],values='years_with_outage').reindex(SITES).to_string())
    print(d[(d.light==1)&(d.facing=='S')].pivot(index='site',columns=['panel','tilt'],values='lowest_charge_pct').reindex(SITES).to_string())
