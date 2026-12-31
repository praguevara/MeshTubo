"""Populate extra inland Galician data if absent. Existing ERA5 archive included for offline replay."""
import weather as w, numpy as np,pandas as pd, subprocess,json
def wind(city):
 lat,lon=w.SITES[city];f=w.DIR/(city+'-wind.npz')
 if not f.exists():
  url=f'https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=2015-10-01&end_date=2026-01-01&hourly=wind_speed_10m&models=era5&timezone=GMT&wind_speed_unit=ms'
  j=json.loads(subprocess.check_output(['curl','--retry','2','-fsSL','--max-time','60',url]))
  u=j['hourly'];v=np.asarray(u['wind_speed_10m'],float)
  assert u['time'][0]=='2015-10-01T00:00' and len(v)==len(w.index())+24 and np.isfinite(v).all()
  np.savez_compressed(f,v=((v[:-24]+v[1:-23])*.5).astype('f'),url=url)
if __name__=='__main__':
 for c in ['A Coruna','Lugo']:
  w.get(c);wind(c)
