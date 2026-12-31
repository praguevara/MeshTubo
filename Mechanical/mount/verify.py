"""Reproduce the unpowered fit checks after build.py. Purely geometric."""
from pathlib import Path
import math, json, itertools as it
import trimesh as tr, numpy as np
from scipy.interpolate import CubicSpline
from build import pr,geo
s=math.sqrt(.5)
T=np.array([[-1.,0,0,0],[0,-s,s,84],[0,s,s,130],[0,0,0,1]])
def point(p):return (T@np.r_[p,1.])[:3]
def sheet(m):return m.apply_transform(T)
def box(dim,c):return tr.creation.box(dim).apply_translation(c)
def cyl(r,h,c):return tr.creation.cylinder(r,h,sections=64).apply_translation(c)
def cut(a,b):
 if (a.bounds[0]>=b.bounds[1]).any() or (b.bounds[0]>=a.bounds[1]).any():return 0
 return tr.boolean.intersection([a,b],engine='manifold').volume
def check(a,b,lab,eps=.003):
 q=cut(a,b)
 if q>eps: print('INTERFERENCE',lab,q,flush=True);fails.append(lab)
fails=[]
M={n:tr.load('geometry/'+n+'.stl') for n in geo}
P={n:tr.load('print/'+n+'.stl') for n in pr}
assert all(m.is_volume and m.body_count==1 and abs(m.bounds[0,2])<.001 for m in P.values())
for i,j in [('beam','frame'),('rail','upper'),('rail','lower'),('service','back1'),('saddle','back2')]:
 assert abs(P[i].volume-M[j].volume)<.5
def mass(m):return m.volume*.00127
external=sum(mass(P[r])*q for r,q in [('rail',2),('saddle',1),('service',1),('beam',1)])
inside=sum(mass(tr.load(f))for f in Path('internal').glob('*.stl'))
old=sum(mass(tr.load('baseline/'+f+'.stl'))*n for f,n in [('wedge',1),('tray',1),('pole',2)])
for k,m in P.items():print(k,'size',np.round(m.extents,2),'solid grams',round(mass(m),3))
print('Old / new external solid grams %.2f / %.2f. Inside %.2f. Total %.2f.'%(old,external,inside,inside+external))
print('10 sets + 2 coupons once, with 10 percent overhead, g',round(1.1*(10*(inside+external)+mass(P['coupon'])+mass(P['keytest'])),1))
# Two 90 degree countersunk screws. Nominal 6 mm diameter and 16 mm length overall.
for g in [-1,1]:
 y=63.3*g
 bolt=tr.creation.revolve([[0,-11.97],[1.5,-11.97],[1.5,2.53],[3.0,4.03],[0,4.03]],sections=64)
 M['bolt'+str(g)]=sheet(bolt.apply_translation([0,y,0]))
 nut=tr.creation.cylinder(3.18,4,sections=6).apply_translation([0,y,-7])
 M['nut'+str(g)]=sheet(tr.boolean.difference([nut,cyl(1.55,5,[0,y,-7])],engine='manifold'))
 # Straight socket and driver access off the tube, and on it
 for pos,r,h in [(-14,4.6,17.92),(18,1.35,27.8)]:
  tool=sheet(cyl(r,h,[0,y,pos]))
  for k in geo:check(tool,M[k],('tool',pos,g,k))
# Tie path around each nominal 32 mm cylinder. Body only, no heads.
def tie(y,z,w,sgn,off):
 r=16.78;phi=math.atan2(y,w)-math.acos(r/math.hypot(w,y))
 p=np.linspace(phi,-math.pi-phi,101)
 path=np.array([[w,y]]+[[r*math.cos(a),r*math.sin(a)] for a in p]+[[-w,y]])
 vert=[];faces=[]
 for i,(x,u) in enumerate(path):
  a,b=path[i-1],path[(i+1)%len(path)]
  dirs=np.array([[x,u]-a,b-[x,u]]);dirs/=np.linalg.norm(dirs,axis=1)[:,None]
  d=dirs.mean(axis=0);d/=np.dot(d,d)
  for q,k in [(-.60,-2.4),(-.60,2.4),(.60,2.4),(.60,-2.4)]:vert.append((x+q*d[1],off+sgn*(u-q*d[0]),z+k))
  for j in range(4):
   a=4*i+j;b=4*i+(j+1)%4;c=(b+4)%(4*len(path));f=(a+4)%(4*len(path))
   faces.extend([[a,b,c],[c,f,a]])
 m=tr.Trimesh(vert,faces);m.fix_normals();assert m.is_volume
 print('Tie at',z,'mm, loop %.1f mm'%sum(np.linalg.norm(path-np.roll(path,1,axis=0),axis=1)))
 return m
for z in [77,139]:M['tie'+str(z)]=tie(20,z,7,1,0)
for z in [45,190]:
 for h in [z-8.5,z+8.5]:M['tie'+str(h)]=tie(21,h,10.5,-1,0)
 M['pole'+str(z)]=tie(21,z,10.5,1,-46)
# dummy terminal and centreline of 5 mm OD lead to cable entry below the service end
M['terminal']=sheet(box((21,11,5),[-33,-9,.7]))
start=point([-33,-9,-.6])
half=start[:2]/2
zbase=-64.
# Cubic-spline centreline with a free hanging U-bend. Rear of panel to gland.
ps=np.array([start,*[np.r_[start[:2],z] for z in [80,30,-15,-40,-55,-61]],*[np.r_[half*(1+np.cos(t)),zbase-np.linalg.norm(half)*np.sin(t)] for t in np.linspace(0,np.pi,65)],[0,0,-61],[0,0,-55],[0,0,-43],[0,0,-26]])
sp=CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(ps,axis=0),axis=1))],ps)
t=np.linspace(*sp.x[[0,-1]],1400)
pts=sp(t);rads=np.linalg.norm(sp(t,1),axis=1)**3/np.linalg.norm(np.cross(sp(t,1),sp(t,2)),axis=1)
print('Cable external mm, min. radius',round(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum(),2),round(rads.min(),2))
Path('geometry/lead.json').write_text(json.dumps(pts.tolist()))
def cable(pts):
 v=[];f=[]
 for i,(p,d) in enumerate(zip(pts,np.gradient(pts,axis=0))):
  d=d/np.linalg.norm(d);a=np.cross(d,[1,0,0]);a/=np.linalg.norm(a);b=np.cross(a,d)
  for j in range(16):
   v.append(p+2.55*(a*math.cos(j*math.pi/8)+b*math.sin(j*math.pi/8)))
   k=16*i+j;l=i*16+(j+1)%16
   if i:f.extend([[k,l,k-16],[l,l-16,k-16]])
   if i in (0,len(pts)-1) and 0<j<15:f.append([i*16,k,l] if i==0 else [i*16,l,k])
 m=tr.Trimesh(v,f);m.fix_normals();assert m.is_volume
 return m
assert rads.min()>40
assert np.linalg.norm(np.diff(pts,axis=0),axis=1).sum()<430
for name,r,zz,hh in [("gland",11,-14.5,23),("nut",11,3.5,7)]:
 M[name]=tr.boolean.difference([cyl(r,hh,[0,0,zz]),cyl(2.65,hh+1,[0,0,zz])],engine="manifold")
M["cable"]=cable(np.vstack([pts[::3],pts[-1]]))
N=0
for (a,m),(b,k) in it.combinations(M.items(),2):
 if {a,b} in [{'cap','tube'},{'cable','terminal'},{'nut','tube'},{'nut','cap'}]:continue
 check(m,k,(a,b));N+=1
print(N,'pairs checked. Cap, tube, gland nut and cable/terminal are intended interfaces.')
for k,m in M.items():
 if k not in geo:m.export('geometry/'+k+'.stl')
# Fit extremes with translation, including panel sliding between unbolted rails and keyed placement.
for u,v in it.product([-1,1],repeat=2):
 for w,h in [(135.6,109.6),(136,110),(136.4,110.4)]:
  q=sheet(box([w,h,3.1],[u*(137.2-w)/2,v*(111.2-h)/2,4.7]))
  for name in ['upper','lower','frame']:check(q,M[name],('limit',name,u,v,w,h),.003)
for n in ('upper','lower'):
 for shift in range(16):
  a=M[n].copy().apply_translation(T[:3,1]*shift*(1 if n=='upper' else -1))
  check(a,M['panel'],('slide',n,shift))
for i in range(17):
 for n in ('upper','lower','panel','terminal'):
  a=M[n].copy().apply_translation(T[:3,2]*(i*.5))
  check(a,M['frame'],('lower',n,i))
for dim in [(137.6,110,3),(136,111.6,3),(136,110,4.5)]:
 assert cut(sheet(box(dim,[0,0,4.7])),M['upper'])>1
print('12 extreme offsets, 32 rail slide positions, 17 seating positions. Three oversize controls rejected.')
# A service cap cannot translate out past the keeper on its axis.
for dz,hit in [(0,False),(.35,False),(.85,True),(1.2,True)]:
 v=cut(M['back1'],M['cap'].copy().apply_translation([0,0,-dz]))
 assert (v>.01)==hit,(v,dz)
 print('Cap withdrawal mm',dz,'intercepted',hit)
for sh in range(0,51):
 j=M['back1'].copy().apply_translation([0,-sh,0])
 for name in ['cap','tube','gland','cable']:check(j,M[name],('service seat',name,sh))
print('Failures:',len(fails));assert not fails
