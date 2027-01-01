# Export real copper (zones+tracks+pads+vias) of both layers as polygons.
import pcbnew,json
from pathlib import Path
b=pcbnew.LoadBoard(str(Path(__file__).resolve().parents[2]/'board/MeshTubo.kicad_pcb')); mm=pcbnew.ToMM; out={}
for name,l in (('F',pcbnew.F_Cu),('B',pcbnew.B_Cu)):
    s=pcbnew.SHAPE_POLY_SET()
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(l): s.BooleanAdd(z.GetFilledPolysList(l))
    for t in b.GetTracks():
        if t.IsOnLayer(l):
            q=pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(q,l,0,5000,pcbnew.ERROR_INSIDE); s.BooleanAdd(q)
    for p in b.GetPads():
        if p.IsOnLayer(l):
            q=pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(q,l,0,5000,pcbnew.ERROR_INSIDE); s.BooleanAdd(q)
    s.Fracture()
    out[name]=[[(round(mm(o.CPoint(i).x),3),round(mm(o.CPoint(i).y),3)) for i in range(o.PointCount())] for o in (s.Outline(k) for k in range(s.OutlineCount()))]
out['vias']=[(mm(t.GetPosition().x),mm(t.GetPosition().y),t.GetNetname()) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
json.dump(out,open(Path(__file__).parent/'results/copper.json','w')); print({k:len(v) for k,v in out.items()})
