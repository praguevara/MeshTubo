"""Fast wire model (NEC2) of the same node. No PVC in NEC: lengths behave as if the pipe were absent; add about 1.2 % for the pipe."""
import PyNEC as N, numpy as np
F0=869.618; CELL=(11.4,81.6); BRD=(96.8,196.8); ZB=196.8; PVCK=1.012
class G:
    def __init__(s): s.w=[];s.t=0;s.ld=[];s.ex=None;s.cur=[]
    def wire(s,p,q,r,ds=8.,n=None):
        p=np.array(p,float);q=np.array(q,float);L=np.linalg.norm(q-p)
        if L<1e-6: return None
        s.t+=1; n=n or max(1,int(round(L/ds))); s.w.append((s.t,n,p,q,r)); return s.t,n
def node(ant='sleeve',L=77.,Ls=77.,sleeve=4.,zf=None,d=None,board=True,cell=True,panel=False,post=None,postd=40.,posttop=None,choke=None,Zch=200,
         jx=(250.,85.,8.),a=1.0,off=9.,coax=True,pdir=-1,panel_wire=True,batt=15.):
    g=G(); S=4.; ex,ez=-5.,ZB-8.
    if zf is None: zf=ZB+(d or 5)+Ls+1.5
    cx=0.;zt=ZB-2
    if ant in('sleeve','wire','whip','dipole'):
        g.ex=g.wire((0,0,zf-1.5),(0,0,zf+1.5),a,n=1); g.wire((0,0,zf+1.5),(0,0,zf+1.5+L),a,S); zb=zf-1.5; ztop=zf+1.5+L
        if ant=='dipole': g.wire((0,0,zb),(0,0,zb-Ls),a,S); coax=False
        if ant=='wire': g.wire((0,0,zb),(0,0,zb-Ls),a,S); g.wire((0,0,zb),(-off,0,zb),a,S); cx=-off
        if ant=='sleeve':
            m=6; rw=min(.8,sleeve*.2)
            for k in range(m):
                c=np.array([np.cos(2*np.pi*k/m),np.sin(2*np.pi*k/m)])*sleeve
                g.wire((0,0,zb),(*c,zb),rw,S); g.wire((*c,zb),(*c,zb-Ls),rw,S)
    if ant=='jpole':
        ll,st,tap=jx;z0=zf
        g.wire((-3,0,z0),(3,0,z0),a,2.); g.wire((-3,0,z0),(-3,0,z0+tap),a,S);g.wire((-3,0,z0+tap),(-3,0,z0+ll),a,S)
        g.wire((3,0,z0),(3,0,z0+tap),a,S);g.wire((3,0,z0+tap),(3,0,z0+st),a,S)
        g.ex=g.wire((-3,0,z0+tap),(3,0,z0+tap),a,n=3); zb=z0+tap; ztop=z0+ll; cx=9.; g.wire((3,0,zb),(cx,0,zb),a,2.)
    if coax:
        z=zb; g.coax=[]
        for c in sorted(np.atleast_1d(choke) if choke is not None else []):
            t=g.wire((cx,0,z),(cx,0,zb-c+2),a,S); g.coax.append((t,z,zb-c+2)); t=g.wire((cx,0,zb-c+2),(cx,0,zb-c-2),a,n=1); g.ld.append((t[0],Zch)); z=zb-c-2
        t=g.wire((cx,0,z),(cx,0,zt),a,S); g.coax.append((t,z,zt)); g.wire((cx,0,zt),(ex,0,zt),a,S)
        if board: g.wire((ex,0,zt),(ex,0,ez),a,S); g.wire((ex,0,ez),(ex,-3,ez),a,n=1)
    if board:
        xs=[-10,-5,0,5,10]; zs=sorted(set([BRD[0]+10*i for i in range(11)]+[ez])); zs=[z for z in zs if z==ez or abs(z-ez)>4]
        for x in xs:
            for u,v in zip(zs,zs[1:]): g.wire((x,-3,u),(x,-3,v),1.2,10)
        for z in zs:
            for u,v in zip(xs,xs[1:]): g.wire((u,-3,z),(v,-3,z),1.2,10)
    if cell:
        m=8;R=10.5;pt=[(R*np.cos(2*np.pi*k/m),R*np.sin(2*np.pi*k/m)) for k in range(m)]
        for z in CELL:
            for p in pt: g.wire((0,0,z),(*p,z),1.5,10)
        for p in pt: g.wire((*p,CELL[0]),(*p,CELL[1]),1.5,10)
        if board:
            if batt<=15: g.wire((0,0,CELL[1]),(0,-3,BRD[0]),1.,5)
            else: # wire with slack: goes sideways in a bow of total length batt
                h=np.sqrt(max((batt/2)**2-7.6**2,1)); g.wire((0,0,CELL[1]),(0,h if h<12 else 12,CELL[1]+7.6),1.,5); g.wire((0,h if h<12 else 12,CELL[1]+7.6),(0,-3,BRD[0]),1.,5)
    if panel:
        al=np.radians(60);u=np.array([0,-np.cos(al),np.sin(al)]);o=np.array([0,18+84.5+1.7,21.])+u*2.5
        us=np.linspace(0,165,12);xs=np.linspace(-32.5,32.5,6)
        P=lambda x,s:o+u*s+np.array([x,0,0])
        for x in xs:
            for p,q in zip(us,us[1:]): g.wire(P(x,p),P(x,q),1.5,15)
        for s in us:
            for p,q in zip(xs,xs[1:]): g.wire(P(p,s),P(q,s),1.5,15)
        if panel_wire:
            e=P(xs[2],us[5]); g.wire(e,(-6.5,17,89),1.,8); g.wire((-6.5,17,89),(-5,-3,96.8),1.,8)
    if post is not None:
        pt_=ztop+250 if posttop is None else posttop; yc=-(16+post+postd/2); m=12; r=postd/2
        for k in range(m): 
            c=(r*np.cos(2*np.pi*(k+.5)/m),yc+r*np.sin(2*np.pi*(k+.5)/m)); g.wire((*c,-250),(*c,pt_),2*np.pi*r/m/2*.6,16)
            if posttop is not None: g.wire((*c,pt_),(0,yc,pt_),2.,16)
    g.ztop=ztop; g.zf=zf; g.Ls=Ls if ant in('sleeve','wire') else 0.; return g
def solve(g,f=F0,pat=True,norm=True):
    c=N.nec_context();q=c.get_geometry()
    for t,n,a,b,r in g.w: q.wire(t,n,*(a/1e3),*(b/1e3),r/1e3,1.,1.)
    c.geometry_complete(0);c.gn_card(-1,0,0,0,0,0,0,0);c.ld_card(5,0,0,0,3e7,0,0)
    for t,Z in g.ld: c.ld_card(4,t,1,1,float(np.real(Z)),float(np.imag(Z)),0)
    c.fr_card(0,1,f,0);c.ex_card(0,g.ex[0],(g.ex[1]+1)//2,0,1.,0,0,0,0,0)
    if pat: c.rp_card(0,61,72,0,5,0,0,0,0,3,5,0,0)
    else: c.xq_card(0)
    Z=complex(c.get_input_parameters(0).get_impedance()[0]); r=dict(Z=Z)
    s=abs((Z-50)/(Z+50)); r['mis']=10*np.log10(1-s*s); r['s11']=20*np.log10(s)
    if pat:
        G_=np.array(c.get_radiation_pattern(0).get_gain()).reshape(-1); G_=G_.reshape(61,72).T
        lin=10**(G_/10); h=lin[:,30]; db=lambda v:10*np.log10(v)
        if lin[:,0].max()>1e-2 and False: pass
        r.update(havg=db(h.mean()),hmin=db(h.min()),hmax=db(h.max()),peak=db(lin.max()),hor=G_[:,30],real=db(h.mean())+r['mis'],back=db(h[36+18-36]) )
        th=np.radians(np.arange(61)*3); r['eff']=float(np.trapezoid(lin.mean(0)*np.sin(th),th)/2)
        k=-10*np.log10(r['eff']) if norm else 0
        for q in('havg','hmin','hmax','peak','real'): r[q]+=k
        r['hor']=r['hor']+k
        I=c.get_structure_currents(0); tg=np.array(I.get_current_segment_tag()); cur=np.abs(np.array(I.get_current())); i0=cur[tg==g.ex[0]].max()
        if getattr(g,'coax',None): 
            v=np.concatenate([cur[tg==t[0]] for t,_,_ in g.coax]); zz=np.concatenate([np.linspace(a,b,t[1]) for t,a,b in g.coax]); lo=g.zf-1.5-g.Ls-4; r['cm']=float(v[zz<lo].max()/i0) if (zz<lo).any() else 0.; r['cz']=zz; r['cmend']=float(v[-1]/i0); r['cur']=v/i0
    return r
def show(n,**k):
    g=node(**k); r=solve(g); print('%-26s Z=%6.1f%+7.1fj s11 %6.1f mis %5.2f | hor avg %5.2f min %6.2f max %5.2f peak %5.2f | realised %5.2f eff %.2f cm %.2f'%(n,r['Z'].real,r['Z'].imag,r['s11'],r['mis'],r['havg'],r['hmin'],r['hmax'],r['peak'],r['real'],r['eff'],r.get('cm',0)),flush=True); return r
