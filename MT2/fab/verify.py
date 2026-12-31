"""MT2 copy of Engineering/verify.py. Read final plots independently of KiCad. Run with Python 3, sexpdata, shapely 2 and gerbonara, without -O."""
import math,collections,os,csv,sys,json,xml.etree.ElementTree as ET
import sexpdata as x,shapely as sh
from shapely import Point,box,Polygon,LineString
from pathlib import Path
from gerbonara import GerberFile,ExcellonFile
from gerbonara.utils import MM
assert __debug__
os.chdir(Path(__file__).parent)
def many(z,key):return [y for y in z if type(y)==list and str(y[0])==key]
def get(z,key):return many(z,key)[0][1:]
def net(z):return get(z,'net')[0]
def fn(ext):return next(Path('plots').glob('*.'+ext))
def read(ext):return GerberFile.open(fn(ext)).objects
def geom(pr):
 assert pr.polarity_dark
 if type(pr).__name__=='Arc':
  assert abs(pr.x1+pr.x2-2*pr.cx)<1e-6 and abs(abs(pr.x1-pr.x2)-pr.width)<1e-6 and pr.y1==pr.y2==pr.cy
  return Point(pr.cx,pr.cy).buffer(pr.width,48) # paired pin one semicircles
 if type(pr).__name__=='Circle':return Point(pr.x,pr.y).buffer(pr.r,48)
 if type(pr).__name__=='Line':return LineString([(pr.x1,pr.y1),(pr.x2,pr.y2)]).buffer(pr.width/2,24)
 return Polygon(pr.to_arc_poly().approximate_arcs(.0003).outline).buffer(0)
def shape(o):return sh.union_all([geom(pr) for pr in o.to_primitives(MM)])
def plot(ext):return sh.union_all([shape(o) for o in read(ext)])
brd=x.loads(Path('../Node.kicad_pcb').read_text(),true=None,false=None,nil=None)
expect={(p.get('ref'),p.get('pin')):n.get('name') for n in ET.parse('net.xml').findall('.//nets/net') for p in n}
assert len(many(brd,'footprint'))==49
parts={get(f,'property')[1]:f for f in many(brd,'footprint')}
ties=[parts.pop(h) for h in ('H1','H2','H3')]
# electronics must stay identical to MT1-E
old=ET.parse('../../Engineering/net.xml');new=ET.parse('net.xml')
nets=lambda t:{(p.get('ref'),p.get('pin'),n.get('name')) for n in t.findall('.//nets/net') for p in n}
assert nets(old)==nets(new)
comp=lambda t:{(c.get('ref'),c.findtext('value'),c.findtext('footprint')) for c in t.findall('.//components/comp')}
assert {c[0] for c in comp(old)^comp(new)}=={'BT1','J1'}
rows=lambda f:sorted(l for l in open(f).read().splitlines())
assert rows('../../Engineering/placements.csv')==rows('placements.csv')
print('Same nets, SMT parts and SMT positions as MT1-E. Only the BT1 and J1 footprints differ.')
cp=list(csv.DictReader(open('placements.csv')))
bom=list(csv.DictReader(open('BOM.csv')))
assert set(parts)==set(k['Reference'] for k in bom)
assert len(bom)==len(parts)
for k in bom:
 f=parts[k['Reference']]
 assert k['Footprint']==f[1] and k['Value']==many(f,'property')[1][2], k['Reference']
 assert int(k['pcs for 10'])==10*int(k['pcs per board'])
assert [r['Part'] for r in bom if r['Reference']=='R23']==['JER2512F3R120']
assert [r['Fit'] for r in bom if r['Reference']=='C30']==['DNP']
smts={k['Reference'] for k in bom if k['Fit']=='SMT'}
assert len(cp)==len(smts)==35 and {r['Ref'] for r in cp}==smts
for r in cp:
 f=parts[r['Ref']];p=get(f,'at');R=p[2] if len(p)>2 else 0
 assert abs(p[0]-float(r['PosX']))<1e-5 and abs(p[1]+float(r['PosY']))<1e-5 and (float(r['Rot'])-R)%360==0 and r['Side']=='top'
 assert r['Package']==f[1].split(':')[1] and r['Val']==many(f,'property')[1][2]
print('46 schematic references, 35 fitted SMT centroids and rotations agree in board, BOM and placement list. DNP C30 omitted.')
pads=[];expectedholes=[];pastecheck=[];pastes=[];vias=[]
for ref,f in parts.items():
 p=get(f,'at');r=math.radians(p[2] if len(p)>2 else 0)
 for t in many(f,'pad'):
  u,v=get(t,'at')[:2];X=round(p[0]+u*math.cos(r)+v*math.sin(r),6);Y=-round(p[1]+v*math.cos(r)-u*math.sin(r),6)
  drill=get(t,'drill')[0] if many(t,'drill') else 0
  if drill:expectedholes.append((X,Y,drill))
  if 'F.Paste' in get(t,'layers'):
   assert ref in smts
   pastes.append((X,Y,ref,t[1]))
  if not t[1]:continue
  key=(ref,t[1])
  assert expect[key]==net(t)
  pads.append((ref,t[1],net(t),X,Y,drill))
assert set((r,n) for r,n,*_ in pads)==set(expect)
for v in many(brd,'via'):
 X,Y=get(v,'at');vias.append((X,-Y,get(v,'drill')[0]));expectedholes.append(vias[-1])
tie=[(get(f,'at')[0],-get(f,'at')[1],get(many(f,'pad')[0],'drill')[0]) for f in ties];expectedholes+=tie
holes=[(round(pr.x,6),round(pr.y,6),round(2*pr.r,5)) for o in ExcellonFile.open(fn('drl')).objects for pr in o.to_primitives(MM)]
assert sorted(expectedholes)==sorted(holes)
edge=sh.union_all([LineString([o.p1,o.p2]) for o in read('gm1')]);outline=list(sh.get_parts(sh.polygonize([edge])))[0]
assert outline.bounds==(100,-247.5,120,-118) and abs(outline.area-(20*129.5-1-.25))<.001 and outline.length==edge.length
print('One 20 x 129.5 mm contour,',len(holes),'drills including',len(vias),'vias. Every tool diameter and center checked.')
mask=plot('gts');back=plot('gbs');ink=plot('gto')
apertures=[shape(o) for o in read('gtp')];paste=sh.union_all(apertures)
print('Paste',len(apertures),len(pastes),'mask web',round(min(i.distance(j) for idx,i in enumerate(sh.get_parts(mask)) for j in sh.get_parts(mask)[idx+1:]),5),'mm. Minimum ink to mask',round(mask.distance(ink),4),'mm.')
viasurface=sh.union_all([Point(a,b).buffer(d/2,48) for a,b,d in vias])
print('Via drill clearance to paste',round(viasurface.distance(paste),4),'mm, to exposed mask openings',round(viasurface.distance(mask.union(back)),4),'mm. Ink to drill',round(ink.distance(viasurface),4),'mm.')
assert len(pastes)==len(apertures)==len(sh.get_parts(paste))
assert mask.buffer(.002).covers(paste) and viasurface.disjoint(mask.union(back)) and viasurface.disjoint(paste) and ink.disjoint(mask)
for X,Y,ref,n in pastes:
 a,=[v for v in apertures if v.covers(Point(X,Y))]
 assert abs(a.centroid.x-X)<.001 and abs(a.centroid.y-Y)<.001
 w=round(a.bounds[2]-a.bounds[0],4);h=round(a.bounds[3]-a.bounds[1],4)
 if ref=='U3':assert (w,h)==(.8 if n=='1' else .7,.25)
 if ref=='U1':assert (w,h)==((.5,.2) if n else (.85,1.38))
 if ref=='A1' and n in ['37','38','39','40']:assert (w,h)==(.95,.95)
 pastecheck.append([ref,n,X,Y,w,h,round(a.area/(a.length*.1),3)])
print('Minimum 100um stencil area ratio',min(r[-1] for r in pastecheck))
for ref,n,_,xx,yy,_ in pads:
 assert mask.covers(Point(xx,yy))
 if ref=='C30':assert not paste.covers(Point(xx,yy))
 if ref=='U3':
  m,=[z for z in sh.get_parts(mask) if z.covers(Point(xx,yy))]
  w,h=round(m.bounds[2]-m.bounds[0],4),round(m.bounds[3]-m.bounds[1],4)
  assert (w,h)==((.8,.25) if n=='1' else (.7,.25) if int(n)<4 else (.8,.35))
drills=sh.union_all([Point(a,b).buffer(d/2,48) for a,b,d in holes])
cu=[plot(ext).difference(drills) for ext in ['gtl','gbl']]
assert all(z.intersection(sh.box(100,-210.5,106.3,-190.5)).area<1e-7 for z in cu)
print('BLE keepout clear in both plots. Copper to board edge',min(round(z.distance(outline.boundary),4) for z in cu),'mm.')
holes=[h for h in holes if h not in tie]
islands=[list(sh.get_parts(z)) for z in cu]
parent={}
def root(a):
 if a not in parent:return a
 return root(parent[a])
def probe(side,a,b):
 v,=[j for j,o in enumerate(islands[side]) if o.covers(Point(a,b))]
 return (side,v)
for a,b,d in holes:
 u=root(probe(0,a+d/2+.037,b));v=root(probe(1,a+d/2+.037,b))
 if u!=v:parent[v]=u
seen={};inverse={}
for ref,n,signal,xx,yy,d in pads:
 idx=root(probe(0,xx+(d/2+.04 if d else 0),yy))
 assert seen.setdefault(signal,idx)==idx,('open',ref,n,signal)
 assert inverse.setdefault(idx,signal)==signal,('short',ref,n,signal,inverse[idx])
for a,b,d in holes:assert root(probe(0,a+d/2+.037,b)) in inverse
print('After drill subtraction and plated barrel joins,',len(pads),'physical lands,',len(expect),'logical pins and',len(seen),'nets including NC.',sum(not n.startswith('unconnected-') for n in seen),'functional nets. No opens, shorts or detached vias found.')
print('All',len(sh.get_parts(paste)),'paste openings match. No paste on C30 or test points.')
print('PASS plot and topology checks. Lot dimensions, CAM edits, yields, RF, thermal behavior and actual assembly remain unmeasured.')
