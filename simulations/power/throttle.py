"""Linear superposition: K/W matrix from thermal.py model, then charge current after thermal regulation (Tj=100 C)."""
import numpy as np, json
from thermal import *
from scipy.optimize import brentq
def infl(mod):
    R={}
    for name,(ref,nums,net) in dict(U1=('U1',('11',),None),D1=('D1',None,None),U2=('U2',('1','2','5'),None),A2=('A2',None,'GND'),A1=('A1',None,'GND')).items():
        T,w=mod.solve({(ref,nums,net):1.0},0.); R[name]={'U1':float(np.nanmean(T[0][mod.padm('U1',('11',))]))+(10.7 if name=='U1' else 0),'J2':float(np.nanmean(T[0][mod.padm('J2')])),'wall':float(w.max()),'U2':float(np.nanmean(T[0][mod.padm('U2',('2',))]))+(54.4 if name=='U2' else 0),'T':T.astype('f4')}
    return R
if __name__=='__main__':
    vs=[(109.2,120.5),(109.8,120.5),(109.2,121.0),(109.8,121.0),(109.2,121.5),(109.8,121.5)]
    o=[]
    for nm,m in (('as built',M()),('6 vias under pad',M(extra_vias=vs)),('weak air',M(hf=(7,7),hout=7))):
        R=infl(m); print(nm,'K/W seen by charger junction',{k:round(v['U1'],1) for k,v in R.items()})
        tj=lambda I,Ta,Vb,Voc,d=0,k='U1': Ta+sum(R[a][k]*p for a,p in powers(Vb,I,.015,Voc,d).items() if a!='Vp')
        for Ta in (25,30,35,40,45,50,53):
            row=[]
            for Vb in (3.05,3.7,4.0):
                Voc=7.2*(1-.003*(Ta+10-25)); f=lambda I: tj(I,Ta,Vb,Voc)-100
                I=.2 if f(.2)<0 else brentq(f,0,.2); row.append((round(I*1e3),round(f(.2)+100,1),round(tj(I,Ta,Vb,Voc,k='J2'),1),round(tj(I,Ta,Vb,Voc,k='wall'),1)))
            o.append((nm,Ta,row)); print(nm,Ta,'cell 3.05/3.7/4.0 V: (mA after regulation, Tj if not regulated, cell plug pad C, wall max C)',row)
        if nm=='as built':
            Vb=3.7;Ta=50;Voc=7.2*(1-.003*35); p=powers(Vb,.2,.015,Voc); f=lambda I: tj(I,Ta,Vb,Voc)-100; I=.2 if f(.2)<0 else brentq(f,0,.2); p=powers(Vb,I,.015,Voc); np.savez('results/Tmap.npz',T=Ta+sum(R[a]['T']*p[a] for a in R),I=I,**p); print('map',I,p)
    json.dump(o,open('results/throttle.json','w'))
