"""2D electrostatic solver (finite volume, non-uniform grid) -> C, L matrices per metre.
L from the air-filled solution (quasi-TEM). Conductors have 35 um thickness."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.special import ellipk
e0=8.8541878e-12;mu0=4e-7*np.pi;c0=2.998e8
def grid(marks,lo,hi,fine,grow=1.25,mx=1.0):
    marks=sorted(set([lo,hi]+[round(m,5) for m in marks if lo<m<hi]))
    x=[lo]
    for a,b in zip(marks[:-1],marks[1:]):
        # grade away from both ends unless at domain edge
        L=[];d=fine;s=0;R=[];t=0
        ga=a>lo; gb=b<hi
        da=fine if ga else mx; db=fine if gb else mx
        while s+t<b-a:
            if (da<=db): L.append(da);s+=da;da=min(da*grow,mx)
            else: R.append(db);t+=db;db=min(db*grow,mx)
        st=np.array(L+R[::-1]);st*= (b-a)/st.sum()
        x+=list(a+np.cumsum(st)); x[-1]=b
    return np.array(x)
def solve(conds,h=1.6,er=4.4,plane=True,lo=-15,hi=15,fine=0.0125,t=0.035,mask=0,ground_boxes=()):
    """conds: list of (x0,x1) signal tracks on top of dielectric slab 0..-h, plane at y=-h (rest of board).
    ground_boxes: coplanar grounds (x0,x1). Returns C[F/m],L[H/m] matrices."""
    X=[v for c in list(conds)+list(ground_boxes) for v in c]
    x=grid(X,lo,hi,fine); y=grid([-h-t,-h,0,t]+([t+mask] if mask else []),-h-12,15,fine)
    nx,ny=len(x),len(y); idx=lambda i,j:i*ny+j
    Xc=(x[1:]+x[:-1])/2;Yc=(y[1:]+y[:-1])/2
    def run(er_):
        eps=np.ones((nx-1,ny-1)); eps[:,(Yc<0)&(Yc>-h)]=er_
        if mask and er_>1: eps[:,(Yc>0)&(Yc<t+mask)]=3.5
        dx=np.diff(x);dy=np.diff(y)
        # edge conductances
        gx=np.zeros((nx-1,ny)); gx[:,:-1]+=eps*dy/2/dx[:,None]; gx[:,1:]+=eps*dy/2/dx[:,None]
        gy=np.zeros((nx,ny-1)); gy[:-1]+=eps*dx[:,None]/2/dy; gy[1:]+=eps*dx[:,None]/2/dy
        I=np.arange(nx*ny).reshape(nx,ny)
        a=np.concatenate([I[:-1].ravel(),I[:,:-1].ravel()]);b=np.concatenate([I[1:].ravel(),I[:,1:].ravel()])
        g=np.concatenate([gx.ravel(),gy.ravel()])
        A=sp.coo_matrix((np.r_[g,g,-g,-g],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(nx*ny,)*2).tocsr()
        lab=np.full((nx,ny),-1)
        lab[0]=lab[-1]=0;lab[:,0]=lab[:,-1]=0
        def box(c,l,y0,y1):
            lab[np.ix_((x>=c[0]-1e-6)&(x<=c[1]+1e-6),(y>=y0-1e-6)&(y<=y1+1e-6))]=l
        if plane:
            p=plane if isinstance(plane,(list,tuple)) else [(lo,hi)]
            for c in p: box(c,0,-h-t,-h)
        for c in ground_boxes: box(c,0,0,t)
        for k,c in enumerate(conds): box(c,k+1,0,t)
        lab=lab.ravel();free=np.where(lab<0)[0];n=len(conds)
        lu=sl.splu(A[free][:,free].tocsc());C=np.zeros((n,n))
        for k in range(n):
            v=np.where(lab==k+1,1.,0.);v[free]=lu.solve(-(A[free]@v))
            q=A@v
            for m in range(n): C[m,k]=q[lab==m+1].sum()*e0
        return (C+C.T)/2
    C=run(er);C0=run(1.0)
    return C,mu0*e0*np.linalg.inv(C0)
def hammerstad(w,h,er,t=0.035):
    # Hammerstad-Jensen with simple thickness correction
    w=w+ t/np.pi*(1+np.log(2*h/t)) if w/h>1/(2*np.pi) else w+t/np.pi*(1+np.log(4*np.pi*w/t))
    u=w/h;f=lambda u:6+(2*np.pi-6)*np.exp(-(30.666/u)**.7528)
    Z1=376.73/2/np.pi*np.log(f(u)/u+np.sqrt(1+4/u/u))
    a=1+np.log((u**4+(u/52)**2)/(u**4+.432))/49+np.log(1+(u/18.1)**3)/18.7;b=.564*((er-.9)/(er+3))**.053
    ee=(er+1)/2+(er-1)/2*(1+10/u)**(-a*b);return Z1/np.sqrt(ee),ee
def cpwg(w,s,h,er):
    K=lambda k:ellipk(k*k);kp=lambda k:np.sqrt(1-k*k)
    k=w/(w+2*s);k1=np.tanh(np.pi*w/4/h)/np.tanh(np.pi*(w+2*s)/4/h)
    r=K(kp(k))/K(k);q=K(k1)/K(kp(k1));ee=(1+er*r*q)/(1+r*q)
    return 60*np.pi/np.sqrt(ee)/(K(k)/K(kp(k))+q),ee
if __name__=='__main__':
    import json
    z=lambda C,L:(np.sqrt(L[0,0]/C[0,0]),C[0,0]*L[0,0]*c0**2)
    print('VALIDATION')
    for w,h in((3.0,1.6),(0.2,1.6),(1.0,0.8)):
        C,L=solve([(-w/2,w/2)],h=h);a=z(C,L);f=hammerstad(w,h,4.4);print(f' microstrip w={w} h={h}: solver {a[0]:.1f} ohm ee {a[1]:.2f} | Hammerstad {f[0]:.1f} {f[1]:.2f} | {100*(a[0]/f[0]-1):+.1f}%')
    for w,s in((1.0,.2),(0.2,.2)):
        for t in(0.002,0.035):
            C,L=solve([(-w/2,w/2)],ground_boxes=[(-15,-w/2-s),(w/2+s,15)],t=t,fine=min(.0125,t));a=z(C,L);f=cpwg(w,s,1.6,4.4);print(f' CPWG w={w} s={s} t={t}: solver {a[0]:.1f} ohm ee {a[1]:.2f} | formula(t=0) {f[0]:.1f} {f[1]:.2f} | {100*(a[0]/f[0]-1):+.1f}%')
    out={}
    def rep(name,conds,**k):
        C,L=solve(conds,mask=0.02,**k);out[name]=dict(C=C.tolist(),L=L.tolist())
        print(f'\n{name}\n C pF/m\n{np.round(C*1e12,1)}\n L nH/m\n{np.round(L*1e9,0)}');Z=np.sqrt(L[0,0]/C[0,0]);print(' Z0 self %.0f ohm, delay %.2f ns/m'%(Z,np.sqrt(L[0,0]*C[0,0])*1e9))
    w=.2
    bus=[(i*.93-w/2,i*.93+w/2) for i in range(5)]
    rep('bus5 (MISO MOSI SCK NSS BUSY) B.Cu, 0.93 mm pitch, pour outside, plane',bus,ground_boxes=[(-15,-.3),(4*.93+.3,15)])
    rep('bus5 no plane (positive control)',bus,plane=False)
    rep('single CPWG 0.2/0.2 plane',[(-.1,.1)],ground_boxes=[(-15,-.3),(.3,15)])
    rep('single CPWG 0.2/0.2, plane slot 2.5 mm (module pad)',[(-.1,.1)],ground_boxes=[(-15,-.3),(.3,15)],plane=[(-15,-1.25),(1.25,15)])
    rep('RF_RESET+IRQ B.Cu 1.1 mm',[(-.1,.1),(1.0,1.2)],ground_boxes=[(-15,-.3),(1.4,15)])
    rep('UART pair F.Cu 0.45 mm',[(-.1,.1),(.35,.55)],ground_boxes=[(-15,-.3),(.75,15)])
    json.dump(out,open('rlgc.json','w'),indent=1)
