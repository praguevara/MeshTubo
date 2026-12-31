"""Ebyte fit and copper screening. Run in Mechanical/ with filled zones, not a Gerber decoder."""
import sexpdata as x, csv, sys, shapely as sh, itertools as it, math
from collections import defaultdict
from pathlib import Path
get=lambda p,t:[z for z in p if type(z)==list and str(z[0])==t]
one=lambda p,t:next(iter(get(p,t)),[None,None])
v=lambda p,t:one(p,t)[1]
pcb=Path(sys.argv[1])if len(sys.argv)>1 else Path('../design/Node.kicad_pcb')
board=x.loads(pcb.read_text(),true=None,false=None,nil=None)
name={'A1':'E73-2G4M54LP(15)','A2':'E80-900M2212S','RN1':'4x100R 1%'}
functions={'A1':'P1.09 P1.10 P1.11 P1.12 P1.13 P1.14 P1.04 P1.02 VDD GND SWCLK SWDIO P1.03 P1.06 P1.05 P1.07 P1.08 P2.00 nRESET P2.01 P2.02 P2.03 P2.06 P2.08 P2.10 P0.01 P2.04 P2.05 P0.00 GND GND P0.02 P0.04 P0.03 P2.09 P2.07 GND GND GND GND'.split(),'A2':'GND DIO5 MISO MOSI SCK NSS BUSY GND DIO6 - GND ANT_L GND GND ANT_H GND - DIO11 GND DIO10 nRESET DIO9 DIO8 DIO7 VCC GND GND'.split(),'RN1':'1 2 3 4 5 6 7 8'.split()}
target={'A1':('MISO_RX MOSI_TX SCK_TX NSS_TX BUSY INT_N CELL_ADC SDA V3V3 GND SWCLK SWDIO SCL RX TX IRQ RF_RST NC RESET PERMIT '+'NC '*9+'GND GND '+'NC '*5+'GND GND GND GND').split(),'A2':'GND NC MISO MOSI SCK NSS BUSY GND NC - GND NC GND GND NC GND - NC GND NC RF_RST NC IRQ NC V3V3 GND GND'.split(),'RN1':'MISO MOSI SCK NSS NSS_TX SCK_TX MOSI_TX MISO_RX'.split()}
positions={'A1':(109.65,200.5),'A2':(110,229.5),'RN1':(108.85,208.08)}
rows=[];pads=defaultdict(list)
fo=defaultdict(list);bk=defaultdict(list)
layers={'F.Cu':fo,'B.Cu':bk}
for f in get(board,'footprint'):
 pr={a[1]:a[2] for a in get(f,'property')}
 ref=pr['Reference']
 u,t,angle=(one(f,'at')[1:]+[0])[:3];angle=math.radians(angle)
 if ref in name:
  assert (u,t)==positions[ref] and angle==0 and pr['Value']==name[ref],(ref,u,t,pr['Value'])
 for p in get(f,'pad'):
  a,b,phi=(one(p,'at')[1:]+[0])[:3]
  y=t+b*math.cos(angle)-a*math.sin(angle);X=u+a*math.cos(angle)+b*math.sin(angle)
  dx,dy=one(p,'size')[1:3]
  if phi%180:dx,dy=dy,dx
  n=v(p,'net')
  if y>180:
   assert phi%90==0 and v(f,'layer')=='F.Cu'
   fo[n].append(sh.box(X-dx/2,y-dy/2,X+dx/2,y+dy/2))
  if ref not in name:continue
  i=int(p[1]);n='NC' if n and n.startswith('unconnected-') else n
  assert n==target[ref][i-1],(ref,i,n)
  pads[ref].append((i,a,b,dx,dy))
  rows.append([ref,i,functions[ref][i-1],n,a,b,dx,dy,v(p,'solder_paste_margin') or 0])
for ref in name:
 assert set(z[0] for z in pads[ref])=={i+1 for i,t in enumerate(target[ref]) if t!='-'}
with open('RF-pin-map.csv','w') as f:
 w=csv.writer(f);w.writerow('part pin signal net dx dy width height local_paste_delta'.split());w.writerows(sorted(rows))
p={i:(a,b,dx,dy)for i,a,b,dx,dy in pads['A2']}
for side in [-1,1]:
 for j in range(9):
  idx=j+1 if side<0 else 26-j
  assert math.dist((side*8,-11+j*1.27,1.8,.8),p[idx])<.001
 for j in range(3):
  idx=13-j if side<0 else 14+j
  assert math.dist((side*8,11.6-j*1.27,1.8,.8),p[idx])<.001
assert {(a,b,w,h)for i,a,b,w,h in pads['A2'] if i==27}=={(a,b,.8,.8)for a,b in it.product([-1.4,.1,1.6],[-6.8,-5.3,-3.8])}
p={i:(a,b,w,h)for i,a,b,w,h in pads['A1']}
for j,q in enumerate([-2.55,-1.25,-.15,.95,2.05,3.15,4.25,5.35,6.45,7.75]):
 for i,b in [(1+j,5.15),(28-j,-5.15)]:assert math.dist((q,b,1 if j in (0,9) else .6,1),p[i])<.001
for j,q in enumerate([3.85,2.75,1.65,.55,-.55,-1.65,-2.75,-3.85]):
 for i,a in [(11+j,7.75),(36-j,-2.55)]:assert math.dist((a,q,1,.6),p[i])<.001
print('A1 E73 perimeter 36/36. A2 24 castellations and 9 GND27 lands. RN1 mapping as expected.')
for i in [37,38,39,40]:
 delta=next(row[-1] for row in rows if row[0]=='A1' and row[1]==i)
 assert delta==-.125 and p[i][-1]==p[i][-2]==1.2
 print('A1 central GND',i,p[i],'paste square',p[i][-1]+2*delta)

spi={'SCK','MISO','MOSI','NSS','MISO_RX','MOSI_TX','SCK_TX','NSS_TX'}
strip=sh.box(100,190.5,106.3,210.5)
core=sh.box(103.11,216.5,116.89,242.5)
broad=sh.box(102.9,216.5,117.1,242.5)
spitr=[]
assert not get(board,'arc')
for seg in get(board,'segment'):
 l=sh.LineString([one(seg,t)[1:3] for t in ('start','end')]);n=v(seg,'net');z=v(seg,'layer')
 if l.bounds[3]<180:continue
 layers[z][n].append(l.buffer(v(seg,'width')/2))
 if n in spi:spitr.append((n,l,z))
for via in get(board,'via'):
 n=v(via,'net')
 a,b=one(via,'at')[1:3]
 if b<180:continue
 for m in layers.values():m[n].append(sh.Point(a,b).buffer(v(via,'size')/2))
for zone in get(board,'zone'):
 for poly in get(zone,'filled_polygon'):
  z=v(poly,'layer')
  layers[z][v(zone,'net')].append(sh.Polygon([q[1:3] for q in get(one(poly,'pts'),'xy')]).buffer(0))
for m in layers.values():
 for k in m:m[k]=sh.union_all(m[k])
area=sum(q.intersection(strip).area for m in layers.values()for q in m.values())
print('BLE 6.3 × 20 mm both layers copper mm²',area)
assert area<1e-7
for label,box in [('A2 core',core),('A2 inter-land',broad)]:
 area=sum(q.intersection(box).area for n,q in fo.items()if n!='GND')
 pct=fo['GND'].intersection(box).area/box.area*100
 print(label,'front non-ground mm²',area,'GND %',round(pct,4))
 assert area<1e-7 and pct>99.0
tot=gnd=same=other=under=0
for n,l,z in spitr:
 m=fo if z=='B.Cu' else bk
 tot+=l.length;gnd+=l.intersection(m['GND']).length
 if n in m:same+=l.intersection(m[n]).length
 other+=sum(l.intersection(q).length for k,q in m.items() if k not in ('GND',n))
 if z=='B.Cu':under+=l.intersection(broad).length
print('SPI XY mm',round(tot,3),'opposing GND %',round(100*gnd/tot,3),'same net %',round(100*same/tot,3),'other net %',round(100*other/tot,3))
print('SPI bottom beneath A2 inter-land region mm',round(under,3))
print('Pre-drill polygon screen with rectangular pad bounds. No field or transmission simulation.')
# Optional cross-check of rectangular flashes in the accompanying KiCad export.
import re
gtp=pcb.parent.parent/'Engineering/plots/Node-F_Paste.gtp'
if gtp.is_file():
 defs={};actual=defaultdict(list);ref=None
 for line in gtp.read_text().splitlines():
  mo=re.fullmatch(r'%ADD(\d+)R,([\d.]+)X([\d.]+)\*%',line)
  if mo:defs[mo[1]]=(float(mo[2]),float(mo[3]))
  if re.fullmatch(r'D\d+\*',line):ap=line[1:-1]
  if line.startswith('%TO.C,'):ref=line[6:-2]
  if line=='%TD*%':ref=None
  hit=re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*',line)
  if hit and ref in ['A1','A2','D1','C30']:
   actual[ref].append((int(hit[1])/1e6,-int(hit[2])/1e6,*defs[ap]))
 assert len(actual['C30'])==0 and [p[2:] for p in actual['D1']]==[(2.5,1.7)]*2
 for ref in ('A1','A2'):
  u,t=positions[ref]
  expected=[(u+a,t+b,w+2*m,h+2*m) for part,i,signal,net,a,b,w,h,m in rows if part==ref]
  assert len(expected)==len(actual[ref]),(ref,len(expected),len(actual[ref]))
  assert all(min(math.dist(ideal,seen)for seen in actual[ref])<1e-5 for ideal in expected)
 print('Paste Gerber checked against 40 A1 and 33 A2 apertures. D1 at 2.5 × 1.7. No C30 flashes.')
else:print('No associated paste Gerber found. Source only.')
