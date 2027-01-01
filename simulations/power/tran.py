"""ngspice transmit-burst transients. Battery only (night)."""
import subprocess,numpy as np,json
from net33 import rail
LDO='''* LDO behavioural: output R 63m + L 100n fitted to datasheet fig 5-51/5-53; dropout 75mV+80mohm; Ilim 0.52; no sink
Bd 0 il V={VX}
'''
def netlist(Vc,Rcell,Rfuse=.132,Rprot=.054,Rfet=.115,Itx=1.15,tr=10e-6,Imcu=.010,vt=3.075,vh=.075,tstop=4e-3,ton=2e-3,uvlo=True,extra=''):
    fet=f'S1 bat sysx ctl 0 fet ON\n.model fet SW(vt={vt} vh={vh} ron={Rfet} roff=1meg)\nRf bat ctl 1k\nCf ctl 0 60n' if uvlo else f'R1 bat sysx {Rfet}'
    return f'''* burst
Vcell c0 0 {Vc}
Rcell c0 c1 {Rcell}
Rw c1 c2 {{0.060+{Rfuse}+{Rprot}+0.020}}
Lw c2 bat 0.3u
C5 bat b5 7.4u
R5 b5 0 5m
{fet}
Rs sysx sys 0.0127
C2 sys s2 7.2u
R2 s2 0 5m
* LDO
Bx x 0 V=0.5*(3.301+V(sys)-0.075-0.017*I(Vm)-sqrt((3.301-V(sys)+0.075+0.017*I(Vm))^2+2e-5))
Rq x y 5m
Cq y 0 2u
Rl y y1 58m
Ll y1 y2 100n
Rd y2 y3 1m
Vm y3 out 0
Bin sys 0 I=I(Vm)
{rail(extra=extra)}
Bmcu mcu 0 I={Imcu}*0.5*(1+tanh((V(mcu)-1.65)/.03))
* radio: datasheet fig 1-8 current vs supply, x margin
Vt tx 0 PULSE(0 1 0.5m {tr} {tr} {ton} 1)
Brad rad 0 I=(0.002+V(tx)*{Itx}*(0.100+0.033*(3.3-V(rad))))*0.5*(1+tanh((V(rad)-1.7)/.03))
.ic v(sys)={Vc-.02} v(bat)={Vc-.01} v(ctl)={Vc-.01}
.options method=gear reltol=5e-4 itl4=200 abstol=1e-9 vntol=1e-5
.control
tran 0.2u {tstop} 0 0.5u
wrdata results/tr.txt v(rad) v(mcu) v(sys) v(bat) i(Vm)
.endc
.end
'''
def run(**k):
    n=netlist(**k)
    for m in ('method=gear reltol=5e-4','method=trap reltol=1e-3','method=gear reltol=2e-3 chgtol=1e-12','method=trap reltol=3e-3 trtol=1'):
        open('results/tr.cir','w').write(n.replace('method=gear reltol=5e-4',m)); r=subprocess.run(['ngspice','-b','results/tr.cir'],capture_output=True,text=True)
        d=np.loadtxt('results/tr.txt')
        if d[-1,0]>.99*k.get('tstop',4e-3): return d[:,0],d[:,[1,3,5,7,9]]
    raise RuntimeError((k,d[-1,0],r.stderr[-200:]))
if __name__=='__main__':
    # LDO model against the datasheet: 1 uF, 1->300 mA in 1 us => -48 mV ; in 200 ns => -90 mV
    for tr,ds in ((1e-6,48),(200e-9,90)):
        s=f'''*
Vr x 0 3.3
R1 x a 63m
L1 a o 100n
C1 o e 1u
R2 e 0 5m
I1 o 0 PULSE(1m 300m 5u {tr} 1u 1 2)
.control
tran 10n 30u 0 10n
wrdata results/l.txt v(o)
.endc
.end'''
        open('results/l.cir','w').write(s); subprocess.run(['ngspice','-b','results/l.cir'],capture_output=True); d=np.loadtxt('results/l.txt'); print('CHECK LDO model edge %g s: dip %.0f mV, datasheet ~%d mV; settled %.0f mV (ds 19 max load reg)'%(tr,(3.3-d[:,1].min())*1e3,ds,(3.3-d[-1,1])*1e3))
    rows=[];W={}
    for nm,Rc in (('warm',.035),('cold -5C',.120)):
        for V in (4.05,3.6,3.4,3.2,3.1,3.0):
            t,d=run(Vc=V,Rcell=Rc); on=(t>1.5e-3)&(t<2.4e-3); pre=(t>.3e-3)&(t<.49e-3)
            q=dict(cell=V,case=nm,rad0=d[pre,0].mean(),rad_min=d[(t>.5e-3)&(t<2.4e-3),0].min(),rad_ss=d[on,0].mean(),mcu_min=d[(t>.5e-3)&(t<2.4e-3),1].min(),bat=d[on,3].mean(),I=d[on,4].mean(),dropped=bool(d[on,2].mean()<2.5))
            rows.append(q); W[(nm,V)]=(t,d); print({k:(round(float(v),3) if not isinstance(v,(str,bool)) else v) for k,v in q.items()})
    # hand check
    R=.035+.266+.115+.0127; I=rows[2]['I'] ; print('CHECK hand 3.4 V warm: sys=%.3f drop -> rad = %.3f'%(3.4-I*R, 3.4-I*R-.075-.08*I-(I)*.056-.009*0))
    for tr in (1e-6,10e-6,40e-6):
        t,d=run(Vc=3.8,Rcell=.035,tr=tr); print('edge',tr,'3V3 radio dip %.1f mV, steady %.1f mV, overshoot %.1f mV'%tuple(1e3*x for x in (d[t<.49e-3,0][-1]-d[(t>.5e-3)&(t<2.4e-3),0].min(), d[t<.49e-3,0][-1]-d[(t>1.5e-3)&(t<2.4e-3),0].mean(), d[t>2.5e-3,0].max()-d[t<.49e-3,0][-1])))
    # lowest cell voltage
    for lab,k in {'warm':dict(Rcell=.035),'-5 C':dict(Rcell=.12),'-5 C, current x1.3':dict(Rcell=.12,Itx=1.3),'-5 C, 1 A fuse':dict(Rcell=.12,Rfuse=.49)}.items():
        for V in np.arange(3.20,2.98,-.01):
            t,d=run(Vc=V,Rcell=k['Rcell'],**{a:b for a,b in k.items() if a!='Rcell'})
            if d[(t>1.5e-3)&(t<2.4e-3),2].mean()<2.5: print(lab,'transmit trips BUVLO at cell EMF %.2f V'%V); break
    import pickle; pickle.dump(W,open('results/tran.pkl','wb')); json.dump(rows,open('results/tran.json','w'),default=float,indent=1)
