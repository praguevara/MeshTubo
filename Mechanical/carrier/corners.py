"""Location sensitivity for the taped TH1 and both extended leads.
Run in carrier/. Length includes 1.6 mm board, 1.15 mm tail and 2 mm forming.
Each radial envelope includes the local sleeve. This checks geometric spacing,
not adhesion, sensor performance or actual spring deflection.
"""
from pathlib import Path
import sys
import trimesh as tr
import numpy as np
from scipy.spatial import cKDTree
mesh=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'meshes'/'top.stl'
top=tr.load(mesh)
assert top.is_volume
C=2.825
def ax(r,y,z,x):
 return tr.creation.cylinder(radius=r,height=5.0,sections=96).apply_transform(tr.transformations.rotation_matrix(np.pi/2,[0,1,0])).apply_translation([x,y,z])
def v(a):return tr.boolean.intersection([a,top],engine='manifold').volume

def wrapped(dia,dy,theta,x=59.025,t=.08):
 rad=dia/2
 ang=theta*np.pi/180
 y=dy+np.cos(ang)*(rad+1);z=C+np.sin(ang)*(rad+1)
 l=tr.convex.convex_hull(np.vstack([ax(rad+t,dy,C,x).vertices,ax(1+t,y,z,x).vertices]))
 s=tr.convex.convex_hull(np.vstack([l.vertices,l.vertices+[0,0,20]]))
 return v(l),v(s),np.linalg.norm(l.vertices[:,1:],axis=1).max()

def lead(dia,dy,theta,sign,bend=7.5):
 ang=theta*np.pi/180
 p=np.array([91.9,dy,C])+np.array([0,np.cos(ang),np.sin(ang)])*(dia/2+1)+sign*np.array([0,-np.sin(ang),np.cos(ang)])*.8
 Y=6.5-sign*1.5
 arc=np.linspace(0,np.pi/2,80)
 dx=102.5-bend-p[0]
 f=np.linspace(0,dx,30,endpoint=False)
 s=np.r_[f,dx+bend*arc]
 y=p[1]+(Y-p[1])*(1-np.cos(np.pi*s/s[-1]))*.5
 x,z=np.r_[p[0]+f,102.5-bend+bend*np.sin(arc)],np.r_[np.full(len(f),p[2]),p[2]+bend*(np.cos(arc)-1)]
 xx=np.linspace(61.525,91.9,321,endpoint=False)
 t=np.clip((xx-61.525)/3.475,0,1)
 h=.55+.125*(1-np.cos(np.pi*t))
 left=p+np.stack([xx-p[0],-sign*np.sin(ang)*(h-.8),sign*np.cos(ang)*(h-.8)],axis=1)
 return np.vstack([left,np.stack([x,y,z],axis=1),[102.5,Y,-7]])


tower=top
def wire_screen(dia,dy,theta):
 arcs=[lead(dia,dy,theta,sign) for sign in (-1,1)]
 radius=[np.where(np.abs(a[:,0]-c)<=4,.75,.405) for a,c in zip(arcs,(84.5,69.25))]
 hmin=min(np.min(tr.proximity.closest_point(tower,a)[1]-r)for a,r in zip(arcs,radius))
 sep=min(np.min(cKDTree(arcs[0][radius[0]==r]).query(arcs[1])[0]-r-radius[1]) for r in (.405,.75))
 lmax=max(np.linalg.norm(np.diff(z,axis=0),axis=1).sum() for z in arcs)
 R=max(np.max(np.linalg.norm(a[:,1:],axis=1)+r)for a,r in zip(arcs,radius))
 return hmin,sep,65-lmax-4.75,R

import pandas as pd
rows=[]
for dia in [18.25,18.35,18.45]:
 for dy in [-.25,-.15,0,.15,.25]:
  for theta in [38,40,42]:
   for tape in [.08,.16]:
    a,b,r=wrapped(dia,dy,theta,t=tape)
    g,s,vleft,wr=wire_screen(dia,dy,theta)
    rows.append([dia,dy,theta,tape,a,b,r,g,s,vleft,wr])
data=pd.DataFrame(rows,columns='dia dy theta tape overlap sweep R gap sep extra wire_R'.split())
data.to_csv("corners.csv",index=False)
print(len(rows),'sampled thermistor positions incl hard corner offsets')
print(data.groupby(['dia','tape']).agg({'overlap':'max','sweep':'max','R':'max','gap':'min','sep':'min','extra':'min','wire_R':'max'}).to_string())
print('Worst radial margin with 0.20 off axis and 0.15 build',round(13.65-max(data.R.max(),data.wire_R.max()),4),'mm')
assert data.overlap.max()<1e-5 and data.sweep.max()<1e-5
assert data.gap.min()>.10 and data.sep.min()>.10 and data.extra.min()>3
assert max(data.R.max(),data.wire_R.max())<13.65
