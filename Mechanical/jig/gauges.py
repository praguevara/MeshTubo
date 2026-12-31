"""Generate two nonconductive blank cylinder gauges only. No metal hardware."""
import trimesh as tr, numpy as np
from pathlib import Path
for label,d,l in [('small',18.25,64.85),('large',18.45,65.15)]:
 gauge=tr.creation.cylinder(radius=d/2,height=l,sections=160).apply_translation([0,0,l/2])
 f=Path('gauge-'+label+'.stl')
 gauge.export(f)
 m=tr.load(f)
 assert m.is_volume and np.allclose(m.extents,[d,d,l],atol=1.e-4)
 print(f,'nominal diameter and length',d,l,'solid PETG upper allowance g',round(m.volume*.00127,2))
