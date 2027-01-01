"""Compares the upload files with the plots that ../check.sh has checked. export.py runs it at the end."""
import csv,warnings,zipfile
from pathlib import Path
import shapely as sh
from gerbonara import GerberFile, ExcellonFile
from gerbonara.utils import MM
warnings.filterwarnings('ignore')
HERE=Path(__file__).resolve().parent; NAME='MeshTubo-v1.0'; PLOTS=HERE.parent/'checks/plots'
Z=zipfile.ZipFile(HERE/f'{NAME}-gerbers.zip'); new=lambda e:Z.read(next(n for n in Z.namelist() if n.endswith(e))).decode(); old=lambda e:next(PLOTS.glob('*'+e)).read_text()
def draw(t): # every shape as rounded numbers, so that the order of the tools does not matter
    return sorted((type(p).__name__,p.polarity_dark)+tuple(round(v,3) for v in p.bounding_box()[0]+p.bounding_box()[1])+(round(getattr(p,'width',0),3),) for o in GerberFile.from_string(t).objects for p in o.to_primitives(MM))
def holes(*t): return sorted((round(p.x,3),round(p.y,3),round(2*p.r,3)) for x in t for o in ExcellonFile.from_string(x).objects for p in o.to_primitives(MM))
for e in ('gtl','gbl','gts','gbs','gto','gbo','gm1'): assert draw(new('.'+e))==draw(old('.'+e)),e+' differs from the checked plot'
assert holes(new('-PTH.drl'),new('-NPTH.drl'))==holes(old('.drl')),'holes differ'
a,b=draw(new('.gtp')),draw(old('.gtp')); gone=list(b)
for x in a: gone.remove(x)
rows=lambda f:list(csv.DictReader(open(HERE/f'{NAME}-{f}.csv')))
bom=sorted(r for x in rows('bom') for r in x['Designator'].split(',')); assert bom==sorted(x['Designator'] for x in rows('placements')),'parts list and placements differ'
# The only paste missing must lie under the two modules, which are fitted by hand.
for g in gone: assert 101<g[2]<119 and (-160<g[3]<-146 or -196<g[3]<-169),('paste missing at',g)
print('ZIP matches the checked plots: 7 layers and',len(holes(old('.drl'))),'holes. Paste left out on',len(gone),'module openings, kept on',f'{len(a)}.',len(bom),'parts in both lists.')
