"""Reads the finished plots without KiCad and compares them with the schematic netlist."""
import math, xml.etree.ElementTree as ET, sexpdata as x, shapely as sh
from pathlib import Path
from shapely import Point, Polygon, LineString
from gerbonara import GerberFile, ExcellonFile
from gerbonara.utils import MM
D=Path(__file__).parent
many=lambda z,k:[y for y in z if type(y)==list and str(y[0])==k]
get=lambda z,k:many(z,k)[0][1:]
fn=lambda e:next((D/'checks/plots').glob('*.'+e))
def geom(p):
    assert p.polarity_dark; n=type(p).__name__
    if n=='Circle': return Point(p.x,p.y).buffer(p.r,48)
    if n=='Line': return LineString([(p.x1,p.y1),(p.x2,p.y2)]).buffer(p.width/2,24)
    if n=='Arc':
        a,b=math.atan2(p.y1-p.cy,p.x1-p.cx),math.atan2(p.y2-p.cy,p.x2-p.cx); r=math.hypot(p.x1-p.cx,p.y1-p.cy)
        if p.clockwise: a,b=b,a
        if b<=a+1e-9: b+=2*math.pi
        return LineString([(p.cx+r*math.cos(a+(b-a)*i/48),p.cy+r*math.sin(a+(b-a)*i/48)) for i in range(49)]).buffer(p.width/2,24)
    return Polygon(p.to_arc_poly().approximate_arcs(.0003).outline).buffer(0)
shapes=lambda e:[sh.union_all([geom(p) for p in o.to_primitives(MM)]) for o in GerberFile.open(fn(e)).objects]
brd=x.loads((D/'MeshTubo.kicad_pcb').read_text(),true=None,false=None,nil=None)
expect={(p.get('ref'),p.get('pin')):n.get('name').replace('/','\0',1).replace('/','{slash}').replace('\0','/') if n.get('name')[0]=='/' else n.get('name').replace('/','{slash}') for n in ET.parse(D/'checks/net.xml').findall('.//nets/net') for p in n}
pads=[]; holes=[]; ties=[]; paste=0
for f in many(brd,'footprint'):
    ref=[p[2] for p in many(f,'property') if p[1]=='Reference'][0]; a=get(f,'at'); r=math.radians(a[2] if len(a)>2 else 0)
    for t in many(f,'pad'):
        u,v=get(t,'at')[:2]; X,Y=a[0]+u*math.cos(r)+v*math.sin(r),-(a[1]+v*math.cos(r)-u*math.sin(r)); d=get(t,'drill')[0] if many(t,'drill') else 0
        paste+='F.Paste' in get(t,'layers')
        if ref[0]=='H': ties.append((X,Y,d)); continue
        if d: holes.append((X,Y,d))
        if not t[1] or t[1]=='MP': continue
        assert many(t,'net') and get(t,'net')[-1]==expect[ref,t[1]],(ref,t[1]); pads.append((ref,t[1],expect[ref,t[1]],X,Y,d))
assert {p[:2] for p in pads}==set(expect)
vias=[(get(v,'at')[0],-get(v,'at')[1],get(v,'drill')[0]) for v in many(brd,'via')]; holes+=vias
R=lambda q:sorted((round(a,3),round(b,3),round(c,3)) for a,b,c in q)
drl=[(p.x,p.y,2*p.r) for o in ExcellonFile.open(fn('drl')).objects for p in o.to_primitives(MM)]; assert R(drl)==R(holes+ties)
edge=list(sh.get_parts(sh.polygonize([sh.union_all([LineString([o.p1,o.p2]) for o in GerberFile.open(fn('gm1')).objects])]))); assert len(edge)==1 and edge[0].bounds==(100,-200,120,-100)
print('One 20 x 100 mm outline.',len(drl),'holes match, of which',len(vias),'vias.')
mask,back,ink=(sh.union_all(shapes(e)) for e in('gts','gbs','gto')); pp=shapes('gtp'); pu=sh.union_all(pp)
vs=sh.union_all([Point(a,b).buffer(d/2,48) for a,b,d in vias])
assert len(pp)==paste and mask.buffer(.002).covers(pu) and vs.disjoint(mask.union(back)); assert vs.disjoint(pu)
print(paste,'paste openings. Via holes to solder openings',round(vs.distance(mask.union(back)),3),'mm. Narrowest mask web',round(min(a.distance(b) for i,a in enumerate(sh.get_parts(mask)) for b in sh.get_parts(mask)[i+1:]),3),'mm. Ink to solder openings',round(ink.distance(mask),3),'mm.')
print('Smallest paste area ratio with a 0.10 mm stencil',round(min(p.area/(p.length*.1) for p in pp),2),'(want 0.66 or more)')
drill=sh.union_all([Point(a,b).buffer(d/2,48) for a,b,d in drl]); cu=[sh.union_all(shapes(e)).difference(drill) for e in('gtl','gbl')]
assert all(z.intersection(sh.box(100,-163,106.3,-143)).area<1e-7 for z in cu); print('Bluetooth area is free of copper. Copper to board edge',round(min(z.distance(edge[0].boundary) for z in cu),3),'mm.')
isl=[list(sh.get_parts(z)) for z in cu]; par={}
def root(a):
    while a in par: a=par[a]
    return a
def at(s,a,b): return root((s,next(i for i,o in enumerate(isl[s]) if o.covers(Point(a,b)))))
for a,b,d in holes:
    u,v=at(0,a+d/2+.04,b),at(1,a+d/2+.04,b)
    if u!=v: par[v]=u
net={}; inv={}
for ref,n,s,a,b,d in pads:
    i=at(0,a+(d/2+.04 if d else 0),b); assert net.setdefault(s,i)==i,('OPEN',ref,n,s); assert inv.setdefault(i,s)==s,('SHORT',ref,n,s,inv[i])
print('PASS:',len(pads),'pads and',sum('unconnected' not in s for s in net),'nets. No opens or shorts in the plots.')
