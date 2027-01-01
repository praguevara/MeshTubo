"""(a) panel/cell hot-plug with voltage-dependent MLCC, fuse I2t; (b) end-of-discharge behaviour (resets) over hours."""
import numpy as np, json
Cn=lambda v,c0=10e-6: c0/(1+(np.abs(v)/6.3)**2)**.8     # fit to Samsung DC-bias curve
def plug(Vs,L,R,Vf=0.35,v0=0.,C=Cn,dt=2e-9,T=60e-6,diode=True,Ilim=None):
    i=0.;v=v0;pk=v0;ip=0.;q=0.
    for k in range(int(T/dt)):
        i+=dt*(Vs-R*i-(Vf if diode else 0)-v)/L
        if diode and i<0:i=0.
        if Ilim and i>Ilim:i=Ilim
        v+=dt*i/C(v); q+=dt*i*i
        if v>pk:pk=v
        if i>ip:ip=i
        if diode and i==0 and k>50: break
    return pk,ip,q
def night(Rf,cold,vhys,ton=.5,period=30.,Vstop=0.,hours=12,soc0=.06,rot=2e3,seed=0):
    """cell + 2 RC, BUVLO 3.0 V / 60 us, radio relay traffic; firmware may stop transmitting below Vstop (measured at rest)"""
    S=[0,.005,.01,.02,.03,.05,.08,.1,.2]; O=[2.7,2.85,2.95,3.05,3.13,3.22,3.30,3.35,3.5]
    R0,R1,R2=(.12,.15,.20) if cold else (.035,.04,.05); Rs=.060+Rf+.054+.020
    soc=soc0;v1=v2=0.;on=True;tb=0.;t=0.;res=[];log=[];dt=.05
    a1=np.exp(-dt/60);a2=np.exp(-dt/1000)
    while t<hours*3600:
        ocv=np.interp(soc,S,O); I=0.
        up=t-tb
        rest=ocv-v1-v2-(R0+Rs)*.015
        tx=on and up>3 and ((up-3)%period)<ton and rest>Vstop
        I=(.139 if tx else .015 if up>1 else .006) if on else 8e-6
        vb=ocv-v1-v2-(R0+Rs)*I
        if on and vb<3.0: on=False; res.append(t); I=8e-6
        elif not on and vb>3.0+vhys: on=True; tb=t
        soc-=I*dt/18000; v1=v1*a1+R1*I*(1-a1); v2=v2*a2+R2*I*(1-a2); t+=dt
        if int(t/dt)%200==0: log.append((t,vb,on,soc))
        if soc<=0: break
    return res,np.array(log,float)
if __name__=='__main__':
    pk,ip,q=plug(6,1e-6,.01,Vf=0,C=lambda v:5e-6,dt=1e-9); print('CHECK linear LC no damping: peak %.2f V (hand 12), I %.1f A (hand %.1f)'%(pk,ip,6/np.sqrt(1e-6/5e-6)))
    for n,a in {'panel Voc 7.2 V, 1 m cable, limited to 0.36 A':(7.2,.8e-6,.2,.36),'bench 6 V stiff, 1 m':(6,.8e-6,.2,None),'bench 6 V stiff, 3 m':(6,2.4e-6,.5,None),'bench 9 V stiff, 1 m':(9,.8e-6,.2,None),'bench 12 V stiff, 1 m':(12,.8e-6,.2,None)}.items():
        p=plug(a[0],a[1],a[2],Ilim=a[3],T=400e-6); print('%-48s peak at charger %.1f V, %.1f A'%(n,p[0],p[1]))
    for n,R in (('1A fuse 0.49',.49),('2A fuse 0.132',.132)):
        p=plug(4.1,.35e-6,.035+.06+.054+.02+R,Vf=0,diode=False,C=lambda v:Cn(v,20e-6)); print('cell plug-in',n,'BAT peak %.2f V, inrush %.1f A, I2t %.1e A2s (fuse 0.10 / 0.41)'%p)
    out={}
    for lab,k in {'1A fuse, warm, hyst 150':(.49,0,.15),'1A fuse, warm, hyst 90 (min)':(.49,0,.09),'1A fuse, -5C, hyst 150':(.49,1,.15),'1A fuse, -5C, hyst 90 (min)':(.49,1,.09),'2A fuse, -5C, hyst 150':(.132,1,.15),'2A fuse, -5C, hyst 90 (min)':(.132,1,.09)}.items():
        for vs in (0,3.3):
            r,l=night(*k,Vstop=vs); print('%-32s TX stop %-4s resets %d'%(lab,vs or 'none',len(r)),'first %.1f h last %.1f h'%(r[0]/3600,r[-1]/3600) if r else '', 'soc end %.2f%%'%(100*l[-1,3])); out[lab+'|%s'%vs]=len(r)
    json.dump(out,open('results/slow.json','w'))
