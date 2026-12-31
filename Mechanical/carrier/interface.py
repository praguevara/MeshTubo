"""Generate the interface certificate for the actual KiCad design. First argument is path to the PCB."""
import sexpdata as x
from pathlib import Path
import numpy as np
import sys,json,csv,trimesh as tr
get=lambda p,t:[z for z in p if type(z)==list and str(z[0])==t]
one=lambda p,t:next(iter(get(p,t)),[None,None])
pcb=Path(sys.argv[1])if len(sys.argv)>1 else Path('../../design/Node.kicad_pcb')
board=x.loads(pcb.read_text(),true=None,false=None,nil=None)
vertices=set()
for seg in get(board,'gr_line'):
 if one(seg,'layer')[1]=='Edge.Cuts':
  for k in ('start','end'):
   u,v=one(seg,k)[1:3]
   vertices.add((v-30,u-110))
assert vertices=={(20,-9),(21,-10),(213,-10),(214,-9),(214,9),(213,10),(21,10),(20,9)}
top=tr.load('meshes/top.stl')
leads=[tr.load('meshes/'+name+'.stl') for name in ('w2','w3')]
pins={};service=[];lands=[];boxes=[];extras=set()
for f in get(board,'footprint'):
 ref=next(q[2] for q in get(f,'property')if q[1]=='Reference')
 u,v,angle=(one(f,'at')[1:]+[0])[:3]
 angle=np.deg2rad(angle)
 for p in get(f,'pad'):
  key=ref+'.'+str(p[1]);a,b,phi=(one(p,'at')[1:]+[0])[:3]
  y=u-110+a*np.cos(angle)+b*np.sin(angle);X=v-30+b*np.cos(angle)-a*np.sin(angle)
  dy,dx=one(p,'size')[1:3]
  assert phi%90==0
  if ref=='D1':
   assert (dy,dx)==(2.5,1.7)
   assert one(p,'net')[1]=={'1':'PV','2':'PANEL'}[p[1]]
   extras.add(key)
  if ref=='C30':
   assert 'dnp' in map(str,one(f,'attr'))
   assert 'F.Paste' not in one(p,'layers')
   extras.add(key)
  if phi%180:dx,dy=dy,dx
  n=one(p,'net')[1]
  if one(p,'drill')[1]:
   pins[key]=dict(x=round(X,5),y=round(y,5),dr=one(p,'drill')[1],net=n)
  else:
   if ref=='J2'or ref.startswith('TP'):
    service.append([key,n,X,y,min(dx,dy)])
   else:
    # Block over each exposed land. This is separate from the coarser component envelopes.
    part=tr.creation.box([dx,dy,2.4]).apply_translation([X,y,-5.8])
    boxes.append((key,part))
    gap=part.bounds[0,0]-top.bounds[1,0]
    assert gap>.4,(key,gap)
    for lead in leads:
     if (lead.bounds[1]>=part.bounds[0]).all() and (lead.bounds[0]<=part.bounds[1]).all():
      assert tr.boolean.intersection([part,lead],engine='manifold').volume<1e-5,key
    lands.append((round(float(gap),4),key))
assert extras=={'D1.1','D1.2','C30.1','C30.2'}
print('D1 2.50 × 1.70 + polarity and C30 DNP / no paste confirmed.')
assert len(pins)==6 and pins['BT1.1']['net']=='RAW_P' and pins['BT1.2']['net']=='CELL_N'
assert pins['TH1.1']['net']=='TS' and pins['TH1.2']['net']=='GND'
assert pins['J1.1']['net']=='PANEL' and pins['J1.2']['net']=='GND'
assert len(service)>=11
with open('fixture.csv','w') as f:
 w=csv.writer(f);w.writerow(['ref','net','axis_mm','transverse_mm','min_face_mm'])
 for name,net,u,v,d in sorted(service):
  assert d>=1.2
  poke=tr.creation.cylinder(radius=.5,height=24).apply_translation([u,v,5])
  for key,part in boxes:
   assert np.any(poke.bounds[0]>part.bounds[1]) or np.any(poke.bounds[1]<part.bounds[0]),(key,name)
  w.writerow([name,net,round(u,5),round(v,5),round(d,5)])
Path('placements.json').write_text(json.dumps(pins,indent=2,sort_keys=True)+'\n')
print('Edge.Cuts 20×194 incl four 1 mm chamfers. Six drilled pads checked for net assignment.')
print('SMD land boxes',len(lands),'nearest to tower',min(lands),'mm. TH1 lead collisions 0.')
print('Pogo locations',len(service),'Ø1 straight probes clear other SMD land boxes. Confirm housing clearance physically.')
