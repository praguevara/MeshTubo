import trimesh as tr,numpy as np
from pathlib import Path
p=Path(__file__).parent
g,w=[tr.load(p/i) for i in ['J-pole-gauge.stl','reference-wire.stl']]
assert g.is_volume and w.is_volume and len(g.split())==1
print('Gauge size mm',g.extents,'volume mm3',g.volume,'total solid mass at 1.27g/cm3',g.volume*.00127)
print('Installed J pole bounds',w.bounds)
w.apply_translation([-226,0,2.95])
print('Coordinate shift [-226,0,2.95] mm')
for xyz,collision in [([0,0,0],False),([0,.10,0],False),([0,-.10,0],False),([0,.25,0],True),([0,-.25,0],True),([-.25,0,0],True)]:
 v=tr.boolean.intersection([g,w.copy().apply_translation(xyz)],engine='manifold').volume
 print(xyz, v,'mm3 intersected')
 assert bool(v>1e-5)==collision
