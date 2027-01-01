"""Wire-grid MoM (NEC2). Validation dipole, then: RF from the board's own 22 dBm transmitter on
thermistor leads / panel lead, and radiation from common-mode drive of the leads."""
import numpy as np,PyNEC as N,json
C=299.792458
class M:
    def __init__(s): s.c=N.nec_context();s.g=s.c.get_geometry();s.t=0;s.ld=[]
    def w(s,a,b,r=.3,n=None,mx=8.):
        a=np.array(a,float);b=np.array(b,float);L=np.linalg.norm(b-a);n=n or max(1,int(np.ceil(L/mx)));s.t+=1
        s.g.wire(s.t,n,*(a/1e3),*(b/1e3),r/1e3,1.,1.);return s.t
    def board(s,px=5,py=5):
        for x in np.arange(0,20.1,px):
            for y in np.arange(0,100,py): s.w((x,y,0),(x,y+py,0),n=1)
        for y in np.arange(0,100.1,py):
            for x in np.arange(0,20,px): s.w((x,y,0),(x+px,y,0),n=1)
    def go(s,f,ex,loads=()):
        s.c.geometry_complete(0);s.c.gn_card(-1,0,0,0,0,0,0,0)
        for t,seg,R,Cp in loads:   # parallel RC
            s.c.ld_card(1,t,seg,seg,R,0.,Cp) if Cp else s.c.ld_card(0,t,seg,seg,R,0.,0.)
        s.c.fr_card(0,1,f,0);s.c.ex_card(0,ex[0],ex[1],0,1.,0,0,0,0,0);s.c.rp_card(0,19,24,0,5,0,0,0.,0.,10.,15.,0.,0.)
        ip=s.c.get_input_parameters(0);Z=ip.get_impedance()[0]
        sc=s.c.get_structure_currents(0);T=np.array(sc.get_current_segment_tag());I=np.array(sc.get_current())
        G=np.array(s.c.get_radiation_pattern(0).get_gain()).max()
        return Z,G,T,I
def P(Z,V=1.): return .5*(V/Z).real*V
if __name__=='__main__':
    out={}
    m=M();t=m.w((0,-82,0),(0,82,0),r=.5,n=31);Z,G,_,_=m.go(868.,(t,16));print('validation: half-wave dipole Z=%s G=%.2f dBi (theory ~73+j42 at L=0.5 lambda, 2.15 dBi)'%(np.round(Z,1),G))
    P22=10**(22/10)*1e-3
    for whip,lab in((True,'whip on board end'),(False,'dipole 50 mm away')):
        for Lth in (40,60,80,100,150):
            m=M();m.board()
            if whip: ta=m.w((5,100,0),(5,182,0),r=.5,n=21);seg=1
            else: ta=m.w((10,-13,50),(10,151,50),r=.5,n=31);seg=16
            # thermistor pair, leaves board at y=15, up then along the cell (+y), 2 mm apart
            a=[];z0=1.6
            tg=m.w((10,15,0),(10,15,8),n=2)
            m.w((10,15,8),(10,15+Lth,8),n=max(3,Lth//8));
            tb=m.w((10,15+Lth,8),(8.,15+Lth,8),n=1)       # bead 10k
            m.w((8.,15+Lth,8),(8.,15,8),n=max(3,Lth//8));
            tp=m.w((8.,15,8),(8.,15,2),n=1); 
            m.w((8.,15,2),(5,15,0),n=1)  # TS pin load segment is tp
            Z,G,T,I=m.go(869.6,(ta,seg),[(tb,1,1e4,0),(tp,1,1e4,8e-12)])
            Pin=P(Z);i=I[T==tp][0]*np.sqrt(P22/Pin);Zl=1/(1/1e4+2j*np.pi*869.6e6*8e-12)
            v=abs(i*Zl);out[f'{lab} TH {Lth}']=v;print(lab,'leads',Lth,'mm: Zin',np.round(Z,0),'V at TS pin (peak, 8 pF) %.2f V; i=%.1f mA'%(v,abs(i)*1e3))
    json.dump(out,open('nec_ts.json','w'))
