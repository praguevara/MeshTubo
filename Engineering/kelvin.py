"""Finite-volume DC sheet model on the Gerbers. Run after verify.py. No semiconductor, solder or controller behavior inferred."""
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
exec((Path(__file__).parent/'verify.py').read_text().split("brd=x.")[0])
front=plot('gtl')
def local(x,y):return 100+x,-50-y
def at(x,y,w,h):return box(100+x-w/2,-50-y-h/2,100+x+w/2,-50-y+h/2)
def rect(x,y,w,h):return x,y,w,h
def island(x,y):
 a,=[z for z in sh.get_parts(front) if z.covers(Point(*local(x,y)))]
 return a
def solve(z,src,snk,step):
 xmin,ymin,xmax,ymax=z.bounds
 X,Y=np.meshgrid(np.arange(xmin+step*.5,xmax,step),np.arange(ymin+step*.5,ymax,step))
 m=sh.contains_xy(z,X,Y);i=np.full(m.shape,-1,dtype=int);n=int(m.sum())
 i[m]=np.arange(n)
 A=np.concatenate([i[:,:-1].ravel(),i[:-1,:].ravel()]);B=np.concatenate([i[:,1:].ravel(),i[1:,:].ravel()])
 ok=(A>=0)&(B>=0);a,b=A[ok],B[ok]
 M=sparse.coo_matrix((np.ones(len(a)),(a,b)),shape=(n,n)).tocsr()
 M=M+M.T;L=sparse.csgraph.laplacian(M).tocsr()
 def mask(rr):
  return sh.contains_xy(sh.union_all([at(*d)for d in rr]),X[m],Y[m])
 high=mask(src);low=mask(snk);unknown=~(high|low)
 assert high.any() and low.any() and not (high&low).any()
 V=high*1.;V[unknown]=spsolve(L[unknown,:][:,unknown],-(L@V)[unknown])
 return 1/(L@V)[high].sum()
def test(step,etch,swing):
 s=.58 if swing else 1.
 # Contact windows occupy only part of land, both Q3 sources tied externally.
 def pin(x,y):return (x,y,.6*s,.26*s)
 pn=island(5.5,89.325)
 pieces=[(pn,[(3.4,88.6,.24,.24),(3.4,89.35,.24,.24)],[pin(5.5,88.675),pin(5.5,89.325)]),
 (island(5.5,88.025),[pin(5.5,88.025)],[pin(11.3,88.025)]),
 (island(11.3,89.325),[pin(11.3,88.675),pin(11.3,89.325)],[(16.7,86.2,.8*s,2.4*s)])]
 sq=np.array([solve(k.buffer(-etch),src,snk,step)for k,src,snk in pieces])
 assert np.isfinite(sq).all()
 return sq
rows=[]
for step in [.05,.025]:
 for etch in [0,.025]:
  for swing in [False,True]:
   squares=test(step,etch,swing)
   for thick,temp in [(35,20),(30,70)]:
    rho=.01724*(1+.00393*(temp-20))
    R=squares*rho*1000/thick
    rows.append([step,etch,swing,thick,temp,*np.round(R,4),round(sum(R),4)])
with open('kelvin.csv','w') as f:csv.writer(f).writerows([['grid_mm','etch_inset_mm','small_contact','thickness_um','temp_C','source_mOhm','drains_mOhm','return_mOhm','sum_mOhm']]+rows)
print('Front copper proxy, sensed portion on CELL_N, PR_D and PR_S2 only. Excludes plating, vias, solder, shunt terminal, protected ground and joints.')
print('Lowest / highest sampled mOhm',min(k[-1] for k in rows),max(k[-1] for k in rows))
print('Mesh difference mOhm',round(max(abs(a[-1]-b[-1])for a,b in zip(rows[:8],rows[8:])),3))
