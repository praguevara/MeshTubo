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

    djf=np.isin(w.index().month,[12,1,2])*1.
    results=[]
    for city in ['A Coruna','Lugo','Valencia']:
      g,ta=w.load(city)
      f=np.load(w.DIR/(city+'.npz'));speed=np.load(w.DIR/(city+'-wind.npz'))['v']
      pos=pvlib.solarposition.get_solarposition(w.index(),*w.SITES[city],altitude=float(f['alt']),temperature=ta)
      jobs=[]
      # Comparison interventions differ from the selected 2W panel, TS block and 100 mA setting.
      variants=[('fallback',2,80,200,0),('base',2,100,200,0),('cc120',2,120,200,0),('cc150',2,150,200,0),('cc200',2,200,300,0),('big',3,100,200,0),('cool',2,100,200,20),('coolBig',3,100,200,20),('cool50',2,100,200,50),('ideal',2,100,200,0)]
      for o in ['S45','SE45','SW45','S60']:
        tilt,az=w.FACES[o]
        qb,qc=pvc.exposure(pos,*[f[x].astype(float) for x in ('dni','dhi','ghi')],az,tilt,True)
        for wind,rho in itertools.product([.15,.70],[.50,.75]):
          h=np.r_[np.column_stack([qb*(1-rho),qc*(1-rho),pvc.ua(speed*wind)]).ravel(),djf]
          for lo,hi in [(12.59,42.2),(14.86,39.46),(10.4,45.)]:
            for load in [8.5,11,15]:
              for name,W,current,ilim,cool in variants:
                if o!='S45' and name not in ('base','big','cool'):continue
                if rho!=.75 and name not in ('base','cool'):continue
                if load!=11 and name not in ('base','cool','cc150','big'):continue
                pr=.75 if name=='ideal' else .675
                x=np.array([W,load,3200,pr,4200,0,8,6,.055,1,720,0,1,lo,hi,1,.6,current,ilim,cool],float)
                row=dict(city=city,bearing=o,rho=rho,wind=wind,lo=lo,hi=hi,load=load,case=name,watts=W,charge=current,input=ilim,cool=cool,pr=pr)
                jobs.append((row,g[o],h,x))
      def run(job):
          row,flux,h,x=job;z=np.zeros(32)
          fn(len(ta),flux,ta,h,x,z)
          return {**row,**dict(zip(cols,z))}
      with ThreadPoolExecutor(7) as pool:
        df=pd.DataFrame(pool.map(run,jobs))
      assert df.query('first_event==0').days_after_warmup.eq(3653).all()
      print(city,len(df),flush=True)
      results.append(df)
      pd.concat(results).round(6).to_csv('locations.csv',index=False)
if __name__=='__main__':simulate()
