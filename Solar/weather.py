"""Rebuild hourly inputs from Open-Meteo's ERA5 Historical Weather API."""
from pathlib import Path
import numpy as np,pandas as pd, subprocess,json,concurrent.futures as cf
DIR=Path(__file__).resolve().parent/'inputs'
SITES={'Lugo':(43.01,-7.56),'Alicante':(38.345,-0.49),'Valencia':(39.47,-0.38),'Madrid':(40.417,-3.704),'Barcelona':(41.39,2.17),'Sevilla':(37.39,-5.99),'Bilbao':(43.26,-2.93),'A Coruna':(43.36,-8.41),'Burgos':(42.34,-3.70),'Las Palmas':(28.12,-15.44)}
FACES={'Flat':(0,180),'S20':(20,180),'S35':(35,180),'S45':(45,180),'S60':(60,180),'S75':(75,180),'S90':(90,180),'SE45':(45,135),'SW45':(45,225),'E45':(45,90),'W45':(45,270),'N45':(45,0),'E90':(90,90),'W90':(90,270),'N90':(90,0)}
def get(city):
    lat,lon=SITES[city]
    u=f'https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=2015-10-01&end_date=2026-01-01&hourly=temperature_2m,direct_normal_irradiance,diffuse_radiation,shortwave_radiation&models=era5&timezone=GMT'
    fn=DIR/(city+'.npz')
    if fn.is_file():return
    s=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','120',u])
    j=json.loads(s)
    df=pd.DataFrame(j['hourly']).set_index('time')
    t=pd.to_datetime(df.index)
    assert t.equals(pd.date_range('2015-10-01','2026-01-01 23:00',freq='h')) and not df.isna().any().any()
    # radiation fields are mean values for the previous hour
    h=df.iloc[1:-23]
    np.savez_compressed(fn,temp=((df.temperature_2m.to_numpy()[:-24]+h.temperature_2m.to_numpy())/2).astype('f'),ghi=h.shortwave_radiation.to_numpy('f'),dni=h.direct_normal_irradiance.to_numpy('f'),dhi=h.diffuse_radiation.to_numpy('f'),lat=j['latitude'],lon=j['longitude'],alt=j['elevation'],url=u)
    print(city,len(h),j['latitude'],j['longitude'],j['elevation'],h.shortwave_radiation.sum()/10250,flush=True)
def index():return pd.date_range('2015-10-01 00:30','2025-12-31 23:30',freq='h',tz='UTC')
def load(city):
    import pvlib
    f=np.load(DIR/(city+'.npz'))
    ghi,dhi,dni,temp=[f[k].astype(float) for k in ['ghi','dhi','dni','temp']]
    pos=pvlib.solarposition.get_solarposition(index(),*SITES[city],altitude=float(f['alt']),temperature=temp)
    zen,az=pos.apparent_zenith.to_numpy(),pos.azimuth.to_numpy()
    ext=np.asarray(pvlib.irradiance.get_extra_radiation(index()))
    poa={'Flat':ghi}
    for key,(tilt,bearing) in list(FACES.items())[1:]:
        # Hay-Davies, isotropic ground with albedo 0.2
        flux=pvlib.irradiance.get_total_irradiance(tilt,bearing,zen,az,dni,ghi,dhi,dni_extra=ext,albedo=.20,model='haydavies')
        poa[key]=np.where(ghi>0,np.maximum(flux['poa_global'],0),0)
        assert np.all(np.isfinite(poa[key]))
    return poa,temp
if __name__=='__main__':
    DIR.mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(3) as pool:list(pool.map(get,SITES))
