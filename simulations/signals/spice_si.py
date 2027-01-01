"""ngspice transient of the 5-line SPI bus. 100 ohm is at the nRF end (RN1) as on the board."""
import json,subprocess,numpy as np,os,sys
os.makedirs('sp',exist_ok=True)
R=json.load(open('rlgc.json'))
BUS=[k for k in R if k.startswith('bus5 (')][0];NOP=[k for k in R if 'no plane' in k][0]
N=['miso','mosi','sck','nss','busy'];LEN=dict(miso=17.7,mosi=19.3,sck=21.2,nss=23.0,busy=27.8)
DRV={ # name:(Rout ohm, 0-100% ramp ns)  - nRF side
 'S0S1':(133,5.0),   # IOH 3 mA typ at 0.4 V -> 133 ohm (datasheet); ramp assumed
 'H0H1':(40,6.2),    # tHRF 4 ns 20-80 % at 12 pF (datasheet)
 'E0E1':(15,1.4)}    # tERF 0.9 ns 20-80 % at 12 pF (datasheet); not available on P1
LR=(40,1.0)          # LR2021 outputs: <=132 ohm guaranteed (2.5 mA at 0.33 V); 40 ohm / 1 ns assumed, pessimistic
def deck(drv,rs,f,cin=5e-12,plane=True,length=None,active='write',tstop=None,name='x',lr=LR):
    M=R[BUS if plane else NOP];C=np.array(M['C']);L=np.array(M['L'])
    lm=(length or 21.0)*1e-3;ns=5 if not length else 40;d=lm/ns
    ro,tr=drv;T=1e9/f;tstop=tstop or 3*T
    o=['* spi','.options reltol=1e-4 method=gear']
    def pulse(nm,node,delay,per,width,r,t,inv=False):
        a,b=(3.3,0) if inv else (0,3.3)
        o.append(f'V{nm} {nm}_s 0 PULSE({a} {b} {delay}n {t}n {t}n {width-t}n {per}n)');o.append(f'R{nm}d {nm}_s {node} {r}')
    # nrf-side node *_a (pad), after RN1 *_0 ; LR side *_e (pin)
    if active=='write':
        pulse('sck','sck_a',10+T/2,T,T/2,ro,tr); pulse('mosi','mosi_a',10,2*T,T,ro,tr)
        o+=[f'Rmiso_d miso_e 0 {lr[0]}']
    elif active=='read':
        pulse('sck','sck_a',10+T/2,T,T/2,ro,tr); o+=[f'Rmosi_d mosi_a 0 {ro}']
        pulse('miso','miso_e',10+18,2*T,T,lr[0],lr[1])     # tCLDO max 18 ns after SCK fall
    o+=['Vq q 0 3.3',f'Rnss_d nss_a 0 {ro}',f'Rbusy_d busy_e 0 {lr[0]}']
    for i,n in enumerate(N):
        s=100 if n=='busy' and False else (rs if n!='busy' else 0)
        o+=[f'Cpad_{n} {n}_a 0 1p',f'Lm1_{n} {n}_a {n}_b 4n',f'Cm1_{n} {n}_b 0 1p',f'Rs_{n} {n}_b {n}_0 {max(s,0.01)}',
            f'Lm2_{n} {n}_{ns} {n}_e 5n',f'Cm2_{n} {n}_{ns} 0 1p',f'Cin_{n} {n}_e 0 {cin}']
    for k in range(ns):
        for i,n in enumerate(N):
            o.append(f'L{n}{k} {n}_{k} {n}_{k+1} {L[i,i]*d}')
            o.append(f'Cg{n}{k} {n}_{k+1} 0 {C[i].sum()*d}')
            for j in range(i+1,5):
                m=N[j];o.append(f'K{n}{m}{k} L{n}{k} L{m}{k} {L[i,j]/np.sqrt(L[i,i]*L[j,j])}');o.append(f'C{n}{m}{k} {n}_{k+1} {m}_{k+1} {-C[i,j]*d}')
    sv=['sck_a','sck_e','mosi_a','mosi_e','miso_e','miso_a','nss_e','busy_a']
    o+=[f'.tran 0.05n {tstop+20}n 0 0.05n','.control','run','set wr_singlescale','set wr_vecnames',f'wrdata sp/{name}.txt '+' '.join(f'v({s})' for s in sv),'.endc','.end']
    open(f'sp/{name}.cir','w').write('\n'.join(o))
    r=subprocess.run(['ngspice','-b',f'sp/{name}.cir'],capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1'})
    try:h=open(f'sp/{name}.txt').readline().split();a=np.loadtxt(f'sp/{name}.txt',skiprows=1);d={x.replace('v(','').replace(')',''):a[:,i] for i,x in enumerate(h)}
    except Exception as e: print(r.stdout[-800:],r.stderr[-800:]);raise
    return d
def cross(t,v,lv,rise):
    s=(v[:-1]<lv)&(v[1:]>=lv) if rise else (v[:-1]>lv)&(v[1:]<=lv)
    i=np.where(s)[0];return t[i]+(lv-v[i])/(v[i+1]-v[i])*(t[i+1]-t[i])
def meas(d,f,mode='write'):
    t=d['time']*1e9;m={}
    for n in ('sck_e','mosi_e') if mode=='write' else ('sck_e','miso_a'):
        v=d[n];m[n+'_over']=v.max()-3.3;m[n+'_under']=-v.min();r=cross(t,v,.99,1);u=cross(t,v,2.31,1)
        # number of threshold recrossings (ringback)
        m[n+'_x']=len(cross(t,v,1.65,1))
        r=r[r<u[-1]] ;m[n+'_tr']=float(np.median(u[:len(r)]-r[:len(u)]))
    for n in ('nss_e','busy_a','miso_a') if mode=='write' else ('nss_e','busy_a'): m[n+'_xt']=float(np.abs(d[n]).max())
    T=1e9/f
    if mode=='write':
        up=cross(t,d['sck_e'],1.65,1);mt=np.sort(np.r_[cross(t,d['mosi_e'],2.31,1),cross(t,d['mosi_e'],.99,0)])
        m['setup']=min((u-mt[mt<u].max()) for u in up if (mt<u).any())
        # hold: next start of data change (leaving valid) after sck high threshold
        mv=np.sort(np.r_[cross(t,d['mosi_e'],.99,1),cross(t,d['mosi_e'],2.31,0)]);uh=cross(t,d['sck_e'],2.31,1)
        m['hold']=min(mv[mv>u].min()-u for u in uh if (mv>u).any())
        dn=cross(t,d['sck_e'],2.31,0);m['tCH']=min(dn[dn>u].min()-u for u in uh if (dn>u).any())
    else:
        # sample at nRF rising SCK (pad, ideal edge = 10+T/2+kT)
        mt=np.sort(np.r_[cross(t,d['miso_a'],2.31,1),cross(t,d['miso_a'],.99,0)]);e=10+T/2+T*np.arange(1,3);s=cross(t,d['sck_e'],.99,0)
        # real budget: SCK low at LR pin + 18 ns + MISO path delay
        src=10+18; path=float(mt[0]-src); sckd=float(s[0]-(10+T)); m['sck_delay']=sckd;m['miso_path']=path
        m['miso_setup']=T/2-sckd-18-path
    return m
if __name__=='__main__':
    res=[]
    for f in (4e6,8e6,16e6):
        for dn in DRV:
            for rs in (100,0):
                for mode in ('write','read'):
                    nm=f'{dn}_{rs}_{int(f/1e6)}_{mode}'
                    m=meas(deck(DRV[dn],rs,f,active=mode,name=nm),f,mode);res.append(dict(case=nm,**{k:round(float(v),3) for k,v in m.items()}));print(json.dumps(res[-1]),flush=True)
    for nm,k in {'CTRL_noplane_E0E1_0_8_write':dict(plane=False)}.items():
        p=nm.split('_');dn=[x for x in p if x in DRV][0];i=p.index(dn);f=float(p[i+2])*1e6
        m=meas(deck(DRV[dn],float(p[i+1]),f,name=nm,**k),f);res.append(dict(case=nm,**{a:round(float(v),3) for a,v in m.items()}));print(json.dumps(res[-1]),flush=True)
    json.dump(res,open('spice.json','w'),indent=1)
