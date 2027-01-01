"""Antenna height, post height and stub length sweeps with the fast wire model. Writes results/sweep.json."""
from wires import *
import json
A=dict(panel=True,post=16,posttop=210); B=dict(L=76,Ls=82,**A); o={}
R=lambda **k:(lambda r:dict(tot=r['real'],worst=r['hmin']+r['mis'],havg=r['havg'],mis=r['mis'],cm=r.get('cm',0),hor=np.asarray(r['hor']).tolist()))(solve(node(**k)))
ds=list(range(4,146,6)); o['d']=ds
o['sleeve_d']=[R(**dict(B,zf=ZB+d+83.5)) for d in ds]
dw=list(range(4,222,6)); o['dw']=dw; o['whip_d']=[R(**dict(B,ant='whip',L=80,zf=ZB+d)) for d in dw]
o['wire_d']=[R(**dict(B,ant='wire',L=70,Ls=84,zf=ZB+d+85.5)) for d in ds]
o['post']={str(q):{str(p):R(**dict(B,zf=419.5,post=q,posttop=p)) for p in(210,250,280,310,336,360,390,420,450,480,500,530,560,600,650)} for q in(16,30,60)}
o['nopost']=R(L=76,Ls=82,zf=419.5,panel=True)
o['full']=R(**dict(B,zf=419.5,posttop=None))
o['jpole']={f'{l}/{s}':R(**dict(B,ant='jpole',zf=240,jx=(l,s,8))) for l,s in((250,85),(255,85),(245,85),(250,80),(250,90),(255,90),(245,80))}
o['whipL']={str(l):R(**dict(B,ant='whip',L=l,zf=ZB+30)) for l in(70,75,80,85,90)}
json.dump(o,open('results/sweep.json','w'))
f=lambda r:'%.1f/%.1f'%(r['tot'],r['worst'])
print('sleeve',[f(r) for r in o['sleeve_d']]);print('wire',[f(r) for r in o['wire_d']]);print('whip',[f(r) for r in o['whip_d']])
for q in o['post']: print(q,{p:f(r) for p,r in o['post'][q].items()})
print('jpole',{k:f(r) for k,r in o['jpole'].items()});print('whipL',{k:f(r) for k,r in o['whipL'].items()}); print(f(o['nopost']),f(o['full']))
