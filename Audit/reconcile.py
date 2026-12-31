"""Cross-check release quantities, budget and modeled comparisons. No hardware disposition."""
import os, csv
from pathlib import Path
import pandas as pd
assert __debug__
os.chdir(Path(__file__).resolve().parents[1])
def read(f):return pd.read_csv(f,dtype={'case':str})
a=read('Audit/budget.csv')
total=a['EUR ten incl IVA'].sum()
assert round(total,2)==464.67, total
print(f'Ten-unit planning estimate EUR {total:.2f} / node EUR {total/10:.2f} / remaining EUR {500-total:.2f}')
assert len(read('Audit/closure.csv'))==26
assert len(read('Power/test_matrix.csv'))==19
assert len(read('Power/faults.csv'))==6600
j=read('Engineering/BOM.csv')
assert len(j)==46 and len(j[j.Fit=='SMT'])==35
print('26 review gates, 19 planned bench tests, 6600 electrical stress rows')
for file,n in [('valencia',1296),('locations',1242),('winter',2340),('bearing',3600),('seasonal',108)]:
 d=read('Solar/'+file+'.csv')
 assert len(d)==n
 if file in ('winter','bearing'):
  assert (d.h_rx_on>=0).all() and (abs(d.h_rx_on+d.h_rx_off+d.h_after_stop-d.h_total)<.00002).all()
 print(file,n)
d=read('Solar/winter.csv')
for name in ['100','150','guard50']:
 t=d[(d['case']==name)&(d.bearing=='S45')]
 assert len(t)==60
 z=t.groupby('city').agg(rx=('h_rx_on','sum'),total=('h_total','sum'))
 assert (z.total==43344).all()
 print('S45',name,(100*z.rx/z.total).round(2).to_dict())
a=read('Solar/bearing.csv')
r=read('Solar/holdout.csv')
for city in ['A Coruna','Lugo','Valencia']:
 st=a[(a.city==city)&(a['case']=='standard')]
 fit=st[st.season<2020]
 test=st[st.season>=2020]
 assert len(fit)==len(test)==100 and not set(fit.season)&set(test.season)
 best=fit.groupby('azimuth').h_rx_on.sum().idxmax()
 ref=r[(r.city==city)&(r['case']=='standard')].iloc[0]
 assert best==ref.azimuth
 for az,pct in [(180,ref.south_pct),(best,ref.pct)]:
  b=test[test.azimuth==az]
  assert abs(b.h_rx_on.sum()/b.h_total.sum()*100-pct)<1e-4
 print(city,'fitted bearing',best,'validation percent vs south',ref.pct,ref.south_pct)
print('Numeric cross-checks complete. No physical or procurement tests are marked passed.')
