"""openEMS full-wave coupling: SPI clock track <-> 868 MHz antenna, using the real GND copper.
usage: fdtd.py case  """
import sys,os,json,numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS
from openEMS.physical_constants import C0,EPS0
case=sys.argv[1]; opt=set(case.split('_'))
# opts: whip | dip | exc-trace 'tx' | noplane | cable
G=np.load('gnd.npz');GF,GB=G['F'],G['B'];P=.05
D=.2
def arange(a,b,s): return list(np.round(np.arange(a,b+1e-9,s),4))
def grade(a,b,s,mx,r=1.35):
    out=[];x=a;sg=np.sign(b-a);d=s
    while (b-x)*sg>1e-6:
        d=min(d*r,mx);x=x+sg*d
        if (b-x)*sg<d*.5: x=b
        out.append(round(x,4))
    return out
fx=arange(0,12,D);fy=arange(60,79.,D)
cable='cable' in opt
MY=520 if cable else 70
x=sorted(set(grade(0,-90,D,8)+fx+grade(12,20,D,1)+grade(20,110,1,8)))
y=sorted(set(fy+grade(60,0,D,1.5)+grade(0,-MY-60 if cable else -80,1.5,8)+grade(79,100,D,1.5)+grade(100,185+75,1.5,8 if not cable else 8)))
z=sorted(set([0,.4,.8,1.2,1.6]+grade(0,-90,.4,8)+grade(1.6,140 if 'dip' in opt else 95,.4,8)))
if 'dip' in opt: z=sorted(set(z+[50.]));z=[v for v in z if abs(v-50)<1e-6 or abs(v-50)>2]
x,y,z=map(np.array,(x,y,z))
F=openEMS(NrTS=400000,EndCriteria=1e-4)
f0=6e8 if not cable else 5.3e8;fc=5e8 if not cable else 5.0e8
F.SetGaussExcite(f0,fc);F.SetBoundaryCond(['PML_8']*6)
C=ContinuousStructure();F.SetCSX(C);g=C.GetGrid();g.SetDeltaUnit(1e-3)
g.SetLines('x',x);g.SetLines('y',y);g.SetLines('z',z)
sub=C.AddMaterial('fr4',epsilon=4.4,kappa=2*np.pi*868e6*EPS0*4.4*.02);sub.AddBox([0,0,0],[20,100,1.6],priority=1)
gnd=C.AddMetal('gnd');sig=C.AddMetal('sig')
ix=lambda v:int(np.argmin(abs(x-v)));iy=lambda v:int(np.argmin(abs(y-v)))
# --- signal path as 4-connected cells
def cells(pts):
    out=[]
    for a,b in zip(pts[:-1],pts[1:]):
        n=max(2,int(np.hypot(b[0]-a[0],b[1]-a[1])/.02))
        for u in np.linspace(0,1,n):
            c=(int(np.floor((a[0]+(b[0]-a[0])*u)/D+1e-6)),int(np.floor((a[1]+(b[1]-a[1])*u-60)/D+1e-6)))
            if not out or c!=out[-1]:
                if out and c[0]!=out[-1][0] and c[1]!=out[-1][1]: out.append((c[0],out[-1][1]))
                out.append(c)
    return out
xi0=ix(0);yi0=iy(60)
Fseg=cells([(9.3,61.5),(9.5,61.9),(9.5,64.3)]);Bseg=cells([(9.5,64.3),(9.5,64.9),(5.53,68.87),(5.53,73.65),(3.1,76.1),(.7,76.1)]);Fend=cells([(.7,76.1),(3.0,76.1)])
def mask(cl):
    m=np.zeros((len(x)-1,len(y)-1),bool)
    for i,j in cl: m[xi0+i,yi0+j]=1
    return m
mF=mask(Fseg)|mask(Fend);mB=mask(Bseg)
def dil(m):
    d=m.copy()
    for a in(-1,0,1):
        for b in(-1,0,1): d|=np.roll(np.roll(m,a,0),b,1)
    return d
def gm(A):
    m=np.zeros((len(x)-1,len(y)-1),bool)
    for i in range(len(x)-1):
        for j in range(len(y)-1):
            if x[i]>=-1e-6 and x[i+1]<=20+1e-6 and y[j]>=-1e-6 and y[j+1]<=100+1e-6:
                s=A[int(y[j]/P):max(int(y[j]/P)+1,int(y[j+1]/P)),int(x[i]/P):max(int(x[i]/P)+1,int(x[i+1]/P))]
                m[i,j]=s.mean()>.5
    return m
gF=gm(GF)&~dil(mF);gB=gm(GB)&~dil(mB)
if 'noplane' in opt:
    X=(x[:-1]>=0)&(x[:-1]<12);Y=(y[:-1]>=64.8)&(y[:-1]<75)
    gF[np.ix_(X,Y)]=0; gB[np.ix_(X,Y)]=0
def add(m,zz,prop):
    n=0
    for j in range(m.shape[1]):
        i=0
        while i<m.shape[0]:
            if m[i,j]:
                k=i
                while k<m.shape[0] and m[k,j]: k+=1
                prop.AddBox([x[i],y[j],zz],[x[k],y[j+1],zz],priority=10);n+=1;i=k
            else: i+=1
    return n
add(gF,1.6,gnd);add(gB,0,gnd);add(mF,1.6,sig);add(mB,0,sig)
for c in(Bseg[0],Bseg[-1]):
    a=xi0+c[0];b=yi0+c[1];sig.AddBox([x[a],y[b],0],[x[a+1],y[b+1],1.6],priority=11)
nv=0
for vx,vy in json.load(open('vias.json')):
    a,b=ix(vx),iy(vy)
    if a<len(x)-1 and gF[a,b] and gB[a,b]: gnd.AddBox([x[a],y[b],0],[x[a],y[b],1.6],priority=10);nv+=1
# --- ports
R1=140. if 'ed' not in opt else 50.
a,b=xi0+Fseg[0][0],yi0+Fseg[0][1]
gB_ok=gB[a,b]
exT='tx' in opt
p1=F.AddLumpedPort(1,R1,[x[a],y[b],0],[x[a],y[b],1.6],'z',1.0 if exT else 0,priority=20)
# load 5 pF pad->F ground across the clearance (+x)
e=Fend[-1];a2=xi0+e[0]+1;b2=yi0+e[1];k=a2
while not gF[k,b2]: k+=1
cl=C.AddLumpedElement('CL',ny='x',caps=False,C=5e-12);cl.AddBox([x[a2],y[b2],1.6],[x[k],y[b2+1],1.6],priority=5)
ant=C.AddMetal('ant')
i4=ix(4);y100=float(y[iy(100)])
if 'whip' in opt:
    yn=float(y[iy(100)+1]);ye=float(y[iy(100+82)])
    ant.AddBox([x[i4],yn,1.6],[x[i4],ye,1.6],priority=10)
    p2=F.AddLumpedPort(2,50,[x[i4],y100,1.6],[x[i4],yn,1.6],'y',0 if exT else 1.0,priority=20)
else:
    zi=float(z[np.argmin(abs(z-50))]);jc=iy(69);xa=float(x[ix(10)])
    L=75
    ant.AddBox([xa,y[iy(69-L)],zi],[xa,y[jc],zi],priority=10);ant.AddBox([xa,y[jc+1],zi],[xa,y[iy(69+L)],zi],priority=10)
    p2=F.AddLumpedPort(2,50,[xa,y[jc],zi],[xa,y[jc+1],zi],'y',0 if exT else 1.0,priority=20)
if cable:  # panel cable negative wire 0.5 m from J1 GND, straight
    c=C.AddMetal('cab');ic=ix(3.15);c.AddBox([x[ic],y[iy(-500)],1.6],[x[ic],y[iy(1)+1],1.6],priority=10)
if exT: nf=F.CreateNF2FFBox()
print(case,'cells',len(x)*len(y)*len(z)/1e6,'M',len(x),len(y),len(z),'vias',nv,'load gap',x[k]-x[a2],'port gnd',bool(gB_ok),flush=True)
sim=os.path.abspath('work/'+case);os.makedirs(sim,exist_ok=True)
BASE=os.getcwd()
if len(sys.argv)<3: F.Run(sim,cleanup=True,numThreads=1,verbose=0)
os.chdir(BASE)
f=np.linspace(1.2e8 if not cable else 3e7,1.05e9,400);p1.CalcPort(sim,f);p2.CalcPort(sim,f)
o=dict(f=f.tolist(),case=case,R1=R1)
if exT:
    o['S21']=(p2.uf_ref/p1.uf_inc*np.sqrt(R1/50)).astype(complex).view(float).tolist()
    o['S11']=(p1.uf_ref/p1.uf_inc).view(float).tolist()
    fs=np.r_[np.arange(40e6 if cable else 2e8,1.001e9,20e6),868e6]
    r=nf.CalcNF2FF(sim,fs,np.arange(0,181,6.),np.arange(0,360,12.),outfile='nf.h5')
    pin=np.interp(fs,f,np.abs(p1.uf_inc)**2/2/R1)
    o['fs']=fs.tolist();o['Prad_over_Pavs']=(np.array(r.Prad)/pin).tolist();o['Dmax']=np.array(r.Dmax).tolist()
else:
    o['S12']=(p1.uf_ref/p2.uf_inc*np.sqrt(50/R1)).astype(complex).view(float).tolist()
    o['S22']=(p2.uf_ref/p2.uf_inc).view(float).tolist()
json.dump(o,open(f'em/{case}.json','w'))
k=np.argmin(abs(f-869.6e6));q=np.array(o.get('S12',o.get('S21')))[::1].reshape(-1,2)[k];s=np.array(o.get('S22',o.get('S11'))).reshape(-1,2)[k]
print(case,'|S21| dB',10*np.log10((q**2).sum()),'|Sii|^2',(s**2).sum())
if exT: print('Prad/Pavs dB @868',10*np.log10(o['Prad_over_Pavs'][-1]),'D',o['Dmax'][-1])
