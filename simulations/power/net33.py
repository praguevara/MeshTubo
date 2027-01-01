"""Shared 3V3 rail netlist: R from the DC mesh (0.565 mohm/sq at 50 C), L from tline.py, caps with DC-bias/AC/tolerance loss."""
import json
L=json.load(open('results/L.json')); RSQ=0.548e-3
l1,l2,l3=L['long run y=138'],L['y=156'],L['radio end y=170']
C10=6.6e-6  # 10u at 3.3 V: -18 % bias, -20 % small-signal
seg=[ # a b mm width nH/mm
 ('out','c4',2.0,.5,l1),('c4','v1',19.7,.4,l1),('v1','v2',2.0,.4,l1*1.0),('v2','m',11.7,.4,l2),('m','mcu',1.4,.44,l2),
 ('m','c8',1.35,.44,l2),('c8','c9',2.35,.5,l2),('c9','c11',2.95,.5,l2),('c11','c10',2.07,.5,l3),('c10','rad',7.6,.42,l3),('c9','c12',7.2,.4,l2)]
def rail(c10=C10,extra=''):
    s=[]
    for k,(a,b,d,w,l) in enumerate(seg):
        via=1.5e-3 if 'v' in b+a and a!='c4' else 0
        s+=[f'Rt{k} {a} t{k} {d/w*RSQ+via:.6g}',f'Lt{k} t{k} {b} {d*l+(1.0 if via else 0):.4g}n']
    for n in ('c4','c9','c11','c12'): s+=[f'Cb{n} {n} e{n} {c10}',f'Rb{n} e{n} f{n} 5m',f'Lb{n} f{n} 0 1.8n']   # ESL 0.8 + mounting/via 1.0
    for n in ('c8','c10'): s+=[f'Cs{n} {n} g{n} 90n',f'Rs{n} g{n} h{n} 25m',f'Ls{n} h{n} 0 1.8n']
    return '\n'.join(s)+'\n'+extra
if __name__=='__main__': print(rail()); print('R total LDO->radio mohm',sum(x[2]/x[3] for x in seg if x[1] not in('mcu','c12'))*RSQ*1e3+3)
