"""2D cross-section Laplace solver -> loop inductance per mm of the 3V3 track (L = mu0*eps0/C_air)."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, pickle, json
h=0.05; e0=8.854e-12; mu0=4e-7*np.pi
def Lpermm(top,topg,bot, W, air=8.0):
    """top: bool signal cells on the top-copper row, topg: ground cells, bot: ground cells bottom row"""
    nx=len(top); na=int(air/h); nb=int(1.6/h); ny=2*na+nb+1; r1=na+nb; r0=na
    fix=np.zeros((ny,nx),bool); val=np.zeros((ny,nx)); fix[0]=fix[-1]=1; fix[:,0]=fix[:,-1]=1
    fix[r1,top]=1; val[r1,top]=1; fix[r1,topg]=1; fix[r0,bot]=1
    idx=np.arange(ny*nx).reshape(ny,nx); I=[];J=[]
    for a,b in ((idx[1:],idx[:-1]),(idx[:,1:],idx[:,:-1])): I+=[a.ravel()];J+=[b.ravel()]
    I=np.concatenate(I);J=np.concatenate(J); Wm=sp.coo_matrix((np.ones(len(I)),(I,J)),(ny*nx,)*2).tocsr(); Wm=Wm+Wm.T
    A=sp.diags(np.asarray(Wm.sum(1)).ravel())-Wm; f=fix.ravel(); v=val.ravel().copy()
    x=sl.spsolve(A[~f][:,~f].tocsc(),-(A[~f][:,f]@v[f])); v[~f]=x; C=e0*(v@(A@v)); return mu0*e0/C*1e9*1e-3 # nH/mm
if __name__=='__main__':
    n=401; x=(np.arange(n)-200)*h
    L=Lpermm(abs(x)<.2+1e-6,np.zeros(n,bool),np.ones(n,bool),n)
    u=.4/1.6; Zh=60*np.log(8/u+u/4); print('CHECK microstrip w0.4 h1.6 air: FDM %.3f nH/mm, Hammerstad %.3f nH/mm (grid makes strip ~1 cell wider)'%(L,Zh/2.998e8*1e9*1e-3))
    g=pickle.load(open('results/geom.pkl','rb')); G=g['nets']['GND'];P=g['nets']['+3V3']; r={}
    for nm,y in (('long run y=138',138.0),('y=156',156.),('radio end y=170',170.0),('y=164 (115.9..117)',166.5)):
        row=g['grid'][:,int((y-100)/h)]; r[nm]=Lpermm(row[0]==P,row[0]==G,row[1]==G,400); print(nm,'%.3f nH/mm'%r[nm])
    json.dump(r,open('results/L.json','w'))
