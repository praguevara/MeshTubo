"""Fair paired winter experiments. Reinitialize 1 Nov of each year, evaluate through the last day of February. Unattended, no fault recovery credit."""
import numpy as np,pvlib,pandas as pd,ctypes as ct,os,subprocess,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import weather as w,pvc
os.chdir(Path(__file__).parent)
def run():
 with tempfile.TemporaryDirectory() as d:
  src=Path(d)/'quarter.c'
  src.write_text(Path('screen.c').read_text().replace('92*24','30*24').replace('int eligible=pv>0','int inrange=cell.wall>=2 && cell.wall<=43 && tc>=2 && tc<=43 && amb[h]>=2 && amb[h]<=43; int eligible=(!x[20]||inrange)&&pv>0').replace('faults++;fast=0;', 'faults++;goto finish;fast=0;').replace('    const double stats[]','    finish: ;\n    const double stats[]'))
  so=Path(d)/'w.so'
  subprocess.run(['cc','-I.','-O3','-fPIC','-shared',str(src),'-o',str(so),'-lm'],check=True)
  fn=ct.CDLL(str(so)).screen
  fn.argtypes=[ct.c_int]+[np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')]*5;fn.restype=None
  dates=w.index()
  rows=[]
  for city in ['A Coruna','Lugo','Valencia']:
   g,temp=w.load(city);f=np.load(w.DIR/(city+'.npz'));speed=np.load(w.DIR/(city+'-wind.npz'))['v']
   sun=pvlib.solarposition.get_solarposition(dates,*w.SITES[city],altitude=float(f['alt']),temperature=temp)
   scenarios=[('80',2,80,0,11),('100',2,100,0,11),('120',2,120,0,11),('150',2,150,0,11),('200',2,200,0,11),('3W',3,100,0,11),('cool20',2,100,20,11),('cool50',2,100,50,11),('8.5mA',2,100,0,8.5),('cool50_8.5',2,100,50,8.5),('cool50_3W',3,100,50,11),('cool50_4V',2,100,50,11),('guard50',2,100,50,11),('guard50_low',2,100,50,8.5),('guard_lowT',2,100,50,11),('guard_highT',2,100,50,11),('guard50_sol',3,100,50,8.5),('guard50_bad',2,100,50,11)]
   jobs=[]
   for bearing in ['S45','SE45','SW45','S60']:
    tilt,az=w.FACES[bearing]
    qb,qc=pvc.exposure(sun,*[f[k].astype(float) for k in ('dni','dhi','ghi')],az,tilt,True)
    for wind in [.15,.70]:
     for y in range(2015,2025):
      mask=(dates>=pd.Timestamp(f'{y}-11-01',tz='UTC'))&(dates<pd.Timestamp(f'{y+1}-03-01',tz='UTC'))
      flux=g[bearing][mask].copy();ta=temp[mask].copy()
      h=np.r_[np.column_stack([qb[mask]*.25,qc[mask]*.25,pvc.ua(speed[mask]*wind)]).ravel(),np.ones(len(flux))]
      for name,W,current,cool,load in scenarios:
       if bearing!='S45' and name not in ['100','cool50','cool50_8.5','guard50','guard50_low','guard_lowT','guard_highT']:continue
       guard=name.startswith('guard')
       lo,hi={'guard_lowT':(10.4,45.),'guard_highT':(14.86,39.46)}.get(name,(12.59,42.2))
       perf=.45 if name=='guard50_bad' else .675
       param=np.array([W,load,3200,perf,4000 if name=='cool50_4V' or guard else 4200,0,8,6,.055,1,720,0,1,lo,hi,1,.6,current,300 if current==200 else 200,cool,int(guard)],float)
       jobs.append((dict(city=city,season=y,bearing=bearing,wind=wind,case=name,W=W,cc=current,load=load,cool=cool),flux,ta,h,param))
   def evaluate(job):
    row,flux,ta,h,x=job;z=np.zeros(32)
    fn(len(ta),flux,ta,h,x,z)
    hours=len(ta)-720
    unserved=hours-z[27]+z[21]
    assert 0<=unserved<=hours and (z[1] or z[27]==hours)
    return {**row,'first_event':int(z[1]),'h_total':hours,'h_after_stop':hours-z[27],'h_rx_off':z[21],'h_rx_on':hours-unserved,'h_CC_clip':z[23],'cold_unsunk_mAh':z[24],'CC_clip_mAh':z[25],'charged_mAh':z[22],'h_charge_airproxy_below0':z[30],'reserve_V':z[5]}
   with ThreadPoolExecutor(6) as pool:rows.extend(list(pool.map(evaluate,jobs)))
   print(city,len(rows),flush=True)
  df=pd.DataFrame(rows)
  df.round(5).to_csv('winter.csv',index=False)
  a=df.groupby(['city','bearing','case'],sort=False).agg(quarters=('first_event','size'),h_total=('h_total','sum'),h_rx=('h_rx_on','sum'),h_sleep=('h_rx_off','sum'),h_stopped=('h_after_stop','sum'),faults=('first_event',lambda v:(v>0).sum()),h_clipped=('h_CC_clip','sum'),h_cold_charge_proxy=('h_charge_airproxy_below0','sum'),mAh_clipped=('CC_clip_mAh','sum'),mAh_cold=('cold_unsunk_mAh','sum'),mAh_charged=('charged_mAh','sum'))
  a['rx_pct']=100*a.h_rx/a.h_total
  assert (a.quarters==20).all()
  a.round(4).to_csv('winter-summary.csv')
  print(a.reset_index().query("bearing=='S45'")[['city','case','faults','rx_pct']].round(2).to_string(index=False))
if __name__=='__main__':run()
