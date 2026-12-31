"""Offline sensitivity study, no instrument connections or component model claims.
Run with Python 3.10+ without -O. Generates CSV outputs beside this source."""
import math, csv
from itertools import product
from pathlib import Path
assert __debug__
P = Path(__file__).resolve().parent
def report(name, cols, rows):
    rows = list(rows)
    with (P/(name+'.csv')).open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(cols.split())
        for row in rows:
            assert len(row)==len(cols.split())
            out.writerow([round(x,7) if type(x) is float else x for x in row])
    return rows

# Table in kOhm from Eaton ELX1227 pp10-11, 0..60°C at 1 degree steps.
rk = [32.73,31.11,29.58,28.13,26.76,25.46,24.23,23.07,21.98,20.93,19.95,19.02,18.13,17.29,16.5,15.74,15.02,14.34,13.7,13.09,12.5,11.95,11.43,10.93,10.45,10,9.57,9.16,8.77,8.4,8.05,7.71,7.39,7.09,6.8,6.52,6.25,6,5.76,5.53,5.31,5.1,4.9,4.71,4.53,4.35,4.19,4.03,3.87,3.73,3.59,3.45,3.33,3.2,3.09,2.97,2.87,2.76,2.66,2.57,2.48]
assert len(rk)==61 and rk[25]==10
def ts():
    for name,lv,hv in [('cold',.7775,.86),('cool',.635,.7025),('cool_release',.5225,.5775),
                       ('hot',.175,.195),('hot_release',.21,.23),('reset_hot',.105,.125)]:
        for bias,cmp,rtol,beta in product([36.5,39.5],[lv,hv],[.99,1.01],[-.01,.01]):
            volt=[r*rtol*bias/1000*math.exp(3950*beta*(1/(273.15+c)-1/298.15)) for c,r in enumerate(rk)]
            i=next(i for i,v in enumerate(volt) if v<=cmp)
            assert i>0
            c=(i-1)+(volt[i-1]-cmp)/(volt[i-1]-volt[i])
            yield name,bias,cmp,rtol,beta,c,cmp*bias/4000
temps=report('thermistor','event bias_uA threshold_V R25_scale beta_delta crossing_C estimated_self_heat_C',ts())
for name in ['cold','cool','cool_release','hot','hot_release','reset_hot']:
    rr=[z[-2] for z in temps if z[0]==name]
    print('TH1',name,round(min(rr),3),round(max(rr),3),'C')
hot=max(z[-2] for z in temps if z[0]=='hot')
cold=min(z[-2] for z in temps if z[0]=='cold')
# Analytic response to air ramp from 25C. Cold goes to -5 or hot to 50.
def lag():
    for final,ramp,coupling,tau,offset in product([-5,50],[.1,1,3],[0,.5,1],[7,60,180],[-4,0,4]):
        # Cell temperature relative to air. Detached bead at constant room temp also checked separately.
        s=math.copysign(ramp/60,final-25)
        n=abs((final-25)/s)
        bead=final+coupling*offset-s*tau*(1-math.exp(-n/tau))
        cell=final+offset
        yield final,cell,ramp,coupling,tau,bead,cold<bead<hot,0<=final<=45 and 0<=cell<=60
z=report('gradients','air_C cell_C ramp_C_min coupling tau_s bead_C possible_TS_permission actual_in_EVE_charge_window',lag())
print('End-of-ramp air violations with possible hardware permission',sum(r[-2] and not r[-1] for r in z),'of',len(z),'chosen stresses')
assert any(r[-2] and not r[-1] for r in z)
assert cold<25<hot  # detached 25 degree probe invisible regardless of actual cell temperature
# Supply proof: only excludes a bounded capacitive false source, not presence by itself.
def proof():
    for uf,load,leak,v0 in product([50,100,220,2200],[.1,2,5],[0,.1,.5,2],[4.2,4.6,5.5]):
        net=load-leak
        hold=uf*(v0-3.30)/net if net>0 else None  # uF * V / mA = ms
        yield uf,load,leak,v0,hold,hold is not None and hold<1000
pf=report('supply_proof','total_uF load_mA alternate_mA initial_V max_hold_ms excluded_after_1s',proof())
qualified=[r[4] for r in pf if r[0]<=220 and r[1]>=2 and r[2]<=.5]
assert max(qualified)<1000 and not all(r[-1] for r in pf)
print('1 s source proof, worst bounded hold',round(max(qualified),2),'ms with <=220uF, >=2mA drain, <=0.5mA alternate supply')
# Sleep budget excluding LDO, MCU, radio, board leakage, cell self-discharge.
for mode,u1 in [('active_no_PB',4),('shutdown_typ',.015),('ship',5)]:
    estimate=5.5+2*3.8/5.049+3.8/3+u1
    print(mode,round(estimate,3),'uA illustrative U3+bleeds+divider+U1 subtotal / balance to 10 uA',round(10-estimate,3))
# Load envelope. Assume BATFET=140m and LDO deficit=145mV as screens only.
def rails():
    for v,i,cell,fu,q,r,other,copper in product([2.79,3,3.2,3.3,3.45,3.55,3.6,4.2],[15,200,300,500],[10,75,150],[120,240,350],[30,74,130],[115,125],[0,15,30],[0,100]):
        # mA*mOhm/1e6=V.
        pack=v-i*(cell+fu+q+r+other+copper)*1e-6
        sys=pack-i*.140/1000
        rail=min(3.3,sys-.145)-.030
        yield v,i,cell,fu,q,r,other,copper,pack,sys,rail,pack>=3.46,rail>=3.0 and i<=300,85-i*(q+r+other)/1000
rails=report('rails','rest_V load_mA cell_contact_mOhm fuse_mOhm pair_mOhm shunt_mOhm extra_return_mOhm additional_positive_mOhm BAT_V SYS_V pin25_proxy_V BATPOR_headroom TX_proxy_above_floor OCD_margin_mV',rails())
for i in [15,200,300]:
    rows=[r for r in rails if r[1]==i]
    print('load',i,'mA first rest V covering all sampled radio voltage corners',min(v for v in set(r[0] for r in rows) if all(r[-2] for r in rows if r[0]==v)), 'min OCD margin mV',round(min(r[-1] for r in rows),2))
assert not all(r[-2] for r in rails if r[0]==3.3 and r[1]==200)
# Low-voltage recovery from TI 8.4.3. Conditions separately checked to avoid treating zero volt detection as rescue.
def uv():
    for v,vm,lim,h in product([0,.75,1.7,2.5,2.8,2.95,3.01,3.3,3.55],[None,-.8,-.4,0],[2.75,2.85],[.05,.15]):
        vm=v if vm is None else vm
        wake=v-vm>1.3
        threshold=lim if vm<-.7 else lim+h
        yield v,vm,lim,h,wake,threshold,wake and v>threshold,v>=3.46,v>3.30
uvrows=report('recovery','raw_V U3_VM_V trip_V hysteresis_V exit_powerdown threshold_V release_candidate raw_ge_BATPORmax raw_above_proof_floor',uv())
assert not any(r[6] for r in uvrows if r[0]==r[1])
# Overvoltage: bounded static error, delay derivative and transient separate.
def cv():
    for mv,th,edge,kick in product([3900,4000,4050,4100,4200],[4230,4270],[0,1,5,20,50],[0,10,25]):
        drop=(5.5+2*4.27/(5.1*.99))*.3333
        x=mv*1.005
        yield mv,x,th,th-x,edge,kick,th+drop+1.200533*edge+kick
cvrows=report('regulation','target_mV high_mV OVP_mV margin_mV ramp_mV_s added_peak_mV illustrative_cutoff_mV',cv())
assert math.isclose(min(r[3] for r in cvrows),9)
print('4.20 V setting, static high 4221 mV. Earliest OVP gap 9 mV. Latest illustrative +20 mV/s, no overshoot',round(max(r[-1] for r in cvrows if r[-2]==0 and r[-3]==20),2),'mV')
# Linear loss at U1 input. Fractional shading affects available current, not just voltage.
def pv():
    for panel,vd,ibat,vb,ta,theta in product([4.5,5,6,7.5,9,12],[0,.25,.5],[.072,.088,.09,.11],[3.3,4.2],[25,45],[68.3,102.45]):
        vin=panel-vd
        sys=4.5
        w=max(vin-vb,0)*ibat+max(vin-sys,0)*.015
        yield panel,vd,vin,ibat,vb,ta,theta,vin-vb-.262,vin-4.635,w,ta+w*theta
pvrows=report('solar','panel_loaded_V series_drop_V PV_V charge_A BAT_V ambient_C theta_K_W wake_margin_V fixed_4V5_DPM_margin_V charger_W junction_proxy_C',pv())
for panel in (6,9,12):
    for imax in [.088,.11]:
        print('U1 thermal at panel',panel,'V, drop 0.25 V, charge A',imax,'hottest proxy',round(max(r[-1] for r in pvrows if r[0]==panel and r[1]==.25 and r[3]==imax),2),'C before thermal regulation')
# Disable gate hot/cold leakage and RC sweeps with negative controls.
def inhibit():
    for vin,sink,cap,rdn,r in product([2.7,3.0,3.15,6,9,12],[13,100,180,250],[100,600,2000],[2.5e6,10e6],[9900,10100]):
        g=1/r+1/rdn
        plateau=(vin/r-sink*1e-6)/g
        # Linear constant leakage below 1V, ignore zener clipping above logic high.
        rise=-cap*1e-6/g*math.log(1-1/plateau) if plateau>1 else None
        yield vin,sink,cap,rdn,r,(plateau-1)*g*1e6,rise,vin/r*6.5*1e3,vin*vin/r*1e3
ce=report('disable','PV_V leakage_uA C_pF pull_down_ohm R42_ohm margin_uA rise_1V_us Q4_on_mV R42_mW',inhibit())
assert all(r[5]>0 for r in ce if r[1]<=100) and any(r[5]<0 for r in ce if r[1]>=180)
print('/CE min margin <=100uA leakage',round(min(r[5] for r in ce if r[1]<=100),2),'uA. Negative controls failed as intended.')

# Simulated discharge stress. Cell: instantaneous Rc plus polarisation Rp//Cp.
# Analytic response to a rectangular current pulse, bounded on the high side by
# freezing current at the initial divider value despite growing polarisation.
def pulse(v,rc,rp,tp,fu,pair,rs,load,ceff,sink):
    trip=375
    i=v/(rc+fu+pair+rs+load)
    sense=i*(pair+rs)
    if sense<.115: return None
    if sense<.400: trip=19200
    t=trip+15e3/sink  # Qg 15 nC / hypothetical constant drive current in uA
    tf=330*ceff
    exp=math.exp
    # filtered step plus filtered slower RC response
    k=1-exp(-t/tf)
    polar=i*rp*(1-exp(-t/tp))
    sag=i*(rc*k+rp*(1-(tp*exp(-t/tp)-tf*exp(-t/tf))/(tp-tf)))
    # Difference from filtered BAT immediately after load releases if V- follows raw positive.
    rebound=sag-polar
    d=v-sag
    c=d-i*pair
    vs=d-sense
    i2t=i*i*t*1e-6
    # One FET transitioning, other FET still resistive. Load line maximum at VDS=Vsrc/2
    # if reachable, using a Thevenin source. Inductor overshoot is assessed separately.
    imid=v/(2*(rc+fu+pair/2+rs+load))
    return (i,sense,trip,t,d,c,vs,rebound,max(0,rebound-.3)*1e6/2200,
            i2t,1000*i2t*rs,1000*i2t*pair,imid*v/2,i2t>=.095)
def hard_faults():
    for args in product([2.79,3.3,4.2],[.01,.035,.075,.15],[0,.075],[1000,10000],[.12,.24],[.03,.074,.13],
                        [.115,.125],[0,.5,1.5,4,10],[.10],[30,150,600]):
        z=pulse(*args)
        if z is not None: yield args+z
faults=report('faults','raw_V Rc_ohm Rp_ohm tau_p_us fuse_ohm pair_ohm R23_ohm external_ohm C21_uF driver_uA initial_A sense_V assumed_delay_us assumed_pulse_us DOUT_Vgs_proxy COUT_Vgs_proxy U3_BAT_minus_VM_V rebound_V inferred_clamp_uA_at_0p3 I2t_A2s shunt_mJ pair_mJ single_FET_line_peak_W above_nominal_melt',hard_faults())
for delay in [375,19200]:
    cases=[r for r in faults if r[12]==delay]
    print('Fault',delay,'us timer, rows',len(cases),'peak A',round(max(r[10] for r in cases),3),
          'I2t A2s',round(max(r[19] for r in cases),4),'shunt mJ',round(max(r[20] for r in cases),2),
          'single FET load-line max W',round(max(r[22] for r in cases),2))
    print('  alarms, COUT<2.5 V',sum(r[15]<2.5 for r in cases),'U3 BAT-VM<1.5 V',sum(r[16]<1.5 for r in cases),
          'rebound>0.3 V',sum(r[17]>.3 for r in cases),'I2t>=0.095',sum(r[-1] for r in cases))
assert max(r[10] for r in faults)<25 and any(r[-1] for r in faults) and any(r[17]>.3 for r in faults)
def counterfactuals():
    for cap in [.05,.1,1,2.2,4.7,10]:
        fs=[pulse(*r[:8],cap,r[9]) for r in faults if r[7]==0]
        yield cap,len(fs),min(r[5] for r in fs),min(r[6] for r in fs),max(r[7] for r in fs),sum(r[7]>.3 for r in fs)
for row in report('C21_sensitivity','effective_uF cases lowest_COUT_Vgs_proxy min_BAT_minus_VM_V max_rebound_V rebound_alarms',counterfactuals()):
    print('counterfactual C21',row[0],'uF. min supply, max rebound, count',*[round(x,3) for x in row[3:]])
def spikes():
    for nh,amps,us in product([5,50,250,1000],[1,5,16],[.05,.5,5,50]):
        rise=.001*nh*amps/us
        yield nh,amps,us,rise,4.2+rise,.0005*nh*amps*amps
sp=report('inductance','loop_nH starting_A decay_us Ldi_dt_V peak_plus_4V2_V stored_uJ',spikes())
assert any(r[-2]>=20 for r in sp)
# Simultaneous OVP + discharge. Do not assign a protection delay to these states.
for a in [.5,1,2,5]:
    print('Illustrative sustained',a,'A shunt heating',round(a*a*.125,3),'W. No timed opening credit.')
def blocker():
    # Pre-diode source, diode drop hypotheses and series copper/contact assumptions
    for v,diode,rpath,ma in product([4.5,4.75,5,5.25,5.5,6,7.5,9],[0,.25,.5,.65],[.16,.33,.60],[15,103,125,220]):
        vin=v-diode-rpath*ma/1000
        yield v,diode,rpath,ma,diode*ma,vin,vin-4.635,vin-4.221-.33*1.03,vin-4.221-.262
d1=report('D1','loaded_panel_V D1_proxy_drop_V extra_loop_ohm current_mA D1_mW PV_V fixed4V5_margin_V track_proxy_V wake_proxy_V',blocker())
assert all(r[6]>0 for r in d1 if r[0]==6) and any(r[6]<0 for r in d1 if r[0]==5)
print('D1 minimum modeled headroom relative to 4.635V, 6V loaded source',round(min(r[6] for r in d1 if r[0]==6),3),'V')
tau=2e6/3*1.01*120e-9
print('C9 120 nF divider settling. 1s fractional residual',format(math.exp(-1/tau),'.3g'),' excluding acquisition current and leakage')
def charge_path():
    for nom,target,q,extra,scale,k in product([100,120,150],[80,100,120,150,200],[30,74,130],[0,15,30],[-5,5],[.9,1,1.1]):
        r=nom+scale
        ma=target*k
        yield nom,target,q,r,extra,ma,35-(q+r+extra)*ma/1000
cc=report('OCC','nominal_shunt_mOhm profile_mA pair_mOhm R23_mOhm added_mOhm charge_mA OCC_margin_mV',charge_path())
for nom,target in product([100,120,150],[80,100,120,150,200]):
    mm=min(r[-1] for r in cc if r[0]==nom and r[1]==target)
    print('Charge profile',target,'mA R23',nom,'mOhm extended path margin',round(mm,3),'mV to 35mV comparator. Excludes Vminus bias.')
assert math.isclose(min(r[-1] for r in cc if r[0]==120 and r[1]==100),3.65)
# Hypothetical C30 VM-to-VSS, no bias current, rectangular step, no parasitic coupling.
# Compare the timing at nominal, fast-VM/slow-BAT and slow-VM/fast-BAT.
# Steady-state external sense is fixed until interruption. Exact equality does
# not cross the SCC threshold in finite time, and the longer OCD timer may win.
def filtered():
    for nominal,bscale,vscale in product([0,15,22,33],[1],[1]):
        scales=[(1,1),(1.2*1.01,.8*.99),(.8*.99,1.2*1.01)]
        for bscale,vscale in scales:
            tb=33*bscale
            tv=nominal*2.2*vscale
            vals=[]
            for row in faults:
                v,rc,rp,tp,fu,pair,rs,load,ceff,sink,i,sense=row[:12]
                def timer(h,delay):
                    if h>=sense:return math.inf
                    return delay-tv*math.log(1-h/sense)
                trip=min(timer(.4,375),timer(.115,19200))
                if not math.isfinite(trip):continue
                t=trip+15e3/sink
                pol=i*rp*(1-math.exp(-t/tp))
                sag=i*(rc*(1-math.exp(-t/tb))+rp*(1-(tp*math.exp(-t/tp)-tb*math.exp(-t/tb))/(tp-tb)))
                vm0=sense*(1-math.exp(-t/tv)) if tv else sense
                # Following release, external VM and BAT follow v-pol*exp(-x/tp).
                # Difference of their filtered responses. Sample 0..1ms logarithmically.
                rb=sag-pol*tp/(tp-tb)
                rv=v-vm0-pol*tp/(tp-tv)
                slow=pol*tp*(1/(tp-tb)-1/(tp-tv))
                def diff(x):
                    return rb*math.exp(-x/tb)+slow*math.exp(-x/tp)-(rv*math.exp(-x/tv) if tv else 0)
                peak=max(diff(x) for x in [0]+[10**(k/10) for k in range(-10,31)])
                vals.append((peak,trip-row[12],i*i*t*1e-6,v-sag-vm0,load))
            # The common step is deliberately forced at the EXTERNAL nodes to stress initial charge/removal.
            # At C30 DNP the unfiltered node is assumed to move instantaneously.
            if tv==0:rise,fall=4.2,0
            elif math.isclose(tb,tv):rise,fall=0,0
            else:
                x=math.log(tv/tb)/(1/tb-1/tv)
                err=4.2*(math.exp(-x/tv)-math.exp(-x/tb))
                rise,fall=max(0,-err),max(0,err)
            yield (nominal,tb,tv,len(vals),max(a[0] for a in vals),sum(a[0]>.3 for a in vals),
                   max(a[1] for a in vals if a[-1]==0),max(a[1] for a in vals),max(a[2] for a in vals),
                   min(a[3] for a in vals),rise,fall)
comp=report('C30_study','DNP_if_zero_nF tau_BAT_us tau_VM_us N max_sampled_release_V alarms_above_0p3 added_hard_trip_us added_any_trip_us peak_A2s min_BAT_minus_VM_V common_step_up_peak_V common_step_down_peak_V',filtered())
for r in comp:
    print('VM study',r[0],'nF, RCs',round(r[1],3),round(r[2],3),'us, release >0.3 count',r[5],'forced step largest positive differential V',round(max(r[-2:]),3))
assert any(r[5]>0 for r in comp if r[0]==0)
assert any(r[-1]>.3 for r in comp if r[0]==22)
print('COMPUTATION COMPLETE. No hardware passes assigned. Independent bench evidence required.')
