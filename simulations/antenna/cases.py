"""Main cases with the full-wave model. python3 cases.py [name ...]. One to five minutes each. Writes results/<name>.json."""
import sys
from fullwave import sim
free=dict(tube=False,board=False,cell=False); lam=299792.458/869.618
node=dict(end=1e-3,ant='sleeve',sleeve=4.,L=75,Ls=82,zf=420.5,panel=True,post=16,posttop=210)   # sleeve dipole at the top of the pipe
tuned=dict(node,L=73,Ls=79.5,zf=422.5)
CASES={
 # checks on the solver
 'check-dipole':dict(free,ant='dipole',L=80,Ls=80,zf=300),
 'check-dipole-fine':dict(free,ant='dipole',L=80,Ls=80,zf=300,lat=1.,res=1.5),
 'check-yagi':dict(free,ant='dipole',zf=300,L=.453*lam/2-1.5,Ls=.453*lam/2-1.5,yagi=[(-.2*lam,.482*lam),(.2*lam,.442*lam)]),
 # what the PVC does
 'dipole-no-pipe':dict(free,ant='dipole',L=76,Ls=76,zf=380),
 'dipole-in-pipe':dict(free,tube=True,ant='dipole',L=76,Ls=76,zf=380),
 # the finished antenna
 'tuned-short-post':dict(tuned,posttop=250),
 'tuned-tall-post':dict(tuned,posttop=None),
 # other places and other antennas
 'sleeve-top':node,
 'sleeve-20mm':dict(node,zf=300.3),
 'sleeve-tall-post':dict(node,posttop=None),
 'sleeve-no-panel':dict(node,panel=False,post=None),
 'sleeve-no-panel-fine':dict(node,panel=False,post=None,lat=1.,res=2.),
 'wire-dipole':dict(node,ant='wire',L=70,Ls=80,zf=425),
 'j-pole':dict(node,ant='jpole',zf=240),
 'folded-braid':dict(node,sleeve=1.5,fill=2.1,L=78,Ls=78,zf=418),
 'stripped-top':dict(node,ant='whip',L=76),
 'stripped-130mm':dict(node,ant='whip',L=80,zf=326.8),
 'stripped-30mm':dict(node,ant='whip',L=80,zf=226.8),
}
if __name__=='__main__':
    for n in sys.argv[1:] or CASES: sim(n,**CASES[n])
