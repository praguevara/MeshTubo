"""Generate a fresh size, build and test in a separate directory. mm only."""
from pathlib import Path
import math,sys,subprocess,shutil
if len(sys.argv)!=5:sys.exit('python fit_panel.py width height thickness minimum_inactive_edge_mm')
w,h,t,b=map(float,sys.argv[1:])
assert all(map(math.isfinite,(w,h,t,b)))
if not(130<=w<=142 and 104<=h<=116 and 2.5<=t<=3.5 and b>=3.2):
 sys.exit('HOLD. Outside the tested size range or not enough inactive margin.')
r=Path(__file__).resolve().parent
p=r/'sizes'/f'{w:g}x{h:g}x{t:g}'
p.mkdir(parents=True,exist_ok=True)
for a in ['internal','baseline']:shutil.copytree(r/a,p/a,dirs_exist_ok=True)
for a in ['build.py','material.py']:shutil.copy(r/a,p/a)
src=(r/'Mount.scad').read_text().replace('width=136; height=110; thick=3;',f'width={w}; height={h}; thick={t};')
(p/'Mount.scad').write_text(src)
v=(r/'verify.py').read_text()
assert '63.3*g' in v
v=f'W={w};H={h};D={t}\n'+v.replace('63.3*g','(H/2+8.3)*g').replace('[(135.6,109.6),(136,110),(136.4,110.4)]','[(W-.4,H-.4),(W,H),(W+.4,H+.4)]').replace('w,h,3.1','w,h,D+.1').replace('137.2-w','W+1.2-w').replace('111.2-h','H+1.2-h').replace(',4.7]',',3.2+D/2]').replace('[(137.6,110,3),(136,111.6,3),(136,110,4.5)]','[(W+1.6,H,D),(W,H+1.6,D),(W,H,D+1.5)]')
v=v.replace('[-33,-9,.7]','[-33,-9,.7]')
(p/'verify.py').write_text(v)
(p/'inspection.txt').write_text(f'Panel width {w}, height {h}, thickness {t}, inactive edge {b}. All mm. Confirm box and wire route physically.\n')
for run in ['build','verify']:
 with open(p/(run+'.log'),'w')as f:subprocess.run([sys.executable,run+'.py'],cwd=p,stdout=f,stderr=subprocess.STDOUT,check=True)
print(p.name,'PASS dummy terminal only')
