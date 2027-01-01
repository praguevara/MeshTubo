"""Build the JLCPCB upload files in this folder. Run with a Python that has KiCad 10's pcbnew.
JLCPCB fits everything with an LCSC code except the thermistor. A1, A2, J3 and TH1 are left for you."""
import csv,math,subprocess,sys,tempfile,zipfile
from pathlib import Path
import pcbnew
OUT=Path(__file__).resolve().parent; BOARD=OUT.parent; NAME='MeshTubo-v1.0'; BY_HAND={'A1','A2','J3','TH1'}
# JLCPCB's library draws these parts turned from KiCad's zero. Degrees, then centre in footprint mm.
# Found by matching pad numbers and outlines with their library. Check again if a code changes.
FIX={'C19725033':(270,0,0),'C2862740':(180,0,0),'C80628':(180,0,0),'C157931':(180,1.25,0),'C173752':(180,1,0)}
SAME={'C15850','C49678','C2480','C136345','C2763614','C17855','C136838','C4310','C149504','C17556','C17408','C26112','C17514','C17713'}
b=pcbnew.LoadBoard(str(BOARD/'MeshTubo.kicad_pcb')); fp={f.GetReference():f for f in b.GetFootprints()}
bom=[];pos=[]
for r in csv.DictReader(open(BOARD/'parts.csv')):
    refs=[x for x in r['Refs'].split() if x not in BY_HAND]
    if not refs: continue
    c=r['LCSC']
    if c not in FIX and c not in SAME: sys.exit(f'{refs}: rotation of {c} has not been checked')
    bom.append([r['Part'],','.join(refs),r['Footprint'],c]); d,dx,dy=FIX.get(c,(0,0,0))
    for x in refs:
        f=fp[x]; a=math.radians(f.GetOrientationDegrees()); p=f.GetPosition()
        if f.IsFlipped(): sys.exit(x+' is on the back')
        X=p.x/1e6+dx*math.cos(a)+dy*math.sin(a); Y=p.y/1e6-dx*math.sin(a)+dy*math.cos(a)
        pos.append([x,f'{X:.3f}mm',f'{-Y:.3f}mm','Top',f'{(f.GetOrientationDegrees()+d)%360:g}'])
def put(n,h,rows): csv.writer(open(OUT/n,'w',newline=''),lineterminator='\n').writerows([h]+rows)
put(f'{NAME}-bom.csv',['Comment','Designator','Footprint','JLCPCB Part #'],bom)
put(f'{NAME}-placements.csv',['Designator','Mid X','Mid Y','Layer','Rotation'],sorted(pos))
# No paste on the two radio modules, so their pads stay flat for hand fitting.
for x in ('A1','A2'):
    for p in fp[x].Pads(): s=p.GetLayerSet(); s.RemoveLayer(pcbnew.F_Paste); p.SetLayerSet(s)
    for g in list(fp[x].GraphicalItems()):
        if g.GetLayer()==pcbnew.F_Paste: fp[x].Remove(g)
with tempfile.TemporaryDirectory() as t:
    t=Path(t); q=t/f'{NAME}.kicad_pcb'; (t/f'{NAME}.kicad_pro').write_text((BOARD/'MeshTubo.kicad_pro').read_text()); pcbnew.SaveBoard(str(q),b,True); g=t/'g'; g.mkdir()
    run=lambda *a: subprocess.run(['kicad-cli','pcb','export',*a,'-o',str(g)+'/',str(q)],check=True,stdout=subprocess.DEVNULL)
    run('gerbers','-l','F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'); run('drill','--excellon-separate-th')
    with zipfile.ZipFile(OUT/f'{NAME}-gerbers.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(g.iterdir()):
            if f.suffix!='.gbrjob': z.write(f,f.name)
print(len(bom),'part types,',len(pos),'parts')
subprocess.run([sys.executable,str(OUT/'verify.py')],check=True)
