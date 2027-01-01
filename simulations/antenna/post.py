"""SWR and horizon pattern with the panel in its holder and different posts, with the fast wire model. Writes results/posts.json."""
import json
from concurrent.futures import ProcessPoolExecutor
from wires import *
def panel(g,zt,L,W):
    """The panel, 15 degrees off upright, with its top edge at height zt, and its cable."""
    al=np.radians(15); u=np.array([0,-np.sin(al),np.cos(al)]); o=np.array([0,22.7,zt])
    P=lambda x,s:o-u*s+np.array([x,0,0]); us=np.linspace(2.5,L-2.5,12); xs=np.linspace(-W/2,W/2,8 if W>80 else 6)
    for x in xs:
        for p,q in zip(us,us[1:]): g.wire(P(x,p),P(x,q),1.5,15)
    for s in us:
        for p,q in zip(xs,xs[1:]): g.wire(P(p,s),P(q,s),1.5,15)
    g.wire(P(xs[2],us[8]),(-6.5,17,89),1.,8); g.wire((-6.5,17,89),(-5,-3,96.8),1.,8)
def go(c):
    n,size,k=c; g=node(**{**dict(L=76,Ls=82,zf=419.5),**k}); panel(g,*size); r=solve(g)
    swr=lambda Z:(lambda q:(1+q)/(1-q))(abs((Z-50)/(Z+50))); h=np.array(r['hor'])+r['mis']
    return n,dict(swr=round(swr(r['Z']),2),mean=round(10*np.log10((10**(h/10)).mean()),1),weakest=round(h.min(),1),horizon=h.round(2).tolist())
BIG,SMALL=(172.4,136,110),(200.4,165,65)
C=[('no post',SMALL,{})]+[(f'post 40 mm, ends at {h}',SMALL,dict(post=2.,postd=40.,posttop=h)) for h in(215,240,270,300)]+[
 ('post 65 mm, ends at 240',SMALL,dict(post=2.,postd=65.,posttop=240)),('tall mast, tied straight to it',SMALL,dict(post=2.,postd=40.,posttop=1600)),('tall mast, on standoffs',SMALL,dict(post=40.,postd=40.,posttop=1600)),
 ('2 W panel, no post',BIG,{}),('2 W panel, post 40 mm, ends at 240',BIG,dict(post=2.,postd=40.,posttop=240)),('2 W panel, tall mast, on standoffs',BIG,dict(post=40.,postd=40.,posttop=1600))]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as p: R=dict(p.map(go,C))
    json.dump(R,open('results/posts.json','w'))
    for n,r in R.items(): print(f"{n:38s} SWR {r['swr']:.2f}  mean {r['mean']:5.1f} dBi  weakest {r['weakest']:6.1f} dBi")
