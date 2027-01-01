"""Bluetooth antenna at 2.44 GHz on the real copper outline. Same axes as fullwave.py (x=kx-110, z=96.8+ky-100).
dv and dl lengthen the meander by 0.8 mm, so that it resonates near 2.45 GHz on the test board, as Ebyte tuned it."""
import os,sys,json,shutil,time
import numpy as np
from shapely.geometry import Polygon,box as sbox
from shapely.ops import unary_union
from CSXCAD import ContinuousStructure
from openEMS import openEMS
from fullwave import grade,RUN,CELL,TUBE
F0=2.44e9; YF,YB=-1.4,-3.0; W=lambda ky:96.8+ky-100
def copper(keep):
    c=json.load(open(os.path.join(RUN,'copper.json')));o={}
    for l in 'FB':
        g=unary_union([Polygon(p).buffer(0) for p in c[l]]).buffer(.3,join_style=2).buffer(-.3,join_style=2)  # close clearances
        if keep=='real': pass
        elif keep=='none': g=g.union(sbox(100.2,142,107,164))          # copper right under the antenna
        elif keep=='long': g=g.difference(sbox(99,133,106.3,170.5))    # keep-out 37 mm long instead of 20
        elif keep=='wide': g=g.difference(sbox(99,143,121,163).difference(sbox(106.3,147,118.3,159)))  # full width, only module copper left
        o[l]=g.simplify(.05)
    v=[(x,y) for x,y,n in c['vias'] if n=='GND']
    return o,v
def sim(name,keep='real',tube=False,cell=False,coax=False,wall=False,nthreads=2,board=True,fine=1.,dv=.8,dl=.8,freqs=(2.40e9,2.44e9,2.48e9)):
    t0=time.time();path=os.path.join(RUN,name);shutil.rmtree(path,ignore_errors=True)
    F=openEMS(EndCriteria=1e-4,NrTS=80000);F.SetGaussExcite(2.44e9,.9e9);F.SetBoundaryCond(['PML_8']*6)
    X=ContinuousStructure();F.SetCSX(X);G=X.GetGrid();G.SetDeltaUnit(1e-3);w=2*np.pi*F0;e0=8.854e-12
    M=X.AddMetal('pec');Cu=X.AddConductingSheet('cu',conductivity=4e7,thickness=35e-6)
    fr=X.AddMaterial('fr4',epsilon=4.3,kappa=.02*4.3*e0*w)
    if board:
        if keep=='ref':
            fr.AddBox([-8.95,YB,W(123)],[30,YF,W(183)],priority=2); g=sbox(106.9,123,140,183); cu={'F':g,'B':g}; via=[(107+i*3,y) for i in range(11) for y in(125,140,146,160,181)]
        else:
            fr.AddBox([-10,YB,W(100)],[10,YF,W(200)],priority=2); cu,via=copper(keep)
        for l,y in(('F',YF),('B',YB)):
            g=cu[l]
            for q in (g.geoms if hasattr(g,'geoms') else [g]):
                if q.area<.5: continue
                # holes: subtract by splitting into pieces without holes
                cx=[q] if not q.interiors else [p for p in slabs(q)]
                for p in cx:
                    xy=np.array(p.exterior.coords[:-1]);  # AddPolygon normal y expects (z,x)
                    Cu.AddPolygon([ [W(v) for v in xy[:,1]],[v-110 for v in xy[:,0]] ],1,y,priority=10)
        for x,y in via: M.AddBox([x-110-.7,YB,W(y)-.7],[x-110+.7,YF,W(y)+.7],priority=9)
    # module: 0.8 mm board, ground under the shield, shield can, meander
    X0=101.05-110; mx=lambda v:X0+v; mz=lambda u:W(159.)-u; yt=YF+.8
    fr.AddBox([mx(0),YF,mz(12)],[mx(17.2),yt,mz(0)],priority=3)
    Cu.AddBox([mx(5.95),YF,mz(11.65)],[mx(17),YF,mz(.35)],priority=10)
    M.AddBox([mx(5.95),YF,mz(11.65)],[mx(17),yt+1.6,mz(.35)],priority=9)
    def tr(u0,u1,v0,v1): Cu.AddBox([mx(v0),yt,mz(u1)],[mx(v1),yt,mz(u0)],priority=12)
    for t in [(.2,1.05,3.55+dl,3.95+dl),(.65,1.05,.75,3.95+dl),(.65,2.9,.75,1.2),(2.5,2.9,.75,3.35+dv),(2.5,4.5,2.95+dv,3.35+dv),(4.1,4.5,.75,3.35+dv),(4.1,6.5,.75,1.2),
              (6.1,6.5,.75,3.35+dv),(6.1,8.1,2.95+dv,3.35+dv),(7.7,8.1,.75,3.35+dv),(7.7,11.65,.75,1.2),(9.3,9.7,.75,5.35),(10.8,11.65,.75,5.95)]: tr(*t)
    P=F.AddLumpedPort(1,50,[mx(5.35),yt,mz(9.7)],[mx(5.95),yt,mz(9.3)],'x',1.0,priority=20)
    f_=.45/fine
    xr=[(sorted(mx(v) for v in(0,.75,1.2,2.95+dv,3.35+dv,3.55+dl,3.95+dl,5.35,5.95)),f_*1.5),([mx(5.95),mx(17.2),10.],1.2)]
    zr=[(sorted(mz(u) for u in(0,.65,1.05,2.5,2.9,4.1,4.5,6.1,6.5,7.7,8.1,9.3,9.7,10.8,11.65,12)),f_*1.5),([W(100),W(140)],2.),([W(140),mz(12)],1.2),([mz(0),W(170)],1.2),([W(170),W(200)],2.)]
    yr=[([YB,YB+.8,YF,yt],.8),([yt,yt+.8,yt+1.6],.8)]
    if not board: zr=zr[:1]
    if keep=='ref': xr.append(([10,30],2.))
    if keep=='wide' or board: xr.append(([-10,mx(0)],.6))
    if cell:
        M.AddCylinder([0,0,CELL[0]],[0,0,CELL[1]],10.5,priority=10);M.AddBox([3,-3,CELL[1]],[5,-1,W(100)+1],priority=9);zr.append((list(CELL),4.));yr.append(([-10.5,10.5],2.))
    if tube:
        pv=X.AddMaterial('pvc',epsilon=3.,kappa=.015*3*e0*w)
        pv.AddCylindricalShell([0,0,0],[0,0,400],15.,2.,priority=1);xr.append(([-16,-14,14,16],2.));yr.append(([-16,-14,14,16],2.))
    if wall: pass
    if coax:                       # coax from the 868 socket, looped back down past the meander then up
        z1=W(192);M.AddBox([-6,YF,z1-2],[-4,3,z1],priority=9)
        if coax=='up': M.AddBox([-6,1,z1],[-4,3,z1+120],priority=9); zr.append(([z1-2,z1+120],4.))
        else:                      # badly dressed: lies along the module, 3 mm in front of the meander
            M.AddBox([-8,3,W(140)],[-6,5,z1+100],priority=9); M.AddBox([-8,1,z1-2],[-4,5,z1],priority=9); zr.append(([z1-2,z1+100],4.)); yr.append(([1,3,5],1.))
        xr.append(([-6,-4],1.))
    rm=6.; allx=[v for r in xr for v in r[0]];ally=[v for r in yr for v in r[0]];allz=[v for r in zr for v in r[0]];pad=35+8*rm
    # merge lines closer than .3
    def clean(rs): return rs
    gx,gy,gz=[thin(grade(r,min(a)-pad,max(a)+pad,rm),.3) for r,a in((xr,allx),(yr,ally),(zr,allz))]
    G.AddLine('x',gx);G.AddLine('y',gy);G.AddLine('z',gz)
    nb=F.CreateNF2FFBox(start=[gx[10],gy[10],gz[10]],stop=[gx[-11],gy[-11],gz[-11]],frequency=list(freqs))
    print(name,'cells',len(gx)*len(gy)*len(gz),(len(gx),len(gy),len(gz)),np.diff(gx).min(),np.diff(gy).min(),np.diff(gz).min(),flush=True)
    F.Run(path,verbose=0,numThreads=nthreads)
    f=np.linspace(1.8e9,3.1e9,261);P.CalcPort(path,f,ref_impedance=50);Z=P.uf_tot/P.if_tot;s=abs((Z-50)/(Z+50));k=int(np.argmin(abs(f-F0)))
    r=dict(name=name,f=(f/1e9).tolist(),ZR=Z.real.tolist(),ZI=Z.imag.tolist(),s11=(20*np.log10(s)).tolist(),fbest=float(f[np.argmin(s)]/1e9),mis=float(10*np.log10(1-s[k]**2)),eff={})
    th=np.arange(0,181,5.);ph=np.arange(0,360,10.)
    for q in freqs:
        P.CalcPort(path,np.array([q]),ref_impedance=50);Pa=float(np.real(.5*P.uf_tot[0]*np.conj(P.if_tot[0])))
        n=nb.CalcNF2FF(path,q,th,ph,center=[0,0,.15]);r['eff'][str(q/1e9)]=float(n.Prad[0]/Pa)
        if q==F0:
            g=4*np.pi*n.E_norm[0]**2/(2*376.73)/Pa;r['peak']=float(10*np.log10(g.max()));r['h_av']=float(10*np.log10(g[18].mean()));r['h_min']=float(10*np.log10(g[18].min()))
    r['t']=time.time()-t0;json.dump(r,open(os.path.join(RUN,name+'.json'),'w'));shutil.rmtree(path,ignore_errors=True)
    print('BT %-14s Z=%.0f%+.0fj fbest=%.3f s11=%.1f mis=%.2f eff=%s peak %.1f havg %.1f hmin %.1f %.0fs'%(name,Z[k].real,Z[k].imag,r['fbest'],min(r['s11']),r['mis'],[round(v,2) for v in r['eff'].values()],r['peak'],r['h_av'],r['h_min'],r['t']),flush=True)
def slabs(q):
    x0,y0,x1,y1=q.bounds;cuts=sorted({y0,y1}|{(h.bounds[1]+h.bounds[3])/2 for h in map(Polygon,q.interiors)});out=[]
    for a,b in zip(cuts,cuts[1:]):
        g=q.intersection(sbox(x0-1,a,x1+1,b))
        for p in(g.geoms if hasattr(g,'geoms') else [g]):
            if p.geom_type=='Polygon' and p.area>.01: out+=[p] if not p.interiors else [Polygon(p.exterior)]
    return out
def thin(v,d):
    o=[v[0]]
    for a in v[1:]:
        if a-o[-1]>=d: o.append(a)
    return np.array(o)
CASES={'bluetooth-test-board':dict(keep='ref'),'bluetooth-board':dict(),'bluetooth-long-keepout':dict(keep='long'),'bluetooth-node':dict(tube=True,cell=True,coax='up'),
  'bluetooth-coax-near':dict(tube=True,cell=True,coax='bad'),'bluetooth-copper-under':dict(keep='none')}
if __name__=='__main__':
    for n in sys.argv[1:] or CASES: sim(n,**CASES[n])
