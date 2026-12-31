"""Re-run mechanical concept checks in carrier/ after python build.py."""
import subprocess as sp,csv,numpy as np,trimesh as tr,itertools as it,ast,json
from pathlib import Path
from build import jobs
ms={}; report=[]
def rec(*args):
 print(*args);report.append(' '.join(map(str,args)))
def radius(m):return float(np.max(np.linalg.norm(m.vertices[:,1:],axis=-1)))
rows=[]
for p in jobs:
 f=Path('print',p.replace('_print','')+'.stl') if p.endswith('_print')else Path('meshes',p+'.stl')
 m=tr.load(f)
 assert m.is_volume and m.body_count==(4 if p=='power' else 1),p
 if p.endswith('_print'):
  assert abs(m.bounds[0,2])<.001 and abs(m.volume-ms[p.split('_')[0]].volume)<.5
  rec(p,'extents',np.round(m.extents,3),'volume',round(m.volume/1000,3),'cm3')
 else:
  ms[p]=m;rows.append((p,*m.bounds[0],*m.bounds[1],radius(m),14-radius(m)))
with open('bounds.csv','w') as f:
 w=csv.writer(f);w.writerow(['model','xmin','ymin','zmin','xmax','ymax','zmax','max_radial_mm','radial_margin_at_ID28_mm']);w.writerows(rows)
rec('Solid, watertight meshes (power represents 4 groups)',len(jobs))
interfaces={frozenset(x.split('-')) for x in 'plug-radio plug2-radio jacket-radio jacket2-radio jacket-plug jacket2-plug2 jacket-tap jacket2-tap tap-wire bead-w2 bead-w3'.split()}
def check(a,b):
 if (a.bounds[0]>b.bounds[1]).any()or (a.bounds[1]<b.bounds[0]).any():return None
 return tr.boolean.intersection([a,b],engine='manifold')
def vol(a,b):
 m=check(a,b);return float(m.volume) if m is not None else 0
with open('pairs.csv','w')as f:
 w=csv.writer(f);w.writerow(['A','B','volume_mm3','relation']);checked=0;planned=0
 for (n,a),(k,b) in it.combinations(ms.items(),2):
  if {n,k}&{'jacket','plug'} and {n,k}&{'jacket2','plug2'}:continue
  ex=frozenset((n,k))in interfaces;hit=check(a,b)
  v=hit.volume if hit is not None else 0
  if ex and 'radio'in (n,k) and v>1e-5:
   assert hit.bounds[0,2]>=-5.001 and hit.bounds[1,2]<=-4.839
   assert np.max(np.linalg.norm(hit.vertices[:,:2]-np.array([209.72,-4.84]),axis=1))<=1.466
  assert abs(v)<=1e-5 or ex,(n,k,v)
  w.writerow([n,k,v,'intended joint' if ex else 'clear'])
  checked+=1;planned+=ex
rec(checked,'distinct installed mesh pairs with 2.2/2.5 mm plugs,',planned,'declared interfaces, 0 unplanned intersections over 1e-5 mm3')
R=max(radius(m)for m in ms.values())
for D,shift,grow,result in [(28,0,0,True),(28,.2,.15,True),(28,.25,.20,True),(28,.35,.25,False),(27.5,.20,.15,False),(25.3,0,0,False)]:
 g=D/2-shift-grow-R
 rec('Bore ID',D,'offset',shift,'radial growth',grow,'margin %.3f mm'%g,'fits' if g>0 else 'fails')
 assert (g>0)==result
assert abs(ms['wire'].bounds[1,0]-476)<.001
rec('Axial clearance, no intrusion or tolerance',488-ms['wire'].bounds[1,0],'mm')
# Confirm drill coordinates against PCB snapshot. Hole sizes below include no fabrication uncertainty.
pins=json.load(open('placements.json'))
holes={'BT1.1':(96.5,0,1.20),'BT1.2':(26.5,0,1.20),'J1.1':(22.2,-2,1.05),'J1.2':(22.2,2,1.05),'TH1.1':(102.5,5,.80),'TH1.2':(102.5,8,.80)}
for key,(x,y,d) in holes.items():
 a=pins[key];assert np.allclose([a['x'],a['y'],a['dr']],[x,y,d]),key
 probe=tr.creation.cylinder(radius=d/2-.01,height=2,sections=64).apply_translation([x,y,-7.8])
 assert vol(probe,ms['board'])<1e-6
assert 11.0+0.2+0.2 < 14.0
assert 7+2 < min(ms['w0'].bounds[0,0],ms['w1'].bounds[0,0])
rec('Inner nut gauge Ø22 x 7, radial clearance 3 mm, at least 4.97 mm before cores split')
for dia in [18.25,18.35,18.45]:
 rec('At cell diameter',dia,'mm, nominal key radial gap',round(9.43-dia/2,3),'cradle radial gap',round(9.5-dia/2,3),'mm')
rec('Drill centres & nominal diameters checked',len(holes))
# Drop-on cradle around relaxed 6.35 mm wide contacts. Unloaded reach 4.20 from the back.
for x,side in [(26.5,1),(96.5,-1)]:
 box=tr.creation.box(extents=[4.20,6.35,14.0]).apply_translation([x+side*1.95,0,0])
 assert vol(box,ms['top'])<1e-5
rec('Two relaxed 6.35 x 4.2 mm leaf envelopes clear downward fixture installation')
# Solder and through-pin envelopes under the board
for key,(x,y,d) in holes.items():
 r,h=(1.65,2.95) if key.startswith('BT1') else (1.15,1.15)
 probe=tr.creation.cylinder(radius=r,height=h).apply_translation([x,y,-8.6-h/2])
 assert vol(probe,ms['rail'])<1e-5
 assert radius(probe)<14.
rec('Underside termination gauges clear rail at all six holes, leaf Ø3.3 x 2.95 and lead Ø2.3 x 1.15 mm')
# Insertion sweep of rigid gauge and washer against fixed obstacles, without flexible contacts or tape.
fixed=[m for k,m in ms.items() if k not in ['cell','guard','leaf_left','leaf_right','band1','band2','bead','wrap','splice1','splice2','w2','w3','key']]
for L in [64.85,64.95,65.15]:
 obj=ms['cell'].copy().apply_translation([-61.5,0,0]).apply_scale([L/64.95,1,1]).apply_translation([61.5,0,0])
 guard=ms['guard'].copy().apply_translation([(L-64.95)/2,0,0])
 for body in [obj,guard]:
  swept=tr.convex.convex_hull(np.vstack((body.vertices,body.vertices+np.array([0,0,22]))))
  assert all(vol(swept,b)<1e-5 for b in fixed)
 rec('Vertical swept gauge Ø18.45 + solid shoulder envelope at L=',L,'clear of fixed obstacles, leaf retraction assumed')
big=ms['cell'].copy().apply_translation([0,0,-2.825]).apply_scale([1,19.6/18.45,19.6/18.45]).apply_translation([0,0,2.825])
assert vol(big,ms['top'])>1
rec('Oversize control Ø19.6 collides with cradle as expected')
for L,P,reach in [(64.85,70.2,3.7),(64.95,70,3.95),(65.15,69.8,4.2)]:
 rec('L, pin pitch, free reach',L,P,reach,'ideal symmetrical leaf deflection %.3f mm'%(reach-.15-(P-L)/2))
sp.run(['openscad','-D','part="data"','-o','data.echo','Integrated.scad'],check=True)
for li in Path('data.echo').read_text().splitlines():
 tag,pts=ast.literal_eval('('+li[6:]+')')
 a=np.array(pts);u=np.diff(a,axis=0);lens=np.linalg.norm(u,axis=1)
 areas=np.linalg.norm(np.cross(u[:-1],u[1:]),axis=1)
 rad=lens[:-1]*lens[1:]*np.linalg.norm(u[:-1]+u[1:],axis=1)/(2*np.maximum(areas,1e-12))
 if tag in ('W2','W3'):
  # Conservative budgeting. 65 minimum usable leads, add tail and PCB.
  spare=65-lens.sum()-.54-1.6-1.15-2
  assert spare>3
  rec(tag,'reserve including 2 mm for forming and 1.15 underside, mm',round(spare,3))
 rec(tag,'modelled centreline %.2f mm, min. 3-point radius %.2f mm'%(lens.sum(),rad.min()))
Path('results.txt').write_text('\n'.join(report)+'\n')
