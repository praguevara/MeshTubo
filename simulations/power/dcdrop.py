"""2-layer resistive mesh of the real copper. Currents in A, per-net injection at pads."""
import numpy as np, scipy.sparse as sp, pickle, pyamg, json
from scipy.sparse.csgraph import connected_components
H=0.05; T=35e-6; RHO=1.72e-8*(1+.0039*30)   # copper at 50 C
RS=RHO/T
def laplacian(mask,gvia=None,G=None):
    """mask: (2,NY,NX) bool. returns A, index"""
    G=1/RS if G is None else G
    idx=-np.ones(mask.shape,np.int64); idx[mask]=np.arange(mask.sum()); n=mask.sum(); I=[];J=[];V=[]
    for ax in (1,2):
        a=np.take(idx,range(mask.shape[ax]-1),ax); b=np.take(idx,range(1,mask.shape[ax]),ax); m=(a>=0)&(b>=0)
        I.append(a[m]);J.append(b[m]);V.append(np.full(m.sum(),G))
    if gvia is not None:
        for (i,j,g) in gvia: I.append(i);J.append(j);V.append(g)
    I=np.concatenate(I);J=np.concatenate(J);V=np.concatenate(V)
    W=sp.coo_matrix((V,(I,J)),(n,n)).tocsr(); W=W+W.T
    return sp.diags(np.asarray(W.sum(1)).ravel())-W, idx
def solve(g,net,src):
    """src: list of ((x,y),(w,h),I) -> dict"""
    nid=g['nets'][net]; mask=g['grid']==nid; NY,NX=mask.shape[1:]
    yy,xx=np.mgrid[0:NY,0:NX]; xx=(xx+.5)*H+100; yy=(yy+.5)*H+100
    idx=-np.ones(mask.shape,np.int64); idx[mask]=np.arange(mask.sum()); gv=[]
    for (n,x,y,d) in g['vias']:
        if n!=net: continue
        x0=int((x-100)/H);y0=int((y-100)/H);r=int(d/2/H)+2; s=np.s_[max(0,y0-r):y0+r+1,max(0,x0-r):x0+r+1]
        m=((xx[s]-x)**2+(yy[s]-y)**2<(d/2)**2)&mask[0][s]&mask[1][s]
        if not m.any(): continue
        gt=np.pi*d*1e-3*20e-6/(RHO*1.6e-3)
        if d>.5: gt*=10 # soldered pin fills the hole
        a=idx[0][s][m];b=idx[1][s][m]; gv.append((a,b,np.full(len(a),gt/len(a))))
    A,idx=laplacian(mask,gv); n=A.shape[0]; b=np.zeros(n); sel=[]
    for (x,y),(w,h),I in src:
        m=mask[0]&(abs(xx-x)<w/2)&(abs(yy-y)<h/2); k=idx[0][m]; assert len(k),(net,x,y); b[k]+=I/len(k); sel.append(k)
    nc,lab=connected_components(A); assert abs(b.sum())<1e-9
    keep=np.where(lab==lab[sel[0][0]])[0]; assert all(lab[k[0]]==lab[sel[0][0]] for k in sel),'open net '+net
    B=A[keep][:,keep].tolil(); B=B.tocsr(); ref=len(keep)//2
    B=B+sp.coo_matrix(([1/RS],([0],[0])),B.shape); 
    ml=pyamg.smoothed_aggregation_solver(B,max_coarse=500); res=[]; v=ml.solve(b[keep],tol=1e-9,accel='cg',maxiter=300,residuals=res)
    V=np.full(n,np.nan); V[keep]=v; VV=np.full(mask.shape,np.nan); VV[mask]=V
    # current density A/mm2 (cell average of adjacent link currents)
    gy=np.zeros(mask.shape);gx=np.zeros(mask.shape)
    d=np.nan_to_num(np.diff(VV,axis=1))/RS; gy[:,1:]+=d/2; gy[:,:-1]+=d/2
    d=np.nan_to_num(np.diff(VV,axis=2))/RS; gx[:,:,1:]+=d/2; gx[:,:,:-1]+=d/2
    Jd=np.hypot(gx,gy)/(H*35e-3)
    return dict(V=VV,J=Jd,pads=[float(np.nanmean(V[k])) for k in sel],res=res[-1]/res[0],lost=len(sel))
def pad(g,ref,num,I,k=0):
    p=[q for q in g['pads'] if q[0]==ref and q[1]==str(num)][k]; return ((p[3],p[4]),(p[5],p[6]),I)
def allpads(g,ref,net,I):
    q=[p for p in g['pads'] if p[0]==ref and p[2]==net]; return [((p[3],p[4]),(p[5],p[6]),I/len(q)) for p in q]
if __name__=='__main__':
    # sanity: 20 x 1 mm strip = 20 squares ; via hand value
    m=np.zeros((2,60,500),bool); m[0,20:40,50:450]=1; A,idx=laplacian(m); b=np.zeros(A.shape[0]); b[idx[0,20:40,50]]=1/20; b[idx[0,20:40,449]]=-1/20
    A=A+sp.coo_matrix(([1/RS],([0],[0])),A.shape); v=sp.linalg.spsolve(A.tocsc(),b); dv=v[idx[0,30,50]]-v[idx[0,30,449]]
    print('CHECK strip 20x1 mm: mesh %.4f mohm, hand %.4f mohm'%(dv*1e3,RS*399/20*1e3))
    g=pickle.load(open('results/geom.pkl','rb')); out={}
    It=.115;Im=.010;I=It+Im
    runs={
     'CELL_P  J2 -> fuse':('/CELL_P',[pad(g,'J2',1,I),pad(g,'F1',2,-I)],I),
     'BAT  fuse -> charger pin':('/BAT',[pad(g,'F1',1,I),pad(g,'U1',2,-I)],I),
     'SYS  charger pin -> LDO':('/SYS',[pad(g,'U1',1,I),pad(g,'U2',1,-I)],I),
     '3V3  LDO -> radio pin 25 (+10 mA MCU)':('+3V3',[pad(g,'U2',5,I),pad(g,'A2',25,-It),pad(g,'A1',9,-Im)],It),
     '3V3  LDO -> radio, 1 A probe':('+3V3',[pad(g,'U2',5,1),pad(g,'A2',25,-1)],1),
     '3V3  LDO -> MCU, 1 A probe':('+3V3',[pad(g,'U2',5,1),pad(g,'A1',9,-1)],1),
     'GND  radio pads -> protector':('GND',allpads(g,'A2','GND',It)+allpads(g,'A1','GND',Im)+allpads(g,'U3','GND',-I),I),
     'GND  LDO pin -> radio pads':('GND',allpads(g,'A2','GND',It)+[pad(g,'U2',2,-It)],It),
     'CELL_N  protector -> J2':('/CELL_N',[pad(g,'U3',2,I),pad(g,'J2',2,-I)],I),
     'PANEL  J1 -> diode':('/PANEL',[pad(g,'J1',1,.33),pad(g,'D1',2,-.33)],.33),
     'PV  diode -> charger pin':('/PV',[pad(g,'D1',1,.33),pad(g,'U1',10,-.33)],.33)}
    for k,(net,src,i0) in runs.items():
        r=solve(g,net,src); V0=r['pads'][0]; V1=r['pads'][1] if 'GND' not in net else r['pads'][-1]
        if 'GND' in net: V0=np.mean(r['pads'][:17]); 
        dv=V0-V1; pos=np.unravel_index(np.nanargmax(r['J']),r['J'].shape)
        j=np.sort(r['J'][r['J']>0]); 
        out[k]=dict(mohm=dv/i0*1e3,mV=dv*1e3,I=i0,Jp999=float(j[int(len(j)*.999)]),Jmax=float(j[-1]),at=(['F','B'][pos[0]],round(100+pos[2]*H,2),round(100+pos[1]*H,2)))
        print('%-40s %7.2f mohm  %6.2f mV @%.3f A  J99.9 %5.1f max %5.1f A/mm2 at %s res %.0e'%(k,dv/i0*1e3,dv*1e3,i0,out[k]['Jp999'],out[k]['Jmax'],out[k]['at'],r['res']))
    json.dump(out,open('results/dc.json','w'),indent=1)
