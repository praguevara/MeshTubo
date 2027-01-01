"""openEMS model of the node at 868 MHz. Import sim() from here; the cases are in cases.py. mm, z up the tube, tube bottom z=0, +y panel, -y post."""
import os,sys,json,shutil,tempfile,time
import numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS
C0=299792458.; F0=869.618e6
CELL=(11.4,81.6); BRD=(96.8,196.8); TUBE=500.
RUN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'results')
os.makedirs(RUN,exist_ok=True)

def grade(regions,lo,hi,rmax,g=1.35):
    """regions: list of (sorted fixed lines, res). Fill between and grade outward to rmax."""
    pts={}                                   # position -> local resolution
    for lines,res in regions:
        for v in lines: pts[round(v,4)]=min(res,pts.get(round(v,4),1e9))
    P=sorted(pts); out=[P[0]]
    def inside(m):
        r=[res for l,res in regions if l[0]-1e-6<=m<=l[-1]+1e-6]
        return min(r) if r else None
    for a,b in zip(P,P[1:]):
        r=inside((a+b)/2)
        if r: n=max(1,int(np.ceil((b-a)/r-1e-6))); out+=list(np.linspace(a,b,n+1)[1:])
        else:                                # graded gap
            L=[a];R=[b];sl=pts[a];sr=pts[b]
            while R[-1]-L[-1]>1.6*max(sl,sr)+1e-9:
                if sl<=sr: sl=min(sl*g,rmax);L.append(L[-1]+sl)
                else: sr=min(sr*g,rmax);R.append(R[-1]-sr)
                if R[-1]<=L[-1]: break
            m=[v for v in L[1:]+R[1:] if a<v<b]; m=sorted(set(m))
            # rescale smoothly
            keep=[]; prev=a
            for v in m:
                if v-prev>0.6*min(pts[a],pts[b]) and b-v>0.6*min(pts[a],pts[b]): keep.append(v);prev=v
            out+=keep+[b]
    s=pts[P[0]];p=P[0];left=[]
    while p>lo: s=min(s*g,rmax);p-=s;left.append(p)
    s=pts[P[-1]];p=P[-1];right=[]
    while p<hi: s=min(s*g,rmax);p+=s;right.append(p)
    return np.array(left[::-1]+out+right)

def sim(name,ant='sleeve',L=77.,Ls=77.,sleeve=3.,bot=None,top=None,zf=None,tube=True,board=True,cell=True,panel=False,
        post=None,postd=40.,posttop=None,choke=None,res=3.0,lat=2.0,er=3.0,tand=.015,coax_to=None,jx=(250.,85.,8.),
        fill=None,rmax=17.,z_pad=85.,end=3e-4,keep=False,freqs=(869.618e6,),nthreads=2,yagi=None,gap=3.,probe=True,ferR=200.,extra=None):
    """ant: dipole(free, no coax) | wire(dipole with coax beside lower arm) | sleeve | whip(stripped coax) | jpole | wip on cap ('sma')
    zf = feed height; L = upper arm; Ls = lower arm/sleeve length. post = gap from pipe wall to post wall."""
    t0=time.time(); path=os.path.join(RUN,name); shutil.rmtree(path,ignore_errors=True)
    F=openEMS(EndCriteria=end,NrTS=60000); F.SetGaussExcite(870e6,250e6); F.SetBoundaryCond(['PML_8']*6)
    X=ContinuousStructure(); F.SetCSX(X); G=X.GetGrid(); G.SetDeltaUnit(1e-3)
    M=X.AddMetal('pec')
    def box(a,b,prio=10): M.AddBox([min(p,q) for p,q in zip(a,b)],[max(p,q) for p,q in zip(a,b)],priority=prio)
    xr=[];yr=[];zr=[]                      # mesh regions
    e0=8.854e-12;w=2*np.pi*F0
    zs=[];xs=[];ys=[]
    hw=1.0                                 # half width of the 2 mm conductor
    cx,cy=0.,0.                            # coax axis
    brd_top=BRD[1]
    ex=-5.;ey=0.;ez=BRD[1]-8               # IPEX socket
    if zf is None: zf=brd_top+8+Ls+ (bot or 0)
    port=None
    if ant in('dipole','wire','sleeve','whip'):
        box([-hw,-hw,zf+gap/2],[hw,hw,zf+gap/2+L])
        port=F.AddLumpedPort(1,50,[-hw,-hw,zf-gap/2],[hw,hw,zf+gap/2],'z',1.0,priority=20)
        zs+=[zf-gap/2,zf,zf+gap/2,zf+gap/2+L]
        ztop=zf+gap/2+L; zb=zf-gap/2
        if ant=='dipole': box([-hw,-hw,zb-Ls],[hw,hw,zb]); zs+=[zb-Ls]; 
        if ant=='wire':
            box([-hw,-hw,zb-Ls],[hw,hw,zb]); zs+=[zb-Ls,zb-2]
            cx=-9.; box([cx-hw,-hw,zb-2],[hw,hw,zb])
        if ant=='sleeve':
            s=sleeve
            for sg in(-1,1): box([sg*s,-s,zb-Ls],[sg*s,s,zb]); box([-s,sg*s,zb-Ls],[s,sg*s,zb])
            box([-s,-s,zb],[s,s,zb]); zs+=[zb-Ls]
            if fill:
                D=X.AddMaterial('ptfe',epsilon=fill); D.AddBox([-s,-s,zb-Ls],[s,s,zb],priority=5)
    if ant=='jpole':
        ll,st,tap=jx; z0=zf
        box([-4,-hw,z0],[-2,hw,z0+ll]); box([2,-hw,z0],[4,hw,z0+st]); box([-4,-hw,z0-2],[4,hw,z0])
        port=F.AddLumpedPort(1,50,[-2,-hw,z0+tap-1],[2,hw,z0+tap+1],'x',1.0,priority=20)
        zs+=[z0-2,z0,z0+tap-1,z0+tap+1,z0+st,z0+ll]; xs+=[-4,-2,2,4]
        cx=9.; zb=z0+tap+1; box([4,-hw,z0+tap-1],[cx+hw,hw,z0+tap+1]); ztop=z0+ll
    coax=[]
    if board and ant not in('dipole',):
        # coax outer: down from the feed, then across to the IPEX socket on the board
        zt=ez+6; cb=zt
        segs=[(zb,zt)]
        if choke is not None: 
            for c in np.atleast_1d(choke):
                zc=zb-c; a,b=segs.pop(); segs+=[(a,zc+1.5),(zc-1.5,b)]
                le=X.AddLumpedElement('fer%d'%int(c),ny=2,caps=True,R=float(ferR)); le.AddBox([cx-hw,cy-hw,zc-1.5],[cx+hw,cy+hw,zc+1.5],priority=20); zs+=[zc-1.5,zc+1.5]
        for a,b in segs: box([cx-hw,cy-hw,b],[cx+hw,cy+hw,a])
        box([min(cx,ex)-hw,cy-hw,zt-2],[max(cx,ex)+hw,cy+hw,zt]); box([ex-hw,-hw,ez-2],[ex+hw,hw,zt])
        box([ex-hw,-3,ez-2],[ex+hw,hw,ez]); zs+=[ez-2,ez,zt-2,zt]
        coax=[z for z in np.arange(zb-6,zt+4,-6)]
        xs+=[ex-hw,ex+hw,cx-hw,cx+hw]
    if board:
        box([-10,-3,BRD[0]],[10,-3,BRD[1]]); zs+=[BRD[0],BRD[1]]; xs+=[-10,10]; ys+=[-3]
        D=X.AddMaterial('fr4',epsilon=4.4,kappa=.018*4.4*e0*w); D.AddBox([-10,-3,BRD[0]],[10,-1,BRD[1]],priority=4)
    if cell:
        M.AddCylinder([0,0,CELL[0]],[0,0,CELL[1]],10.5,priority=10); zs+=list(CELL)
        box([4-hw,-3,CELL[1]],[4+hw,-1,BRD[0]]); xs+=[4-hw,4+hw]
    if panel:
        a=np.radians(60); n=np.array([0,np.sin(a),np.cos(a)]); u=np.array([0,-np.cos(a),np.sin(a)])  # up-slope toward the pipe
        o=np.array([0,18+84.5,20.])+n*2+u*2.5
        # stair-stepped sheet: thin boxes along the slope
        m=60
        for i in range(m):
            p=o+u*165*(i/m); q=o+u*165*((i+1)/m); box([-32.5,min(p[1],q[1])-1.0,p[2]],[32.5,max(p[1],q[1])+2.0,q[2]])
        zc=89.; yc=18+84.5*(1-(zc-20)/146.)+3
        box([-5,-1,zc-1],[-3,yc,zc+1]); box([-5,-3,zc-1],[-3,-1,BRD[0]+3])
        yr.append(([17,110],4.)); zr.append(([20,170],4.)); xs+=[-32.5,32.5,-5,-3]; zs+=[zc-1,zc+1]
    if post is not None:
        pt=1200. if posttop is None else posttop; yc=-(16+post+postd/2)
        pt=min(pt,ztop+250); pb=-150.
        P=X.AddMetal('post'); P.AddCylinder([0,yc,pb],[0,yc,pt],postd/2,priority=9)
        yr.append(([yc-postd/2,yc,yc+postd/2],4.)); xr.append(([-postd/2,postd/2],4.)); zs+=[pt,pb]
    if yagi:                                # parasitic elements for validation: (y, length)
        for y,l in yagi: box([-hw,y-hw,zf-l/2],[hw,y+hw,zf+l/2]); yr.append(([y-hw,y+hw],2.)); zs+=[zf-l/2,zf+l/2]
    if extra: extra(X,M,box,zs,xs,ys)
    if tube:
        D=X.AddMaterial('pvc',epsilon=er,kappa=tand*er*e0*w); D.AddCylindricalShell([0,0,0],[0,0,TUBE],15.,2.,priority=2)
        cap=min(TUBE,1e9); D.AddCylinder([0,0,cap],[0,0,cap+3],19,priority=2); zs+=[0,TUBE,TUBE+3]
        lim=[-16,-14,14,16]
    else: lim=[-12,12]
    s=sleeve if ant=='sleeve' else 0
    core=[-hw,hw]+([-s,s] if s else [])
    if s: sr_=(s-hw); xr.append(([-s,-hw,hw,s],sr_)); yr.append(([-s,-hw,hw,s],sr_))
    xr.append((sorted(set(lim+core+[v for v in xs if abs(v)<=16])),lat)); yr.append((sorted(set(lim+core+ys)),lat))
    far=[v for v in xs if abs(v)>16]
    for v in far: xr.append(([v-3,v],3.) if v<0 else ([v,v+3],3.))
    zs=sorted(set(round(z,4) for z in zs)); zlo,zhi=min(zs),max(zs)
    # z regions: fine near conductor ends, res elsewhere on the antenna/coax
    zr.append(([zf-6,zf+6],1.5))
    za=min(BRD[0] if board else zb-Ls, zb-(Ls if ant!='whip' else 0)); 
    if cell: za=CELL[0]
    main=[z for z in zs if za-1e-6<=z<=max(ztop,TUBE if tube else 0)+3+1e-6]
    # merge lines closer than 1 mm
    mm=[main[0]]
    for z in main[1:]:
        if z-mm[-1]>=.9: mm.append(z)
        elif z in(zf-gap/2,zf+gap/2,ztop): mm[-1]=z
    zr.append((mm,res)); 
    for z in zs:
        if z<za-1 or z>mm[-1]+1: zr.append(([z],res*2))
    xl=[min(r[0][0] for r in xr),max(r[0][-1] for r in xr)]; yl=[min(r[0][0] for r in yr),max(r[0][-1] for r in yr)]
    pad=z_pad+8*rmax
    gx=grade(xr,xl[0]-pad,xl[1]+pad,rmax);gy=grade(yr,yl[0]-pad,yl[1]+pad,rmax);gz=grade(zr,zlo-pad,zhi+pad,rmax)
    G.AddLine('x',gx);G.AddLine('y',gy);G.AddLine('z',gz)
    nb=F.CreateNF2FFBox(start=[gx[10],gy[10],gz[10]],stop=[gx[-11],gy[-11],gz[-11]],frequency=list(freqs))
    pr=[]
    if probe and coax:
        for i,z in enumerate(coax):
            p=X.AddProbe('ic%d'%i,p_type=1,norm_dir=2); p.AddBox([cx-hw-.9,cy-hw-.9,z],[cx+hw+.9,cy+hw+.9,z]); pr.append(z)
    p=X.AddProbe('if',p_type=1,norm_dir=2); p.AddBox([-hw-.9,-hw-.9,zf+6],[hw+.9,hw+.9,zf+6])
    d=np.diff(gx).min(),np.diff(gy).min(),np.diff(gz).min()
    ncell=len(gx)*len(gy)*len(gz)
    print(name,'cells',ncell,[len(v) for v in(gx,gy,gz)],'min',np.round(d,2),flush=True)
    F.Run(path,verbose=0,cleanup=False,numThreads=nthreads)
    f=np.unique(np.concatenate([np.linspace(780e6,960e6,181),np.array(freqs)])); port.CalcPort(path,f,ref_impedance=50)
    Z=port.uf_tot/port.if_tot; k=int(np.argmin(abs(f-F0)))
    s=np.abs((Z-50)/(Z+50)); r=dict(name=name,cells=ncell,Z=[Z[k].real,Z[k].imag],s11=20*np.log10(s[k]),mis=10*np.log10(1-s[k]**2))
    r['f']=(f/1e6).tolist(); r['ZR']=Z.real.tolist(); r['ZI']=Z.imag.tolist()
    b=f[20*np.log10(s)<-10]/1e6; r['bw10']=[b.min(),b.max()] if len(b) else None; r['fbest']=float(f[np.argmin(s)]/1e6)
    im=Z.imag; zc=[f[i]/1e6 for i in range(len(f)-1) if im[i]<0<=im[i+1]]; r['fres']=zc
    ph=np.arange(0,360,5.); th=np.arange(0,181,3.); cen=[0,0,zf*1e-3]
    res_=nb.CalcNF2FF(path,F0,th,ph,center=cen,read_cached=False)
    port.CalcPort(path,np.array([F0]),ref_impedance=50); Pa=float(np.real(port.P_acc[0])) if hasattr(port,'P_acc') else float(np.real(.5*port.uf_tot[0]*np.conj(port.if_tot[0])))
    U=res_.E_norm[0]**2/(2*376.73)          # W/sr at r=1 m
    GG=4*np.pi*U/Pa; r['eff']=float(res_.Prad[0]/Pa)
    i90=int(np.argmin(abs(th-90))); h=GG[i90]
    db=lambda v:float(10*np.log10(v))
    r.update(havg=db(h.mean()),hmin=db(h.min()),hmax=db(h.max()),peak=db(GG.max()),phi=ph.tolist(),hor=(10*np.log10(h)).tolist())
    r['elev']={'th':th.tolist(),'avg':(10*np.log10(GG.mean(1)+1e-9)).tolist()}
    r['real']=r['havg']+r['mis']
    # currents
    from openEMS.ports import UI_data
    try:
        I=UI_data(['if']+['ic%d'%i for i in range(len(pr))],path,np.array([F0])).ui_f_val; i0=abs(I[0][0]); r['coax_z']=[float(z) for z in pr]; r['coax_i']=[float(abs(v[0])/i0) for v in I[1:]]
    except Exception as e: r['coax_err']=repr(e)
    r['t']=time.time()-t0
    if not keep: shutil.rmtree(path,ignore_errors=True)
    json.dump(r,open(os.path.join(RUN,name+'.json'),'w'))
    print('%-22s Z=%6.1f%+6.1fj s11=%5.1f bw=%s fres=%s eff=%.2f hor avg/min/max %.2f/%.2f/%.2f peak %.2f real %.2f  icx %s %.0fs'%(name,*r['Z'],r['s11'],[round(v) for v in r['bw10']] if r['bw10'] else None,[round(v) for v in r['fres']],r['eff'],r['havg'],r['hmin'],r['hmax'],r['peak'],r['real'],[round(r['coax_i'][i],2) for i in (len(pr)//2,-1)] if r.get('coax_i') else '',r['t']),flush=True)
    return r
