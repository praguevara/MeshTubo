"""Extract signal geometry, reference-plane gaps and parallel runs. Raster 0.05 mm."""
import pcbnew,numpy as np,json,math
B=str(__import__('pathlib').Path(__file__).resolve().parents[2]/'board/MeshTubo.kicad_pcb')
b=pcbnew.LoadBoard(B);mm=pcbnew.ToMM
P=0.05;NX,NY=400,2000   # board 100..120, 100..200
from PIL import Image,ImageDraw
S=[pcbnew.F_Cu,pcbnew.B_Cu]
def raster(layer,net):
    im=Image.new('1',(NX,NY));d=ImageDraw.Draw(im)
    ps=pcbnew.SHAPE_POLY_SET()
    for z in b.Zones():
        if z.GetIsRuleArea() or z.GetNetname()!=net or not z.IsOnLayer(layer): continue
        ps.Append(z.GetFilledPolysList(layer))
    for t in b.GetTracks():
        if t.GetNetname()==net and t.IsOnLayer(layer): t.TransformShapeToPolygon(ps,layer,0,5000,pcbnew.ERROR_INSIDE)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname()==net and p.IsOnLayer(layer): p.TransformShapeToPolygon(ps,layer,0,5000,pcbnew.ERROR_INSIDE)
    ps.Simplify()
    q=lambda l:[((mm(l.CPoint(i).x)-100)/P,(mm(l.CPoint(i).y)-100)/P) for i in range(l.PointCount())]
    for i in range(ps.OutlineCount()):
        d.polygon(q(ps.Outline(i)),fill=1)
        for h in range(ps.HoleCount(i)): d.polygon(q(ps.Hole(i,h)),fill=0)
    return np.array(im)
G={l:raster(l,'GND') for l in S}
json.dump([(round(mm(t.GetPosition().x)-100,2),round(mm(t.GetPosition().y)-100,2)) for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND'],open('vias.json','w'))
np.savez_compressed('gnd.npz',F=G[pcbnew.F_Cu],B=G[pcbnew.B_Cu])
nets=['/SCK','/MOSI','/MISO','/NSS','/BUSY','/IRQ','/RF_RESET','/UART_TX','/UART_RX','/SWCLK','/I2C_SCL','/I2C_SDA','/VBAT_SENSE','/STAT1','/STAT2','/TS','/ISET','+3V3']
out={}
segs={}
for n in nets:
    L={0:0,1:0};v=0;gap=0;run=[];worst=0;
    segs[n]=[]
    for t in b.GetTracks():
        if t.GetNetname()!=n: continue
        if t.GetClass()=='PCB_VIA': v+=1;continue
        k=S.index(t.GetLayer());s,e=t.GetStart(),t.GetEnd()
        a=np.array([mm(s.x),mm(s.y)]);c=np.array([mm(e.x),mm(e.y)]);ln=np.hypot(*(c-a));L[k]+=ln
        segs[n].append((k,a,c,mm(t.GetWidth())))
        m=max(2,int(ln/0.05));opp=G[S[1-k]]
        hits=[]
        for u in np.linspace(0,1,m):
            p=a+(c-a)*u;ix,iy=int((p[0]-100)/P),int((p[1]-100)/P)
            ok=0<=ix<NX and 0<=iy<NY and opp[iy,ix];hits.append(not ok)
        g=sum(hits)*ln/m;gap+=g
        r=0
        for i,h in enumerate(hits+[False]):
            if h: r+=1
            elif r:
                p=a+(c-a)*((i-r/2)/m);
                if r*ln/m>0.3: run.append((round(r*ln/m,2),'FB'[k],round(p[0],1),round(p[1],1)))
                r=0
    out[n]=dict(F=round(L[0],1),B=round(L[1],1),total=round(L[0]+L[1],1),vias=v,no_plane_opposite=round(gap,1),gaps=sorted(run,reverse=True)[:6])
for n in nets: print(n,out[n])
# parallel runs: same layer, centre spacing <1.5 mm
print('\nparallel runs (same layer, centre distance <1.5 mm): aggressor length seen by victim')
def near(n1,n2):
    tot={}
    for k,a,c,w in segs[n1]:
        ln=np.hypot(*(c-a));m=max(1,int(ln/0.1))
        for u in (np.arange(m)+.5)/m:
            p=a+(c-a)*u;best=9
            for k2,a2,c2,w2 in segs[n2]:
                if k2!=k: continue
                d=c2-a2;t=np.clip(np.dot(p-a2,d)/max(np.dot(d,d),1e-9),0,1);best=min(best,np.hypot(*(p-a2-d*t)))
            if best<1.5: tot.setdefault(round(best*2)/2,0);tot[round(best*2)/2]+=ln/m
    return tot
par={}
for i,n1 in enumerate(nets):
    for n2 in nets[i+1:]:
        t=near(n1,n2)
        if sum(t.values())>3: par[n1+' '+n2]={str(k):round(v,1) for k,v in t.items()};print(n1,n2,par[n1+' '+n2])
json.dump(dict(nets=out,parallel=par),open('geom.json','w'),indent=1)
