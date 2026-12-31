from pathlib import Path
import subprocess as sp,concurrent.futures as cf,sys
def export(p):
 f=Path('print',p.replace('_print','')+'.stl') if p.endswith('_print')else Path('meshes',p+'.stl')
 pr=sp.run(['openscad','--export-format','binstl','-D','part="'+p+'"','-o',str(f),'Integrated.scad'],capture_output=True,text=True)
 if pr.returncode or 'WARNING: ' in pr.stderr or 'ERROR:' in pr.stderr:print(p,pr.stderr)
 assert pr.returncode==0
jobs='rail top upper rail_print top_print upper_print cell guard leaf_left leaf_right board power mcu radio bead wrap splice1 splice2 key key_print w0 w1 w2 w3 plug plug2 jacket jacket2 tap wire band1 band2 '.split()
if __name__=='__main__':
 for m in ['meshes','print']: Path(m).mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(5) as pool:list(pool.map(export,sys.argv[1:] or jobs))
