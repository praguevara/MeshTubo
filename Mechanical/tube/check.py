"""Export every part from Tube.scad and check fits over real tolerances.
Rigid geometry only. It says nothing about strength, sealing or print quality."""
import math,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np,trimesh
from trimesh.creation import cylinder,box
HERE=Path(__file__).parent; OUT=HERE/'print'; OUT.mkdir(exist_ok=True)
JOBS={'bracket':{'part':'bracket'},'standoff':{'part':'standoff'},'panel-holder-165x65':{'part':'panel-holder'},'panel-holder-136x110':{'part':'panel-holder','panel_l':136,'panel_w':110},'holder-18650':{'part':'holder','cell':'18650'},'holder-21700':{'part':'holder','cell':'21700'},
 'holder-pouch':{'part':'holder','cell':'pouch'},'cap-bottom':{'part':'bottom'},'cap-top-plain':{'part':'top','connector':'none'},
 'cap-top-sma':{'part':'top','connector':'sma'},'cap-top-n':{'part':'top','connector':'n'},'test-ring':{'part':'ring'}}
def export(item):
    name,d=item; f=OUT/(name+'.stl')
    r=subprocess.run(['openscad','-o',str(f),*sum((['-D',f'{k}={v}' if isinstance(v,int) else f'{k}="{v}"'] for k,v in d.items()),[]),str(HERE/'Tube.scad')],capture_output=True,text=True)
    if r.returncode or 'WARNING' in r.stderr: sys.exit(name+'\n'+r.stderr)
    return name,trimesh.load(f)
with ThreadPoolExecutor(4) as p: M=dict(p.map(export,JOBS.items()))
fails=0; CAP=16.4   # bottom cap floor below the pipe end
def ok(text,good):
    global fails; fails+=not good; print(('PASS ' if good else 'FAIL ')+text)
def hit(a,b): return trimesh.boolean.intersection([a,b],engine='manifold').volume
def at(m,x=0,y=0,z=0): m=m.copy(); m.apply_translation([x,y,z]); return m
def cyl(d,h,z=0,x=0,y=0): return at(cylinder(radius=d/2,height=h,sections=180),x,y,z+h/2)
def pipe(od,bore): return trimesh.boolean.difference([cyl(od,500),cyl(bore,512,-6)],engine='manifold')
def holes(p,z=13,d=6):
    q=cylinder(radius=d/2,height=60,sections=64,transform=trimesh.transformations.rotation_matrix(math.pi/2,[0,1,0])); q.apply_translation([0,0,z])
    return trimesh.boolean.difference([p,q],engine='manifold')
for n,m in M.items(): ok(f'{n}: closed single body, {m.volume*1.27e-3:.0f} g if solid PETG, box {"x".join(f"{v:.0f}" for v in m.extents)} mm',m.is_watertight and len(m.split())==1)

ok('control: a 33 mm pipe and a 22.5 mm cell are caught',hit(cyl(33,500),at(M['bracket'],z=20))>10 and hit(cyl(22.5,70,10.6,0,-.75),M['holder-21700'])>10)
B=at(M['bracket'],z=20); C=at(M['cap-bottom'],z=-CAP)
flip=M['cap-top-sma'].copy(); flip.apply_transform(trimesh.transformations.rotation_matrix(math.pi,[1,0,0])); T=at(flip,z=503)
for od,bore in ((32,27.2),(32,28.8),(32.3,27.5)):
    P=holes(pipe(od,bore)); v={'bracket':hit(P,B),'bottom cap':hit(P,C),'top cap':hit(P,T),**{k:hit(P,M[k]) for k in M if k.startswith('holder')}}
    ok(f'pipe {od} OD, {bore} bore clears everything',max(v.values())<.01)
ok('bracket clears bottom cap',hit(B,C)<.01)
for k in ('holder-18650','holder-21700','holder-pouch'): ok(f'{k} stands on the bottom cap without overlap',hit(M[k],C)<.01 and hit(at(M[k],z=-.3),C)>5)

z0=8+2.4; hr=13.3
for size,cr,dias,lens in (('18650',9.55,(18.2,18.6,18.9),(65,70)),('21700',10.95,(21.0,21.4,21.7),(70.2,73.5))):
    for d in dias:
        y=-(hr-1.6-cr)-(cr-d/2)+.05  # resting in the seat
        good=all(hit(cyl(d,L,z0+.2,0,y),M['holder-'+size])<.5 for L in lens)
        ok(f'{size} cell {d} mm fits, {13.6-(y+d/2):.1f} mm above it for wires in a 27.2 bore',good and 13.6-(y+d/2)>2)
pc=at(box([25,5,102]),0,.05,z0+.5+51)
ok('25 x 5 x 102 pouch fits holder and narrowest bore',hit(pc,M['holder-pouch'])<.01 and hit(pc,pipe(32,27.2))<.01)

H={'holder-18650':84.8,'holder-21700':86.8,'holder-pouch':116.8}   # board starts 10 mm above these heights
def board(z): # v1.0 outline, two plugs, programming header, and soldered pins behind the connectors
    return [at(box(s),x,y,z+c) for s,x,y,c in (([20,1.6,100],0,-2.2,50),([7.4,6.1,11.5],-5.6,1.65,5.75),([5.9,4.8,7.6],6.35,1,3.8),([2.5,11.6,17.8],8.4,1.3,34.8),
        ([4.2,2,1.7],-5.6,-4,9.2),([3.7,2,1.7],6.35,-4,6.25))]
parts=board(110)
for k,h in H.items():
    q=board(h+10); ok(f'{k}: board stands on its ledge and touches nothing else',max(hit(p,M[k]) for p in q)<.01 and hit(at(q[0],z=-.1),M[k])>.3)
ok('v1.0 board, connectors and header clear the narrowest bore',max(hit(q,pipe(32,27.2)) for q in parts)<.01)

ang=math.radians(60)
pan=box([65,165,3]); pan.apply_translation([0,2.5+82.5,2+1.5+.02])
R=np.array([[-1,0,0,0],[0,-math.cos(ang),math.sin(ang),18+170*math.cos(ang)],[0,math.sin(ang),math.cos(ang),20],[0,0,0,1]],float)
pan.apply_transform(R)
ok('panel sits in the tray and clears the pipe',hit(pan,B)<.01 and hit(pan,pipe(32.3,28))<.01)
root=32.7/2+2.8+2+4+3.5
for d in (25,32,35,40,45,50,65):
    y=-(root+d/2/math.sin(ang))-.02; q=cyl(d,300,-40,0,y); near=hit(at(q,y=.25),B)
    ok(f'round post {d} mm: seats in both V blocks, {-y-d/2-16:.0f} mm between post and pipe',hit(q,B)<.01 and near>.05)
S=M['standoff']
ok('standoff holds the pipe without overlap',hit(S,cyl(32.2,60,-10))<.01 and hit(at(S,y=.8),cyl(32,60,-10))>1)
for d in (25,32,40,50,65):
    y=-53-d/2/math.sin(math.radians(60)); gap=-y-d/2-16
    ok(f'standoff: {d} mm mast rests in the V, {gap:.0f} mm from the pipe',hit(S,cyl(d,60,-10,0,y-.02))<.01 and hit(S,cyl(d,60,-10,0,y+.5))>.5 and 36<gap<48)
for y in (-22.8,-46): ok(f'standoff: a 12 x 1 mm band passes through the slot at y = {y}',hit(S,at(box([90,1,12]),0,y,12))<.01)
sq=at(box([40,40,300]),0,-(root+17/math.tan(ang)+20.02),90)
ok('square post 40 mm rests flat across the V blocks',hit(sq,B)<.01)
for z in (9,56):
    ok(f'12 x 1 mm clamp band passes at height {z}',hit(at(box([90,1,12]),0,-(32.7/2+2.8+4),20+z),B)<.01)
r=32.7/2+2.8; band=trimesh.boolean.difference([cyl(2*r+2.4,12,20+78),cyl(2*r+.04,14,20+77)],engine='manifold')
ok('12 mm hose clamp passes round the pipe collar',hit(band,B)<.01)
for od,bore in ((32,27.2),(32,28.8),(32.3,27.5)):
    P=holes(pipe(od,bore)); pull=hit(P,at(C,z=-1)); ok(f'cap studs sit in 6 mm holes, {od} pipe, and hold when pulled. The pads stop the pipe',hit(P,C)<.01 and pull>1 and hit(P,at(C,z=.3))>10)
G=at(M['test-ring'],z=-2); ok('drill guide clears the pipe and its holes line up with the studs',hit(pipe(32,27.2),G)<.01 and hit(cylinder(radius=2.9,height=60,sections=64,transform=trimesh.transformations.translation_matrix([0,0,13])@trimesh.transformations.rotation_matrix(math.pi/2,[0,1,0])),G)<.01)
vent=math.pi/4*(5**2+4*5.5**2+3.4**2)
ok(f'bottom cap floor openings {vent:.0f} mm2 before mesh',vent>100)
for k,h in H.items():
    top=h+10+100+140+82+73; need=math.ceil((top+3)/10)*10
    ok(f'{k}: holder, 100 mm board, 140 mm gap and 155 mm antenna reach {top:.0f} mm, use a pipe of at least {need} mm',need<=(530 if 'pouch' in k else 500))
print('\nDownward faces flatter than 45 degrees, away from the bed (area mm2 / smaller side of the box around it, mm):')
for n,m in M.items():
    mask=(m.face_normals[:,2]<-.72)&(m.triangles_center[:,2]>.4)
    if not mask.any(): print(f'  {n}: none'); continue
    s=m.submesh([np.where(mask)[0]],append=True); parts=s.split(only_watertight=False)
    print(f'  {n}: '+', '.join(f'z{q.bounds[0][2]:.0f} {q.area:.0f}/{min(q.extents[:2]):.1f}' for q in sorted(parts,key=lambda q:-q.area)[:7]))
print(f'\n{"All fits pass." if not fails else str(fails)+" FAILURES"} Print and measure the ring first.')
sys.exit(bool(fails))
