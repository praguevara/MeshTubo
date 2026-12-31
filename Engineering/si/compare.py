import numpy as np,math,itertools as it,csv,json
from functools import lru_cache
def dump(f,h,r):
 with open(f+'.csv','w') as fp:csv.writer(fp).writerows([h]+list(r))
nets=['MISO','MOSI','SCK','NSS']
@lru_cache(None)
def sig(dt,tr):
 t=np.arange(0,160,dt)
 w=2*np.pi*np.fft.rfftfreq(len(t),dt)
 a=np.zeros_like(t);a[:len(t)//2]=3.3
 return t-16,w,np.fft.rfft(np.roll(a,round(16/dt)))*np.exp(-.5*(w*tr/2.563103)**2)
def metrics(t,v):
 # reference time = 50% source. A crossing is a falling edge through 50% during the rising response.
 rev=np.sum((v[:-1]>=1.65)&(v[1:]<1.65))
 return v.max(),t[np.flatnonzero(abs(v-3.3)>.33)[-1]+1],t[np.argmax(v>=2.31)],rev
def model(z,h,er):
 # thin isolated microstrip geometry, w/h<1; other cases use explicit impedance and velocity
 u=.2/h;eff=(er+1)/2+(er-1)/2*(1/math.sqrt(1+12/u)+.04*(1-u)**2)
 return z or 60/math.sqrt(eff)*math.log(8/u+u/4),math.sqrt(eff)/299.792458
z0,delay=model(None,1.53,4.2)
# Lossless planar sections plus two vias, in source-to-receiver order.
# R shunt capacitance at each end. No mutuals or nonlinear clamps.
def stages(n,mode,fan,lv,cv,dist):
 sub=n+('_RX' if n=='MISO' else '_TX')
 def length(net,layer,near):
  return sum(math.hypot(u-x,v-y) for name,w,x,y,u,v,s in tracks if name==net and s==layer and (layer or (y<55)==near))
 mm=[length(sub,0,True),length(n,0,True),length(n,1,False),length(n,0,False)]
 assert min(mm)>0 and len([q for q in vias if q[0]==n])==2
 assert abs(sum(mm)-sum(math.hypot(u-x,v-y) for name,w,x,y,u,v,s in tracks if name in [sub,n]))<1e-6
 a,b,c,d=[('T',L*fan,mode) for L in mm]
 via=('V',lv,cv/2)
 chain=[a,('R',0,0),b,via,c,via,d]
 return chain[::-1] if n=='MISO' else chain
@lru_cache(12)
def chain(n,mode,fan,lv,cv,dist,rs,lp,cp):
 w=sig(.01,1)[1]
 a,b,c,d=1,0,0,1
 for k,x,y in stages(n,mode,fan,lv,cv,dist):
  if k=='T':
   co=np.cos(w*x);si=1j*np.sin(w*x)
   a,b,c,d=a*co+b*si/y,a*si*y+b*co,c*co+d*si/y,c*si*y+d*co
  else:
   yy=1j*w*.001*(cp if k=='R' else y);zz=(rs+1j*w*lp if k=='R' else 1j*w*x)
   a,c=a+b*yy,c+d*yy
   b,d=b+a*zz,d+c*zz
   a,c=a+b*yy,c+d*yy
 return a,b,c,d
for label,path in [("MT1-E","routes.json")]:
 _,_,tracks,vias,_=json.load(open(path));chain.cache_clear()
 rows=[]
 for net in nets:
  distance=0
  for rs,lp,cp in [(99,.45,.18),(101,.45,.18),(99,.8,.1),(101,.8,.3)]:
   worst=np.zeros(6)
   cases=0
   for (mode,fan),lv,cv in it.product([(65,.0066),(100,.0059),(z0,delay)],[.8,1.2,1.6],[.2,.35,.6]):
    A,B,C,D=chain(net,mode,fan,lv,cv,distance,rs,lp,cp)
    for rd,cl,tr in it.product([15,35,70,100,400],[3,6,12],[.5,1,2,5]):
     tt,w,src=sig(.01,tr);y=1j*w*cl*.001;H=1/(A+B*y+rd*(C+D*y))
     v=np.fft.irfft(src*H);u=np.fft.irfft(src*H*(A+B*y))
     pk,settle,hi,rev=metrics(tt[600:7200],v[600:7200]);cases+=1
     worst=np.maximum(worst,[pk,settle,hi,rev,max(u[600:7200]),-min(v[8600:15200])])
   rows.append([net,rs,lp,cp,cases,*worst]);print(*rows[-1],flush=True)
 dump(label,["net","ohm","nH","pF","cases","peak_V","settle_ns","t70_ns","recross","driver_peak_V","negative_excursion_V"],rows)
