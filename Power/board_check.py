"""Cross-check power pad roles against the routed file. Requires sexpdata."""
import math, csv, sys
from pathlib import Path
import sexpdata as x
P=Path(__file__).resolve().parent
b=x.loads((Path(sys.argv[1]) if len(sys.argv)>1 else P.parent/'design'/'Node.kicad_pcb').read_text(),true=None,false=None,nil=None)
def tags(obj,name): return [z for z in obj if isinstance(z,list) and str(z[0])==name]
def val(obj,name): return tags(obj,name)[0][1:]
def net(obj): return val(obj,'net')[-1]
pads={}
for f in tags(b,'footprint'):
    key=next(p[2] for p in tags(f,'property') if p[1]=='Reference')
    if key=='C30':
        attrs=set(map(str,val(f,'attr')))
        assert {'dnp','exclude_from_pos_files'}<=attrs
        assert all(not any('Paste' in str(q) for q in val(p,'layers')) for p in tags(f,'pad'))
    at=val(f,'at')
    a=math.radians(at[2] if len(at)>2 else 0)
    for p in tags(f,'pad'):
        if not p[1]: continue
        u,v=val(p,'at')[:2]
        xp=at[0]+u*math.cos(a)+v*math.sin(a)
        yp=at[1]+v*math.cos(a)-u*math.sin(a)
        pads[key+'.'+p[1]]=(net(p) if tags(p,'net') else 'nc', round(xp,4),round(yp,4),*val(p,'size'))
expect={
'RAW_P':'BT1.1 F1.1 R20.1', 'BAT':'F1.2 C5.2 U1.2 R9.1',
'CELL_N':'BT1.2 C21.2 C30.2 U3.4 Q3.2 Q3.3 R24.2',
'PR_BATT':'C21.1 R20.2 U3.5', 'PR_CHG':'U3.2 R25.1 Q3.5',
'PR_DIS':'U3.3 R24.1 Q3.4', 'PR_D':'Q3.1 Q3.8',
'PR_S2':'Q3.6 Q3.7 R25.2 R23.1', 'PR_VM':'U3.6 R22.1 C30.1',
'PANEL':'J1.1 D1.2', 'PV':'D1.1 C6.1 U1.10 R42.2',
'TS':'U1.6 TH1.1', 'SYS':'U1.1 C4.2 C7.2 U2.1 U2.3 TP4.1',
'PERMIT':'A1.20 R40.1','PG_N':'R40.2 R41.2 Q4.1 TP2.1 U1.3',
'CE_N':'R42.1 D4.1 Q4.3 TP1.1 U1.4','INT_N':'U1.9 TP3.1 A1.6',
'CELL_ADC':'R9.2 R10.2 A1.7 C9.2',
'GND':'R22.2 R23.2 TH1.2 U1.5 U1.11 U2.2 R41.1 R10.1 C4.1 C5.1 C6.2 C7.1 D4.2 J1.2 J2.2 Q4.2',
'V3V3':'A2.25 J2.5 U2.5 C12.2'}
for name,contacts in expect.items():
    expected=set(contacts.split())
    actual={p for p,a in pads.items() if a[0]==name}
    assert (expected<=actual if name in ('GND','V3V3') else expected==actual), (name,expected^actual)
assert pads['U3.1'][0].startswith('unconnected')
vias=[net(v) for v in tags(b,'via')]
assert 'RAW_P' not in vias
print('PASS',len(expect),'power/interface nets by pad identity incl. two rail subsets. U3 pin 1 NC. No RAW_P vias. C30 DNP, no paste, omitted from position file by footprint attribute.')
print('This tests labels only. Copper continuity requires filled-zone DRC and manufactured inspection.')
def square_sum(n):
    lines=[z for z in tags(b,'segment') if net(z)==n]
    return sum(math.dist(val(z,'start'),val(z,'end'))/val(z,'width')[0] for z in lines)
for name in ['PANEL','PV','RAW_P','BAT','CELL_N','PR_S2','PR_D','PR_BATT']:
    sq=square_sum(name)
    # Copper track-length stress. Counts branches, both duplicated and series tracks. No plane, pad, via or relief included.
    print(name,'all segment squares',round(sq,2),'track mOhm proxy 35um@20C, 30um@70C',round(sq*17.24/35,2),round(sq*17.24/30*(1+.00393*50),2),'via_count',vias.count(name))
with (P/'probe_points.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['point','contact','net','board_X_mm','board_Y_mm','pad_w_local_mm','pad_h_local_mm','reference_contact'])
    for desc,pos,neg in [('cell_terminal','BT1.1','BT1.2'),('protector_supply','C21.1','C21.2'),('Vminus','R22.1','C21.2'),('Vminus_alt','C30.1','C30.2'),('Vminus_vs_supply','R22.1','C21.1'),
          ('DOUT_Vgs','R24.1','R24.2'),('COUT_Vgs','R25.1','R25.2'),('Vds1','Q3.1','Q3.2'),('Vds2','Q3.8','Q3.7'),('shunt','R23.1','R23.2'),
          ('panel','J1.1','J1.2'),('PV','C6.1','C6.2'),('BAT','C5.2','C5.1'),('SYS','TP4.1','C4.1'),('TS','TH1.1','TH1.2'),('permit','R40.1','J2.2'),('CE','TP1.1','J2.2'),
          ('PG','TP2.1','J2.2'),('IRQ','TP3.1','J2.2'),('radio','A2.25','A2.26')]:
        w.writerow([desc,pos,*pads[pos],neg])
        w.writerow([desc+'_ref',neg,*pads[neg],''])
print('probe_points.csv gives front-view KiCad coordinates. Verify fixture access, use isolated probing.')
