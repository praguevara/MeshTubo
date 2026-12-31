import os,json,math,sexpdata as sp
from pathlib import Path
os.chdir(Path(__file__).parent)
def many(z,key):return [y for y in z if type(y)==list and str(y[0])==key]
def get(z,key):return many(z,key)[0][1:]
def xy(z,k):
 x,y=get(z,k)[:2]
 return round(x-100,6),round(y-162,6)
b=sp.loads(Path('../../design/Node.kicad_pcb').read_text(),true=None,false=None,nil=None)
tr=[[get(t,'net')[0],get(t,'width')[0],*xy(t,'start'),*xy(t,'end'),int(get(t,'layer')[0]=='B.Cu')]for t in many(b,'segment')]
vias=[[get(v,'net')[0],*xy(v,'at')] for v in many(b,'via')]
json.dump([[],[],tr,vias,[]],open('routes.json','w'))
