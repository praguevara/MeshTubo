"""Radiated E at 3 m per amp of clock current, NEC2 wire grid. Cross-checked with openEMS above 450 MHz."""
import numpy as np,json
from nec import M
def model(f,cable,plane=True,whip=True,batt=True):
    m=M()
    if plane: m.board(2.5 if False else 5,5)
    else: # positive control: ground cut away under the track, return only round the edge x=20
        for y in np.arange(0,60,5):
            for x in(0,5,10,15,20): m.w((x,y,0),(x,y+5,0),n=1)
            for x in(0,5,10,15): m.w((x,y,0),(x+5,y,0),n=1)
        for y in np.arange(80,100,5):
            for x in(0,5,10,15,20): m.w((x,y,0),(x,y+5,0),n=1)
            for x in(0,5,10,15): m.w((x,y+5,0),(x+5,y+5,0),n=1)
        for x in(0,5,10,15): m.w((x,60,0),(x+5,60,0),n=1);m.w((x,80,0),(x+5,80,0),n=1)
        m.w((20,60,0),(20,80,0),n=4)
    h=1.6
    s=m.w((5,60,0),(5,60,h),r=.1,n=1);m.w((5,60,h),(5,80,h),r=.1,n=8);l=m.w((5,80,h),(5,80,0),r=.1,n=1)
    ld=[(l,1,1e7,5e-12)]
    if whip: w=m.w((5,100,0),(5,182,0),r=.5,n=15);ld.append((w,1,50.,0))
    if cable: m.w((5,0,0),(5,-500,0),r=.8,n=50)
    if batt: m.w((15,0,0),(15,0,20),r=.5,n=3);m.w((15,0,20),(15,80,20),r=.5,n=12)
    Z,G,T,I=m.go(f/1e6,(s,1),ld);Pin=.5*(1/Z).real;Ia=abs(1/Z)
    return np.sqrt(30*max(Pin*10**(G/10),1e-300))/3/Ia,Z   # V/m peak per A peak
fs=np.r_[np.arange(32e6,1001e6,12e6)]
R={'f':fs.tolist()}
for nm,k in dict(cable=dict(cable=1),nocable=dict(cable=0),noplane=dict(cable=1,plane=False)).items():
    a=[model(f,**k) for f in fs];R[nm]=[x[0] for x in a];R[nm+'_X']=[x[1].imag for x in a]
json.dump(R,open('nec_emi.json','w'))
o=json.load(open('em/whip_tx_cable.json'));f=np.array(o['f']);S=np.array(o['S11']).reshape(-1,2)@[1,1j];Z=140*(1+S)/(1-S)
print('E@3m per amp, dB(ohm-ish): f, NEC cable, NEC nocable, NEC noplane, openEMS cable')
for i in range(0,len(fs),5):
    # openEMS: Pavs for Voc=1: 1/(8R); I=1/|R+Z|
    q=''
    if fs[i]>4.4e8:
        P=np.interp(fs[i],o['fs'][:-1],o['Prad_over_Pavs'][:-1])/(8*140);D=np.interp(fs[i],o['fs'][:-1],o['Dmax'][:-1]);I=1/abs(140+np.interp(fs[i],f,Z.real)+1j*np.interp(fs[i],f,Z.imag));q='%.1f'%(20*np.log10(np.sqrt(30*P*D)/3/I))
    print(int(fs[i]/1e6),*['%.1f'%(20*np.log10(R[n][i])) for n in('cable','nocable','noplane')],q,'X %.0f'%R['cable_X'][i])
