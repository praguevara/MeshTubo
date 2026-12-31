"""Hold out five years to avoid picking a bearing on the same winters used to evaluate it.
All options use the same 45 degree bracket, cell protection, TS inhibit and 100 mA setting."""
import inspect
import winter as wi
import weather as w
import pandas as pd
angles=list(range(135,271,15))
w.FACES={'Flat':(0,180),**{str(i):(45,i) for i in angles}}
s=inspect.getsource(wi.run)
s=s[:s.index('   scenarios=')]+'''   scenarios=[('standard',2,100,0,11),('low',2,100,0,8.5),('high',2,100,0,15),('poor',2,100,0,11),('late',2,100,0,11),('early',2,100,0,11)]
'''+s[s.index('   jobs='):]
s=s.replace("['S45','SE45','SW45','S60']","list(w.FACES)[1:]")
s=s[:s.index("       if bearing!=")]+s[s.index("       guard="):]
s=s.replace('guard_lowT','early').replace('guard_highT','late').replace('guard50_bad','poor')
s=s[:s.index("  df.round")]+"  return df"
exec(s,wi.__dict__)
a=wi.run()
a['azimuth']=a.bearing.astype(int)
a['era']=a.season.map(lambda t:'fit' if t<2020 else 'validate')
b=pd.read_csv('winter.csv',dtype={'case':str}).query('case=="100"').copy()
for bearing,az in [('S45',180),('SE45',135),('SW45',225)]:
 head=lambda k:k.sort_values(['city','season','wind']).h_rx_on.to_numpy()
 assert abs(head(b[b.bearing==bearing])-head(a[(a.azimuth==az)&(a.case=='standard')])).max()<.00001
a.round(5).to_csv('bearing.csv',index=False)
def stats(a,fields):
 z=a.groupby(fields).agg(n=('h_rx_on','size'),service_stops=('first_event',lambda x:(x!=0).sum()),rx=('h_rx_on','sum'),hours=('h_total','sum'))
 z['pct']=100*z.rx/z.hours
 return z.reset_index()
summary=stats(a,['city','case','azimuth','era'])
summary.round(5).to_csv('bearing-summary.csv',index=False)
opt=summary.query("case=='standard' and era=='fit'").sort_values(['city','pct','azimuth'],ascending=[True,False,True]).drop_duplicates('city')[['city','azimuth']]
res=summary.query("era=='validate'").merge(opt,on=['city','azimuth'])
base=summary.query("era=='validate' and azimuth==180")[['city','case','pct']].rename(columns={'pct':'south_pct'})
res=res.merge(base,on=['city','case'])
res['delta_pp']=res.pct-res.south_pct
res.round(4).to_csv('holdout.csv',index=False)
print(res.round(2).to_string(index=False))
assert len(a)==3600 and len(res)==18
