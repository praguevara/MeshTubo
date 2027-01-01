"""Steady heat: 2 copper layers + FR4 on 0.1 mm grid, still-air/radiation film to a PVC tube wall (1 mm slices) to outside."""
import numpy as np, scipy.sparse as sp, pickle, pyamg, json, sys
h=0.1e-3; NX,NY=200,1000; KC=390*35e-6; KF=0.8*0.8e-3; KZ=0.30/1.6e-3
class M:
    def __init__(s,extra_vias=(),hf=(10.,10.),hout=10.,uniform=None):
        g=pickle.load(open('results/geom.pkl','rb')); s.g=g
        cu=(g['grid']>0).reshape(2,NY,2,NX,2).mean((2,4)); ids=g['grid'][:,::2,::2]
        if uniform is not None: cu=np.full_like(cu,uniform)
        mk=g['mask'].reshape(NY,2,NX,2).mean((1,3))>.5
        n=2*NY*NX; idx=np.arange(n).reshape(2,NY,NX); I=[];J=[];V=[]
        k=cu*KC+KF
        # copper of different nets is separated by gaps >=0.15 mm, resolved by cu fraction
        def add(a,b,v): I.append(a.ravel());J.append(b.ravel());V.append(np.broadcast_to(v,a.shape).ravel())
        m2=np.stack([mk,mk])
        for ax in (1,2):
            A=np.take(idx,range(k.shape[ax]-1),ax);B=np.take(idx,range(1,k.shape[ax]),ax)
            ka=k.ravel()[A];kb=k.ravel()[B];ok=m2.ravel()[A]&m2.ravel()[B]; add(A,B,np.where(ok,2*ka*kb/(ka+kb),1e-12))
        add(idx[0],idx[1],np.where(mk,KZ*h*h,1e-12))
        yy,xx=np.mgrid[0:NY,0:NX]; s.xx=(xx+.5)*.1+100; s.yy=(yy+.5)*.1+100
        for (net,x,y,d) in ([] if uniform is not None else list(g['vias']))+[('GND',x,y,.3) for x,y in extra_vias]:
            r=d/2+.05; m=(s.xx-x)**2+(s.yy-y)**2<r*r; a=idx[0][m];b=idx[1][m]
            gv=390*np.pi*d*1e-3*20e-6/1.6e-3*(1 if d<.5 else 3); add(a,b,gv/len(a))
        # wall nodes
        nw=100; w=n+np.arange(nw); W=w[(yy//10)]
        for l in (0,1): add(idx[l],W,np.where(mk,hf[l]*h*h,1e-12))
        add(w[1:],w[:-1],.19*np.pi*(.016**2-.014**2)/1e-3)
        I=np.concatenate(I);J=np.concatenate(J);V=np.concatenate(V); N=n+nw
        A=sp.coo_matrix((V,(I,J)),(N,N)).tocsr(); A=A+A.T; dg=np.asarray(A.sum(1)).ravel()
        gw=np.zeros(N); gw[n:]=1/(np.log(16/14)/(2*np.pi*.19)/1e-3+1/(hout*2*np.pi*.016*1e-3))
        s.A=(sp.diags(dg+gw)-A).tocsr(); s.gw=gw; s.idx=idx;s.n=n;s.N=N;s.mk=mk
        s.ml=pyamg.smoothed_aggregation_solver(s.A,max_coarse=500)
    def padm(s,ref,nums=None,net=None):
        m=np.zeros((NY,NX),bool)
        for p in s.g['pads']:
            if p[0]==ref and (nums is None or p[1] in nums) and (net is None or p[2]==net): m|=(abs(s.xx-p[3])<p[5]/2)&(abs(s.yy-p[4])<p[6]/2)
        return m
    def solve(s,P,Ta):
        b=s.gw*Ta
        for (ref,nums,net),w in P.items(): m=s.padm(ref,nums,net); b[s.idx[0][m]]+=w/m.sum()
        x=s.ml.solve(b,tol=1e-10,accel='cg',x0=np.full(s.N,float(Ta)),maxiter=200); s.err=np.linalg.norm(b-s.A@x)/np.linalg.norm(b)
        T=x[:s.n].reshape(2,NY,NX).copy(); T[:,~s.mk]=np.nan; return T,x[s.n:]
def panel(I,Voc=7.2,Isc=.36,a=.463): return Voc+a*np.log(1-I/Isc)
def powers(Vbat,Ich,Isys,Voc,duty=0,day=True):
    It=Isys+.115*duty; Iin=Ich+It
    if day: Vp=panel(Iin,Voc); Pd=.33*Iin; Pu=(Vp-.33-4.5)*Iin+(4.5-Vbat)*Ich; vs=4.5
    else: Vp=0;Pd=0;Pu=.115*It*It;vs=Vbat-.7*It
    Pl=(vs-3.3)*It
    return dict(Vp=Vp,U1=Pu,D1=Pd,U2=Pl,A2=.02+duty*(.115*3.3-.158),A1=.03)
def src(p): return {('U1',('11',),None):p['U1'],('D1',None,None):p['D1'],('U2',('1','2','5'),None):p['U2'],('A2',None,'GND'):p['A2'],('A1',None,'GND'):p['A1']}
if __name__=='__main__':
    t=M(uniform=1.0); 
    # check 1: total balance; check 2: 1-D fin
    t2=M(uniform=1.0,hf=(10,10),hout=1e6); m=np.zeros((NY,NX),bool); b=t2.gw*0; b[t2.idx[:,:3,:].ravel()]=.5/t2.idx[:,:3,:].size; b[t2.n:]=0
    x=t2.ml.solve(b,tol=1e-10,accel='cg',maxiter=300); T=x[:t2.n].reshape(2,NY,NX); wall=x[t2.n:]
    ka=(2*(KC+KF))*.02; hp=20*.02; hpe=1/(1/hp+np.log(16/14)/(2*np.pi*.19)); mm=np.sqrt(hpe/ka); print('CHECK fin 0.5 W at end, solid copper: FDM %.1f K, hand %.1f K'%(T[0,1,100],.5/(np.sqrt(hpe*ka)*np.tanh(mm*.1))))
    base=M(); vs=[(109.2,120.5),(109.8,120.5),(109.2,121.0),(109.8,121.0),(109.2,121.5),(109.8,121.5)]; via=M(extra_vias=vs)
    lo=M(hf=(7,7),hout=7); hi=M(hf=(13,13),hout=14)
    out=[]
    S={'25 C day, cell 3.7 V, 200 mA':(25,powers(3.7,.2,.015,7.2)),
       '40 C shade, cell 3.0 V, 200 mA':(40,powers(3.01,.2,.015,6.8)),
       '55 C tube, cell 3.0 V, 200 mA (worst)':(55,powers(3.01,.2,.015,6.5)),
       '55 C tube, same, cool-panel voltage':(55,powers(3.01,.2,.015,7.2)),
       '55 C tube, cell 3.7 V, 200 mA':(55,powers(3.7,.2,.015,6.5)),
       '55 C tube, cell 3.0 V + transmit 100 %':(55,powers(3.01,.2,.015,6.8,1)),
       '55 C tube, no charge (cell hot stop) + TX 100 %':(55,powers(4.0,0,.015,6.5,1)),
       '25 C night, TX 100 %, cell 4.05 V':(25,powers(4.05,0,.015,0,1,False)),
       '25 C night, 3V3 shorted (160 mA)':(25,dict(Vp=0,U1=.003,D1=0,U2=.16*3.9,A2=0,A1=0))}
    for k,(Ta,p) in S.items():
        for nm,mod in (('as built',base),('6 vias under pad',via),('weak air',lo),('strong air',hi)):
            if nm in('weak air','strong air') and 'worst' not in k and 'transmit 100' not in k: continue
            T,w=mod.solve(src(p),Ta); ep=np.nanmean(T[0][mod.padm('U1',('11',))]); l=np.nanmean(T[0][mod.padm('U2',('2',))]); d=np.nanmean(T[0][mod.padm('D1')]); r=np.nanmean(T[0][mod.padm('A2',('27',))])
            q=dict(case=k,model=nm,Ta=Ta,**{a:round(float(b),3) for a,b in p.items()},Tj_U1=ep+10.7*p['U1'],T_ep=ep,Tj_U2=l+54.4*p['U2'],Tj_D1=d+28*p['D1'],T_radio=r,T_ntc_end=float(np.nanmean(T[0][mod.padm('TH1')])),wall=w.max())
            q={a:(round(float(b),2) if not isinstance(b,str) else b) for a,b in q.items()}; out.append(q)
            print('%-48s %-16s U1 %.2f W Vp %.2f | U1 Tj %.1f pad %.1f | LDO Tj %.1f | D1 %.1f | radio %.1f | wall %.1f'%(k,nm,p['U1'],p['Vp'],q['Tj_U1'],ep,q['Tj_U2'],q['Tj_D1'],r,w.max()))
    json.dump(out,open('results/thermal.json','w'),indent=1)
    p=S['55 C tube, cell 3.0 V, 200 mA (worst)'][1]; T,w=base.solve(src(p),55); tot=sum(v for k,v in p.items() if k!='Vp'); print('CHECK balance: in %.4f W, out through wall %.4f W, residual %.1e'%(tot,(base.gw[base.n:]*(w-55)).sum(),base.err))
