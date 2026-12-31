from pathlib import Path
import subprocess as sp,concurrent.futures as cf
import trimesh as tr
pr='beam rail saddle service coupon keytest'.split()
geo='upper lower frame back1 back2 panel tube mast cap'.split()
def emit(n):
 f=Path('print' if n in pr else 'geometry')/(n+'.stl')
 f.parent.mkdir(exist_ok=True)
 a=sp.run(['openscad','--export-format','binstl','-D',f'part="{n}"','-o',str(f),'Mount.scad'],capture_output=True,check=True)
 if b'WARNING' in a.stderr:print(n,a.stderr)
 m=tr.load(f);print(n,m.is_volume,m.body_count,m.extents.round(2),round(m.volume*.00127,2))
 assert m.body_count==1 and m.is_volume
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5) as pool:list(pool.map(emit,pr+geo))
