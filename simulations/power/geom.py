"""Rasterise the real copper of the board into per-net label grids (F.Cu, B.Cu)."""
import pcbnew, numpy as np, sys
from PIL import Image, ImageDraw
BRD=str(__import__('pathlib').Path(__file__).resolve().parents[2]/'board/MeshTubo.kicad_pcb')
H=0.05; X0=100.0; Y0=100.0; NX=int(20/H); NY=int(100/H); mm=1e6; SS=2
def build():
    b=pcbnew.LoadBoard(BRD); lay=[pcbnew.F_Cu,pcbnew.B_Cu]
    nets={}; grid=np.zeros((2,NY,NX),np.int16); clash=0
    ims={}
    def im(net,l):
        k=(net,l)
        if k not in ims:
            i=Image.new('1',(NX*SS,NY*SS)); ims[k]=(i,ImageDraw.Draw(i))
        return ims[k][1]
    def poly(net,l,ps):
        for i in range(ps.OutlineCount()):
            o=ps.Outline(i); pts=[((o.CPoint(j).x/mm-X0)/H*SS-.5,(o.CPoint(j).y/mm-Y0)/H*SS-.5) for j in range(o.PointCount())]
            im(net,l).polygon(pts,fill=1,outline=None) if len(pts)>2 else None
            assert ps.HoleCount(i)==0
    vias=[];pads=[]
    for z in b.Zones():
        if z.GetIsRuleArea(): continue
        for l,L in enumerate(lay):
            if z.IsOnLayer(L): poly(z.GetNetname(),l,z.GetFilledPolysList(L))
    def shape(it,net,l,L):
        ps=pcbnew.SHAPE_POLY_SET(); it.TransformShapeToPolygon(ps,L,0,2000,pcbnew.ERROR_INSIDE); ps.Fracture(); poly(net,l,ps)
    for t in b.GetTracks():
        isv=t.Type()==pcbnew.PCB_VIA_T
        for l,L in enumerate(lay):
            if isv or t.GetLayer()==L: shape(t,t.GetNetname(),l,L)
        if isv: vias.append((t.GetNetname(),t.GetPosition().x/mm,t.GetPosition().y/mm,t.GetDrill()/mm))
    for f in b.GetFootprints():
        for p in f.Pads():
            n=p.GetNetname() or 'NC_%s_%s'%(f.GetReference(),p.GetNumber())
            for l,L in enumerate(lay):
                if p.IsOnLayer(L) and p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH: shape(p,n,l,L)
            d=p.GetDrillSizeX()/mm
            if d>0 and p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH: vias.append((n,p.GetPosition().x/mm,p.GetPosition().y/mm,d))
            pads.append((f.GetReference(),p.GetNumber(),n,p.GetPosition().x/mm,p.GetPosition().y/mm,p.GetBoundingBox().GetWidth()/mm,p.GetBoundingBox().GetHeight()/mm))
    for (n,l),(i,_) in sorted(ims.items()):
        nid=nets.setdefault(n,len(nets)+1)
        a=np.asarray(i,dtype=np.uint8).reshape(NY,SS,NX,SS).sum((1,3))>=SS*SS/2
        clash+=int((grid[l][a]>0).sum()); grid[l][a]=nid
    # board outline mask (holes)
    mask=np.ones((NY,NX),bool); yy,xx=np.mgrid[0:NY,0:NX]; xx=(xx+.5)*H+X0; yy=(yy+.5)*H+Y0
    for cx,cy,d in [(110.75,102.7,3.2),(103,197.9,2.2),(117,197.9,2.2)]: mask[(xx-cx)**2+(yy-cy)**2<(d/2)**2]=0
    grid[:,~mask]=0
    return dict(grid=grid,nets=nets,vias=vias,pads=pads,mask=mask,clash=clash)
if __name__=='__main__':
    import pickle
    g=build(); pickle.dump(g,open('results/geom.pkl','wb')); print('nets',len(g['nets']),'clash px',g['clash'],'copper mm2 F/B',[(g['grid'][l]>0).sum()*H*H for l in (0,1)])
    G=g['nets']['GND']; print('GND',[(g['grid'][l]==G).sum()*H*H for l in (0,1)])
