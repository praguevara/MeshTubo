"""Budgets: in-channel interference at 869.618 MHz, radiated emission, 22 dBm into board nets. Makes plots."""
import json,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
rng=np.random.default_rng(1);cx=np.array([1,1j]);FC=869.618e6;BW=62.5e3
dB=lambda x:10*np.log10(x)
L=lambda n:json.load(open(f'em/{n}.json'))
tx=L('whip_tx_cable');Zf=np.array(tx['f']);S=np.array(tx['S11']).reshape(-1,2)@cx;Zin=140*(1+S)/(1-S);Z869=np.interp(FC,Zf,Zin.real).clip(0)+1j*np.interp(FC,Zf,Zin.imag)
def coup(n):
    o=L(n);f=np.array(o['f']);S12=(np.array(o['S12'])**2).reshape(-1,2).sum(1);S22=(np.array(o['S22'])**2).reshape(-1,2).sum(1)
    s=np.interp(FC,f,S12);m=np.interp(FC,f,S22);return s,s/(1-m)
print('Zin of clock line at 869.6 MHz',np.round(Z869,1))
C={}
for n in('whip','dip','whip_noplane'):
    s,m=coup(n);C[n]=m;print(f'{n}: S21 {dB(s):.1f} dB, antenna matched {dB(m):.1f} dB')
KI=lambda n:C[n]*abs(140+Z869)**2/(8*140)       # W at antenna per (A peak)^2
# --- random SPI spectrum: exact Fourier sum over linear ramps
def psd_rms(edges_t,dv,tr,T,f=FC,bw=BW):
    ff=f+np.linspace(-bw/2,bw/2,126);X=np.zeros(len(ff),complex)
    for k,q in enumerate(ff): X[k]=(dv*np.exp(-2j*np.pi*q*edges_t)).sum()*min(1,1/(np.pi*q*tr))/(2j*np.pi*q)
    return np.sqrt(2*np.mean(abs(X)**2)/T*bw)     # V rms in bw, averaged over T; edge envelope used so a lucky sinc null cannot flatter a case
def nrz(rate,T,A=3.3):
    n=int(T*rate);b=rng.integers(0,2,n);d=np.diff(np.r_[0,b]);k=np.nonzero(d)[0];return k/rate,d[k]*A
def clk(f0,T,byte=8,gap=2):  # bytes with idle gap (bit times)
    n=int(T*f0/(byte+gap));t=(np.arange(n)[:,None]*(byte+gap)+np.arange(byte)).ravel()/f0
    e=np.r_[t,t+.5/f0];return e,np.r_[np.full(len(t),3.3),np.full(len(t),-3.3)]
T=2e-3
# name: rate, ramp ns, R, kind
cases=[('SPI data in, LR2021 driver, 1 ns edge (assumed), no R near driver',4e6,1.0,40,nrz),
 ('SPI data out, high drive H0H1 + 100 R',4e6,6.2,140,nrz),('SPI clock, H0H1 + 100 R',4e6,6.2,140,clk),
 ('SPI clock+data, standard drive S0S1 + 100 R',4e6,5.0,233,nrz),
 ('Bad case: 0.9 ns extra drive, no 100 R (not possible on P1)',4e6,1.4,15,nrz),
 ('UART 115200, S0S1',115200,5.0,133,nrz),('I2C 100 kHz, 20 ns fall',1e5,20.,40,nrz)]
N0=dB(1.380649e-23*290*BW*1e3)+6;print(f'noise in 62.5 kHz with 6 dB NF: {N0:.1f} dBm')
rows=[]
for nm,r,tr,R,k in cases:
    e,d=k(r,T if r>1e6 else 20e-3);v=np.mean([psd_rms(e,d,tr*1e-9,T if r>1e6 else 20e-3)**2 for _ in range(1)])**.5
    I2=2*v*v/abs(R+Z869)**2    # peak^2 equiv
    p={n:dB(I2*KI(n)*1e3) for n in C};rows.append((nm,v,p));
    print(f'{nm:68s} {v*1e6:8.2f} uV rms in channel | whip {p["whip"]:.0f} dip {p["dip"]:.0f} noplane {p["whip_noplane"]:.0f} dBm | noise rise while active, whip {dB(1+10**((p["whip"]-N0)/10)):.1f} dB')
# clock harmonics (CW)
for fh in(868e6,872e6):
    n=fh/4e6;V=2*3.3/np.pi/n*abs(1/(np.pi*fh*6.2e-9)); p=dB((V/abs(140+Z869))**2*KI('whip')*1e3);print(f'SCK harmonic {fh/1e6:.0f} MHz (n={n:.0f}) at antenna <= {p:.0f} dBm CW, {abs(fh-FC)/1e6:.2f} MHz off')
# --- reverse: 22 dBm
for n in('whip','dip'):
    P=10**2.2*1e-3*C[n];Voc=np.sqrt(8*140*P);print(f'22 dBm -> {n}: {dB(P*1e3):.1f} dBm into clock line, open-circuit about {Voc:.2f} V peak')
# --- emission
E=json.load(open('nec_emi.json'));fe=np.array(E['f'])
h=np.arange(8,251)*4e6
def Eh(drv,mod):
    tr,R=drv;V=2*3.3/np.pi/(h/4e6)*np.minimum(1,1/(np.pi*h*tr*1e-9))
    Zx=np.interp(h,Zf,Zin.imag);I=V/abs(R+1j*Zx)
    if mod=='oe':
        P=np.interp(h,tx['fs'][:-1],tx['Prad_over_Pavs'][:-1])/(8*140);D=np.interp(h,tx['fs'][:-1],np.maximum(tx['Dmax'][:-1],1.5));k=np.sqrt(30*P*D)/3*abs(140+1j*Zx)
    else: k=np.exp(np.interp(h,fe,np.log(E[mod])))
    return 20*np.log10(k*I/np.sqrt(2)*1e6)+5     # +5 dB ground reflection
lim=np.where(h<230e6,40,47)
em={}
for nm,d,m in(('H0H1+100R, 0.5 m panel lead',(6.2,140),'cable'),('S0S1+100R, 0.5 m panel lead',(5.,233),'cable'),('MISO 1 ns/40R, panel lead',(1.,40),'cable'),('E0E1 no R, panel lead',(1.4,15),'cable'),('E0E1 no R, ground cut under track (control)',(1.4,15),'noplane'),('H0H1+100R ground cut',(6.2,140),'noplane')):
    y=Eh(d,m);em[nm]=y;i=np.argmax(y-lim);print(f'{nm:46s} worst margin {-(y-lim)[i]:.0f} dB at {h[i]/1e6:.0f} MHz ({y[i]:.0f} dBuV/m @3 m)')
y=Eh((6.2,140),'oe');g=h>450e6;i=np.argmax((y-lim)[g]);print('openEMS check, H0H1+100R, >450 MHz: worst margin %.0f dB at %.0f MHz'%(-(y-lim)[g][i],h[g][i]/1e6))
# ================= plots
INK,INK2,GR='#191919','#666666','#e4e4e4';c1,c2,c3='#257de0','#f47230','#00b894'
plt.rcParams.update({'font.size':10,'text.color':INK,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'axes.edgecolor':GR,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':GR,'grid.linewidth':.6,'axes.axisbelow':True,'legend.frameon':False,'axes.titlelocation':'left','axes.titlesize':11})
def ld(n,c):
    H=open(f'sp/{n}.txt').readline().split();a=np.loadtxt(f'sp/{n}.txt',skiprows=1);return a[:,0]*1e9,a[:,H.index(c)]
fig,ax=plt.subplots(3,1,figsize=(8.5,9),sharex=True)
for a in ax:a.set_axisbelow(True)
A=ax[0]
for n,c,l in(('S0S1_100_4_write',c1,'As built: standard drive + 100 Ω'),('E0E1_0_4_write',c2,'Fastest drive, no 100 Ω')):
    t,v=ld(n,'v(sck_e)');A.plot(t-135,v,color=c,lw=2,label=l)
A.set_title('Clock at the radio pin, 21 mm track');A.legend(loc='center right');A.set_ylabel('V')
A=ax[1]
for n,c,l in(('S0S1_100_4_write',c1,'As built'),('E0E1_0_4_write',c2,'Fastest drive, no 100 Ω')):
    t,v=ld(n,'v(nss_e)');A.plot(t-135,v,color=c,lw=2,label=l)
A.axhline(.99,color=INK2,ls='--',lw=1);A.text(24.8,1.03,'logic-low limit 0.99 V',ha='right',color=INK2);A.set_ylim(-.8,1.4);A.legend(loc='lower right');A.set_title('Noise coupled onto NSS (held low)');A.set_ylabel('V')
A=ax[2]
for n,c,l in(('line500mm_S0S1_100',c1,'Standard drive + 100 Ω'),('line500mm_E0E1_0',c2,'Fastest drive, no 100 Ω')):
    a=np.loadtxt(f'sp/{n}.txt',skiprows=1);A.plot(a[:,0]*1e9-10,a[:,1],color=c,lw=2,label=l)
A.axhline(2.31,color=INK2,ls='--',lw=1);A.text(24.8,2.36,'logic-high limit 2.31 V',ha='right',color=INK2);A.legend(loc='lower right')
A.set_title('Check on the method: a 50 cm line does ring and can clock twice');A.set_ylabel('V');A.set_xlabel('time from clock edge, ns');A.set_xlim(-2,25)
fig.tight_layout();fig.savefig('waveforms.png',dpi=130)
fig,A=plt.subplots(figsize=(9.5,4.6));yy=np.arange(len(rows))[::-1]
lab=['Data in (radio drives, 1 ns edge assumed)','Data out, high drive + 100 Ω','Clock, high drive + 100 Ω','Data, standard drive + 100 Ω','Fastest drive, no 100 Ω (not possible here)','UART 115200','I2C 100 kHz']
for y,(nm,v,p) in zip(yy,rows):
    lo,hi=p['dip'],p['whip'];lo,hi=min(lo,hi),max(lo,hi)
    A.plot([lo,hi],[y,y],color=c1,lw=6,solid_capstyle='round',label='antenna 50 mm away to antenna on the board end' if y==yy[0] else None);A.plot(p['whip_noplane'],y,'o',color=c2,ms=8,label='control: ground removed around SPI' if y==yy[0] else None)
    A.text(hi+1.2,y+.16,f'{hi:.0f}',fontsize=9,color=INK2)
A.axvline(N0,color=INK,lw=1.2);A.text(N0-.8,6.62,f'receiver noise {N0:.0f} dBm',fontsize=9,ha='right')
A.set_yticks(yy,lab);A.set_xlabel('dBm in 62.5 kHz at 869.618 MHz, only while the bus is running');A.set_ylim(-.6,7);A.set_title('Bus noise reaching the 868 MHz antenna (upper estimate: straight-line edges)',x=-.42);A.grid(axis='y',visible=False);A.legend(loc='upper center',bbox_to_anchor=(.35,-.13),ncol=2);fig.tight_layout();fig.savefig('receiver.png',dpi=130)
fig,A=plt.subplots(figsize=(8.5,4.8));fm=h/1e6
for n,c,l in(('S0S1+100R, 0.5 m panel lead',c1,'As built'),('E0E1 no R, panel lead',c3,'Fastest drive, no 100 Ω'),('E0E1 no R, ground cut under track (control)',c2,'Same, ground cut under the track (control)')): A.plot(fm,em[n],color=c,lw=2,label=l)
A.step(fm,lim,color=INK,lw=1.4,where='mid');A.text(33,42,'EN 55032 class B limit, 3 m',fontsize=9);A.set_xscale('log');A.set_xticks([30,50,100,200,500,1000],['30','50','100','200','500','1000']);A.minorticks_off();A.set_xlim(30,1000)
A.set_ylim(-40,90);A.set_xlabel('MHz');A.set_ylabel('dBµV/m at 3 m');A.set_title('Radiated level of a non-stop 4 MHz clock, with 0.5 m panel lead (envelope)');A.legend(loc='lower left',bbox_to_anchor=(0,0));fig.tight_layout();fig.savefig('emissions.png',dpi=130)
