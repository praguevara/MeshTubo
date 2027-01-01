import subprocess,numpy as np,sys
from net33 import rail,C10
def run(src,body,cols,name):
    open(f'results/{name}.cir','w').write(src); r=subprocess.run(['ngspice','-b',f'results/{name}.cir'],capture_output=True,text=True)
    return np.loadtxt(f'results/{name}.txt')
def ac(node,extra='',c10=C10,r=rail,name='pdn'):
    s=f'* pdn\nVref z 0 0\nRl z z1 63m\nLl z1 out 100n\n{r(c10,extra)}\nI1 0 {node} AC 1\n.control\nac dec 60 1k 1G\nwrdata results/{name}.txt mag({node})\n.endc\n.end\n'
    d=run(s,0,0,name); return d[:,0],d[:,1]
if __name__=='__main__':
    # check: series RLC of one capacitor alone
    s='* c\nI1 0 a AC 1\nC1 a b 6.6u\nR1 b c 5m\nL1 c 0 1.8n\n.control\nac dec 200 1k 1G\nwrdata results/chk.txt mag(a)\n.endc\n.end\n'
    d=run(s,0,0,'chk'); i=d[:,1].argmin(); print('CHECK one cap: SPICE resonance %.3f MHz %.2f mohm ; hand %.3f MHz 5 mohm'%(d[i,0]/1e6,d[i,1]*1e3,1e-6/(2*np.pi*np.sqrt(6.6e-6*1.8e-9))))
    mod='Cm rad mm1 0.5u\nRm mm1 mm2 10m\nLm mm2 0 0.6n\nCn rad mn1 90n\nRn mn1 mn2 25m\nLn mn2 0 0.6n'
    o={}
    for k,a in {'radio':('rad',),'mcu':('mcu',),'radio_mod':('rad',mod)}.items():
        f,z=ac(*a); o[k]=z; o['f']=f
        print(k,{f'{q:.0e}':round(float(np.interp(q,f,z))*1e3,1) for q in (1e3,1e4,1e5,1e6,1e7,1e8,1e9)},'max<5MHz %.0f mohm'%(z[f<5e6].max()*1e3), 'cross 0.43 ohm at %.1f MHz'%(f[np.where(z<.43)[0][-1]]/1e6))
    np.savez('results/pdn.npz',**o)
