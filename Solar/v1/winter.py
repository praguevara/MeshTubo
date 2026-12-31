"""Ten winters for the v1.0 board. Usage: python3 winter.py [folder with extra weather files]
Weather not in ../inputs is downloaded from Open-Meteo (ERA5). See README.md."""
import sys,shutil,tempfile,subprocess,json,math,ctypes as ct
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd,pvlib
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent))
import weather as w,pvc
X=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'weather'; X.mkdir(exist_ok=True)
for f in w.DIR.glob('*.npz'):
    if not (X/f.name).exists(): shutil.copy(f,X/f.name)
w.DIR=X; w.SITES.update({'Lleida':(41.62,.62),'Navacerrada':(40.79,-4.01)})
SITES=['A Coruna','Lugo','Burgos','Navacerrada','Madrid','Lleida','Barcelona','Valencia','Sevilla']
def wind(c):
    f=X/(c+'-wind.npz')
    if f.exists(): return
    la,lo=w.SITES[c]; u=f'https://archive-api.open-meteo.com/v1/archive?latitude={la}&longitude={lo}&start_date=2015-10-01&end_date=2026-01-01&hourly=wind_speed_10m&wind_speed_unit=ms&models=era5&timezone=GMT'
    v=np.array(json.loads(subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','90',u]))['hourly']['wind_speed_10m'],float)
    np.savez_compressed(f,v=((v[:-24]+v[1:-23])/2).astype('f'))
for c in SITES:
    w.get(c)
    try: wind(c)
    except subprocess.CalledProcessError: print('no wind data for',c,'- using 3 m/s')
A=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
so=Path(tempfile.mkdtemp())/'m.so'; subprocess.run(['cc','-I'+str(HERE.parent),'-O3','-fPIC','-shared',str(HERE/'model.c'),'-o',str(so),'-lm'],check=True)
fn=ct.CDLL(str(so)).run; fn.argtypes=[ct.c_int]+[A]*5; fn.restype=None
D=w.index(); N=len(D)
def site(c,face=(60,180)):
    f=np.load(X/(c+'.npz')); G,H,B,T=[f[k].astype(float) for k in('ghi','dhi','dni','temp')]
    s=pvlib.solarposition.get_solarposition(D,*w.SITES[c],altitude=float(f['alt']))
    p=pvlib.irradiance.get_total_irradiance(*face,s.apparent_zenith.values,s.azimuth.values,B,G,H,dni_extra=np.asarray(pvlib.irradiance.get_extra_radiation(D)),albedo=.2,model='haydavies')
    g=np.where(G>0,np.maximum(p['poa_global'],0),0); f=X/(c+'-wind.npz')
    v=np.load(f)['v'].astype(float) if f.exists() else np.full(N,3.)
    a,b=pvc.exposure(s,B,H,G,face[1],face[0],True); return g,T,a,b,pvc.ua(v*.4)
def limit(volts,R3): t=volts/38e-6; return 1/(1/298.15+math.log(1/(1/t-1/R3)/10e3)/3950)-273.15
def sim(S,light=1.,W=1.5,y=.675,rx=8.,tx=3.,cap=4900.,R3=100e3,absorb=.25,timer=360.):
    g,T,a,b,u=S; h=np.ascontiguousarray(np.column_stack([a*absorb*light,b*absorb*light,u])).ravel(); o=np.zeros(6*N)
    fn(N,np.ascontiguousarray(g*light),np.ascontiguousarray(T),h,np.array([W,y,rx,tx,cap,200.,4.05,limit(1.0075,R3),limit(.82,R3),limit(.115,R3),limit(.135,R3),.6,timer,.05]),o); return o.reshape(N,6)
WIN=[(D>=pd.Timestamp(f'{y}-11-01',tz='UTC'))&(D<pd.Timestamp(f'{y+1}-03-01',tz='UTC')) for y in range(2015,2025)]
def score(o):
    h=[(60-o[m,2]).sum()/60 for m in WIN]
    return dict(winters_with_outage=sum(x>.5 for x in h),worst_winter_h=round(max(h)),lowest_charge_pct=round(100*min(o[m,0].min() for m in WIN)),hottest_cell_C=round(o[:,5].max(),1))
FACES={'tilted':(60,180),'flat':(90,180),'flat SW':(90,225),'flat W':(90,270)}
CASES={'1.5 W panel, 11 mA':{},'quiet, 8.5 mA':dict(tx=.5),'busy, 15 mA':dict(tx=7.),'maximum legal transmit, 18.5 mA':dict(tx=10.5),'weak panel':dict(y=.45),'1 W panel':dict(W=1.),'2 W panel':dict(W=2.),'3 W panel':dict(W=3.),'worn cell, 3900 mAh':dict(cap=3900.),'grey pipe':dict(absorb=.70),'grey pipe, 2 W':dict(absorb=.70,W=2.),'R3 150k':dict(R3=150e3),
 'flat':dict(face='flat'),'flat, 1 W':dict(face='flat',W=1.),'flat, 2 W':dict(face='flat',W=2.),'flat SW':dict(face='flat SW'),'flat W':dict(face='flat W'),
 'timer reset':dict(timer=1e9),'flat, timer reset':dict(face='flat',timer=1e9),'flat SW, timer reset':dict(face='flat SW',timer=1e9),'flat W, timer reset':dict(face='flat W',timer=1e9)}
def case(c,k,l): q=dict(CASES[k]); return score(sim(S[c,q.pop('face','tilted')],l,**q))
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex:
        K=[(c,f) for c in SITES for f in FACES]; S=dict(zip(K,ex.map(lambda k:site(k[0],FACES[k[1]]),K)))
        J=[(c,k,l) for k in CASES for c in SITES for l in(1.,.5,.35,.25)]
        d=pd.DataFrame(list(ex.map(lambda j:dict(site=j[0],case=j[1],light=j[2],**case(*j)),J)))
    d.to_csv(HERE/'results.csv',index=False)
    d['s']=d.winters_with_outage.astype(str)+' / '+d.worst_winter_h.astype(str)+' h / '+d.lowest_charge_pct.astype(str)+' %'
    print('winters with an outage of 10 / worst winter / lowest charge')
    for k in CASES: print('\n'+k); print(d[d.case==k].pivot(index='site',columns='light',values='s').reindex(SITES)[[1.,.5,.35,.25]].to_string())
    print('\nhottest cell, grey pipe'); print(d[(d.case=='grey pipe')&(d.light==1)][['site','hottest_cell_C']].to_string(index=False))
