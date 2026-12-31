"""Re-plot in a fresh directory, compare all layers, drill, placements, and connectivity."""
import collections,subprocess,tempfile,pathlib,os,xml.etree.ElementTree as ET
from pathlib import Path
assert __debug__
os.chdir(Path(__file__).resolve().parents[1])
def run(*a):
 subprocess.run(['kicad-cli',*a],check=True,stdout=subprocess.DEVNULL)
def stable(f):
 return [l for l in f.read_bytes().splitlines() if not (b'CreationDate' in l or (l.startswith((b'G04 Created by KiCad',b'; DRILL file KiCad')) and b' date ' in l))]
def parse(f):
 r=ET.parse(f)
 return (sorted((x.get('ref'),x.findtext('value'),x.findtext('footprint')) for x in r.findall('.//components/comp')),sorted((p.get('ref'),p.get('pin'),n.get('name')) for n in r.findall('.//nets/net') for p in n))
pcb='design/Node.kicad_pcb'
layerlist='F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts'
with tempfile.TemporaryDirectory() as td:
 tmp=Path(td)
 run('sch','export','netlist','--format','kicadxml','design/Node.kicad_sch','-o',tmp/'net.xml')
 assert parse(tmp/'net.xml')==parse('Engineering/net.xml'), 'component or connectivity mismatch'
 run('pcb','export','pos','--format','csv','--units','mm','--smd-only','-o',tmp/'placements.csv',pcb)
 assert stable(tmp/'placements.csv')==stable(Path('Engineering/placements.csv'))
 run('pcb','export','gerbers','-l',layerlist,'-o',td+'/',pcb)
 run('pcb','export','drill','-o',td+'/',pcb)
 def gfiles(d):return {f.name for f in d.iterdir() if f.suffix not in {'.gbrjob','.xml','.csv'}}
 expected=Path('Engineering/plots')
 assert gfiles(tmp)==gfiles(expected) and len(gfiles(tmp))==8
 for name in sorted(gfiles(tmp)):
  assert stable(tmp/name)==stable(expected/name),name+' mismatch. Regenerate and review. Use KiCad 10.0.8.'
  print(name,'matches fresh export, ignoring only timestamps')
print('PASS schematic component/footprint/net tuples, 35 placements, 7 plotted layers and drill.')
