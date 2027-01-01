"""Positive control (50 cm unterminated line) and extra corners; single-line T element."""
import json,subprocess,numpy as np,sys
sys.path.insert(0,'.')
from spice_si import deck,meas,DRV
res=[json.loads(l) for l in open('spice.log') if l.startswith('{')]
for nm,k in {'E0E1_0_4_cin10_write':dict(cin=10e-12),'H0H1_100_8_cin20_write':dict(cin=20e-12)}.items():
    p=nm.split('_');f=float(p[2])*1e6
    m=meas(deck(DRV[p[0]],float(p[1]),f,name=nm,**k),f);res.append(dict(case=nm,**{a:round(float(v),3) for a,v in m.items()}))
for dn in DRV:
  for rs in(0,100):
    for L in(0.021,0.5):
        ro,tr=DRV[dn];nm=f'line{int(L*1000)}mm_{dn}_{rs}';n=5 if L<.1 else 60;nn=lambda k:'b' if k==0 else 'e' if k==n else f'n{k}';lad=chr(10).join(f'Lx{k} {nn(k)} {nn(k+1)} {L/n*513e-9}'+chr(10)+f'Cx{k} {nn(k+1)} 0 {L/n*67.6e-12}' for k in range(n))
        c=f'''* single line
V1 s 0 PULSE(0 3.3 10n {tr}n {tr}n {125-tr}n 250n)
R1 s a {ro}
C1 a 0 1p
Rs a b {max(rs,.01)}
{lad}
Cin e 0 5p
.tran 0.05n 260n 0 0.05n
.control
run
set wr_singlescale
wrdata sp/{nm}.txt v(e)
.endc
.end'''
        open(f'sp/{nm}.cir','w').write(c);subprocess.run(['ngspice','-b',f'sp/{nm}.cir'],capture_output=True)
        d=np.loadtxt(f'sp/{nm}.txt');v=d[:,1];t=d[:,0]*1e9
        # ringback: lowest value after first crossing 2.31 V and before falling edge
        i=np.argmax(v>2.31);j=i+np.argmax(np.diff(v[i:])<-1e-4);w=(t>=t[j])&(t<134);j=j if w.any() else i;w=(t>=t[j])&(t<134);
        r=dict(case=nm,over=round(v.max()-3.3,3),under=round(-v.min(),3),ringback_min=round(v[w].min(),2));res.append(r);print(r)
json.dump(res,open('spice.json','w'),indent=1)
