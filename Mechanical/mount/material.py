"""0.20 mm voxel estimate. Four .45 mm walls, 1 mm skins, 35% infill. Ignores travel and supports."""
import numpy as np,glob,scipy.ndimage as ndi
out={}
import trimesh
total=0
for f in sorted(glob.glob('print/*.stl')+glob.glob('internal/*.stl')+glob.glob('baseline/*.stl')):
 a=trimesh.load(f).triangles.copy()
 mass=np.sum(np.linalg.det(a))/6*.00127
 if f.startswith("internal") or f in ("print/coupon.stl","print/keytest.stl"):
  out[f]=mass;print(f,"solid allowance",mass,flush=True);continue
 a-=np.min(a,(0,1))
 # 0.2 mm resolution, 4 walls at .45 mm, 1mm skins
 a=a*5+1
 b=np.roll(a,1,axis=1)
 X,Y,Z=np.rint(a.max((0,1))).astype(int)+2
 grid=np.zeros((Z,Y,X),bool)
 for z in range(Z):
  k=a[:,:,2]>z+.49991
  U=k!=np.roll(k,1,axis=1)
  A=a[U];B=b[U]
  segs=(A+(B-A)*((z+.49991-A[:,2])/(B[:,2]-A[:,2]))[:,None]).reshape(-1,2,3)
  for c,d in segs:
   p,q=sorted([c[1],d[1]])
   if p==q:continue
   yy=np.arange(int(p+.5),int(q+.5))
   if len(yy):
    xx=(c[0]+(yy+.5-c[1])*(d[0]-c[0])/(d[1]-c[1])+.5).astype(int)
    grid[z,yy,xx]^=True
 grid=np.cumsum(grid,axis=2,dtype=np.uint8)%2
 inside=ndi.minimum_filter(grid,size=(11,1,1),mode="constant")
 for z,g in enumerate(grid):
  if g.any():inside[z]&=ndi.distance_transform_edt(g)>9
 print(f,"mesh vs voxel",mass,grid.sum()*.00127/125,flush=True)
 w=mass*(1-.65*inside.sum()/grid.sum())
 print(f,mass,w,flush=True)
 out[f]=w
old=out['baseline/pole.stl']*2+out['baseline/tray.stl']+out['baseline/wedge.stl']
new=out['print/saddle.stl']+out['print/service.stl']+out['print/rail.stl']*2+out['print/beam.stl']
inside=sum(v for k,v in out.items() if k.startswith('internal'))
print("Prior external / revised external / internal grams",old,new,inside)
print("Projected g per node",new+inside,"ten plus coupons and 10% margin",1.10*(10*(new+inside)+out['print/coupon.stl']+out['print/keytest.stl']))
