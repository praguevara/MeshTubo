"""Build jlcpcb/processor-stencil.zip: a small stencil that prints paste on the UNDERSIDE of the E73 module.
The pattern is the board's pad pattern in a mirror. Run with a Python that has KiCad 10's pcbnew."""
import subprocess,tempfile,zipfile
from pathlib import Path
import pcbnew
from pcbnew import VECTOR2I as V, FromMM as mm
HERE=Path(__file__).resolve().parent; W,H=60,60
src=next(f for f in pcbnew.LoadBoard(str(HERE/'MT3.kicad_pcb')).GetFootprints() if f.GetReference()=='A1')
P=[(p.GetNumber(),p.GetX()/1e6,p.GetY()/1e6,p.GetSizeX()/1e6,p.GetSizeY()/1e6) for p in src.Pads()]
assert len(P)==40 and src.GetOrientationDegrees()%90==0
cx=(min(p[1] for p in P)+max(p[1] for p in P))/2; cy=(min(p[2] for p in P)+max(p[2] for p in P))/2
b=pcbnew.BOARD()
def rect(layer,x,y,w,h,fill,t=0):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_RECT); s.SetStart(V(mm(x-w/2),mm(y-h/2))); s.SetEnd(V(mm(x+w/2),mm(y+h/2)))
    s.SetFilled(fill); s.SetWidth(mm(t)); s.SetLayer(layer); b.Add(s)
rect(pcbnew.Edge_Cuts,W/2,H/2,W,H,False,.1); area=0
for n,x,y,w,h in P:
    if int(n)>36: w=h=.9            # less paste under the middle, so the module does not float
    rect(pcbnew.F_Paste,W/2-(x-cx),H/2+(y-cy),w,h,True); area+=w*h
with tempfile.TemporaryDirectory() as t:
    q=Path(t)/'processor-stencil.kicad_pcb'; pcbnew.SaveBoard(str(q),b); g=Path(t)/'g'; g.mkdir()
    subprocess.run(['kicad-cli','pcb','export','gerbers','-l','F.Paste,Edge.Cuts','-o',str(g)+'/',str(q)],check=True,stdout=subprocess.DEVNULL)
    with zipfile.ZipFile(HERE/'jlcpcb/processor-stencil.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(g.iterdir()):
            if f.suffix!='.gbrjob': z.write(f,f.name)
print(f'{len(P)} openings, {area*.12:.1f} mm3 of paste at 0.12 mm')
