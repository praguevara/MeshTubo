"""Translation & roll screen for a keyed insulated gauge and two captive insulating pull strips.
Contact model is an engineering envelope, no physical spring or electrical test."""
import numpy as np, trimesh as tr, itertools as it, csv
from pathlib import Path
def load(a):return tr.load(Path('meshes')/(a+'.stl'))
def vol(a,b):
 if (a.bounds[0]>b.bounds[1]).any()or (a.bounds[1]<b.bounds[0]).any():return 0.
 return abs(float(tr.boolean.intersection([a,b],engine='manifold').volume))
top,cell,key,guard,board,lp,ln=map(load,['top','cell','key','guard','board','leaf_right','leaf_left'])
c=2.825
rows=[]
for dx,dy,roll in it.product([-.5,0,.5],[-.15,0,.15],[-3,0,3]):
 a=key.copy().apply_transform(tr.transformations.rotation_matrix(np.deg2rad(roll),[1,0,0],[0,0,c])).apply_translation([dx,dy,0])
 sweep=tr.convex.convex_hull(np.vstack([a.vertices,a.vertices+[0,0,22]]))
 ok=vol(sweep,top)
 b=a.copy().apply_transform(tr.transformations.rotation_matrix(np.pi,[0,0,1],[61.5,0,c]))
 bad=vol(b,top)
 # Compare shoulder contact at +9.0 mm approach to envelope for Ø8.64 positive opening.
 b.apply_translation([0,0,9])
 stop=vol(b,top)
 rows.append([dx,dy,roll,ok,bad,stop])
with open('keycheck.csv','w') as f:
 w=csv.writer(f);w.writerow('axial_mm lateral_mm roll_deg good_sweep_mm3 reversed_seated_mm3 reversed_raised9_mm3'.split());w.writerows(rows)
r=np.array(rows)
print('Upright constrained paths',len(r),'max intended overlap',r[:,3].max(),'mm3')
print('Reverse overlap attempts (min), seated and 9 mm raised',np.min(r[:,4:],axis=0),'mm3')
print('At +9 mm, lower edge of central aperture above model leaf by',round(c+9-4.32-max(lp.bounds[1,2],ln.bounds[1,2]),3),'mm')
assert r[:,3].max()<1e-5 and r[:,4:].min()>1
# A raw unkeyed cylinder is physically symmetric. Always demonstrate this bypass.
assert vol(cell,top)<1e-5
print('Negative control: unkeyed cylinder seats. Do not rely on key alone.')
# Insulating strips are a fixture, not printed or installed. Target is a 7x25x0.125 strip
# between each terminal and its leaf. Assume springs independently restrained while fitting.
for length in [64.85,64.95,65.15]:
 for side,contact in [(-1,ln),(1,lp)]:
  x=61.5+side*(length/2+(.18 if side>0 else 0)+.10)
  strip=tr.creation.box([.125,7,25]).apply_translation([x,0,8.0])
  for obstacle in [top,board]:assert vol(strip,obstacle)<1.e-5
  stop=(.18 if side>0 else 0)+.20
  compressed=contact.copy().apply_translation([side*((length-64.95)/2+stop),0,0])
  assert vol(compressed,strip)<1.e-5
  assert abs(contact.extents[1]-6.35)<.01
print('Six 7 × 25 × 0.125 mm strip positions clear top and board with separately retracted leaves.')
print('No claim for roll >3°, angled insertion, missing or misbonded key, torn separator or exposed can.')
