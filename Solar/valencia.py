"""One-minute checks for the 45 degree mount. Uses the saved 2015-2025 weather data."""
import ctypes as ct, itertools, tempfile, os, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pvlib,pandas as pd
import weather as w,pvc
os.chdir(Path(__file__).parent)
def simulate():
  with tempfile.TemporaryDirectory() as d:
    so=Path(d)/'runner.so'
    subprocess.run(['cc','-std=c11','-O3','-fPIC','-shared','-Wall','-Werror','screen.c','-o',str(so),'-lm'],check=True)
    fn=ct.CDLL(str(so)).screen
    fn.argtypes=[ct.c_int]+[np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')]*5
    fn.restype=None
    cols='first_day_from_start first_event timer_hits uv_day_from_start days_after_warmup min_V max_V h_target4200 h_charging4200 h_above4100 max_cell_C h_cell60 h_thermal_pause h_above4000_target wall_cell_avg_max_on_charge wallmax_on_charge tcmax_on_charge h_avg45 h_wall45 rx_off_hours max_off_run_h DJF_off_h DJF_charge_mAh DJF_at_limit_h DJF_blocked_cold_mAh DJF_unused_at_limit_mAh DJF_available_mAh DJF_hours DJF_drain_mAh charged_mAh h_airproxy_below0_charging h_PCBover80'.split()
    city='Valencia'
    djf=np.isin(w.index().month,[12,1,2])*1.
    g,ta=w.load(city)
    f=np.load(w.DIR/(city+'.npz'));speed=np.load(w.DIR/(city+'-wind.npz'))['v']
    pos=pvlib.solarposition.get_solarposition(w.index(),*w.SITES[city],altitude=float(f['alt']),temperature=ta)
    hour=w.index().hour.to_numpy()
    jobs=[]
    for o in ['SE45','S45','SW45']:
      tilt,az=w.FACES[o]
      qb,qc=pvc.exposure(pos,*[f[x].astype(float) for x in ('dni','dhi','ghi')],az,tilt,True)
      flux={p:g[o]*np.where(hour<12,.2 if p=='am' else 1.,.2 if p=='pm' else 1.) for p in ['am','pm','base','loss','6h','noext','awake','rescue2']}
      for rho,wind in itertools.product([.25,.5,.75],[.15,.70]):
        h=np.r_[np.column_stack([qb*(1-rho),qc*(1-rho),pvc.ua(speed*wind)]).ravel(),djf]
        for p,(lo,hi),load in itertools.product(flux,[(12.6,42.2),(14.86,39.46),(10.4,45.)],[8.5,11,15]):
          cap,pr=(2560,.45) if p=='loss' else (3200,.675)
          timer=360 if p=='6h' else 720
          ext=int(p not in ('6h','noext'))
          sleep=0 if p=='awake' else 2 if p=='rescue2' else .6
          row=dict(sleep=sleep,bearing=o,rho=rho,wind=wind,case=p,load=load,cap=cap,performance=pr,lo=lo,hi=hi,timer=timer,dpm=ext)
          x=np.array([2,load,cap,pr,4200,0,8,6,.055,1,timer,0,1,lo,hi,ext,sleep,100,200,0],float)
          jobs.append((row,flux[p],h,x))
    def run(job):
      row,flux,h,x=job
      z=np.zeros(32)
      fn(len(ta),flux,ta,h,x,z)
      return {**row,**dict(zip(cols,z))}
    with ThreadPoolExecutor(6) as pool:
      df=pd.DataFrame(pool.map(run,jobs))
    assert len(df)==1296 and df.query('first_event==0').days_after_warmup.eq(3653).all()
    df.round(6).to_csv('valencia.csv',index=False)
    df['complete']=df.first_event==0
    df['reserve']=df.complete & (df.min_V>=3.20)
    g=df.groupby(['case','bearing','load'])[['complete','reserve']].sum()
    print(g.unstack().to_string())
    g.to_csv('counts.csv')
    print(df.query("bearing=='SE45' and load==15 and wind==.15 and lo==12.6 and case in ['base','6h','noext']").round(3).to_string(index=False))
if __name__=='__main__':simulate()
