"""Cross-check the winter panel direction through summers and continuous operation."""
import locations as loc,weather as w,inspect,pandas as pd
w.FACES={'Flat':(0,180),'S45':(45,180),'240':(45,240),'135':(45,135)}
s=inspect.getsource(loc.simulate)
s=s[:s.index('      variants=')]+'''      variants=[('base',2,100,200,0)]
'''+s[s.index('      for o in'):]
s=s.replace("['S45','SE45','SW45','S60']","['S45','240','135']").replace("for load in [8.5,11,15]","for load in [11]").replace("'locations.csv'","'seasonal.csv'")
exec(s,loc.__dict__)
loc.simulate()
d=pd.read_csv('seasonal.csv')
assert len(d)==108
ref=pd.read_csv('locations.csv').query("case=='base' and bearing=='S45' and load==11")
assert (ref.reset_index(drop=True).fillna(-101)==d.query("bearing=='S45'").reset_index(drop=True).fillna(-101)).all().all()
print(d.query("lo==12.59 and rho==0.75")[['city','bearing','wind','days_after_warmup','max_cell_C','first_event','h_avg45','h_wall45','rx_off_hours']].round(2).to_string(index=False))
