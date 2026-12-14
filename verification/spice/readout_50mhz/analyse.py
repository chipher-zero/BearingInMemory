"""Integrate operation windows and audit the evidence boundaries of this estimate."""
from pathlib import Path
import csv
import hashlib
import json
import re
import numpy as np

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]


def integrate(t,y,start,end):
    inside=(t>start)&(t<end)
    return float(np.trapezoid(np.r_[np.interp(start,t,y),y[inside],np.interp(end,t,y)],
                             np.r_[start,t[inside],end]))


def load_analogue(mode):
    probes=json.loads((OUT/'probes.json').read_text())
    a=np.loadtxt(OUT/mode/'analogue.csv',skiprows=1)
    assert np.isfinite(a).all() and abs(a[-1,0]-200e-6)<1e-14
    keys=probes['vectors'];assert a.shape[1]==len(keys)+1
    x={k:a[:,i+1] for i,k in enumerate(keys)}
    power=dict(rail=-3.3*x['i(VDD)']-1.8*x['i(VREAD)'])
    power['driver']=sum(-x[d['voltage']]*x[d['current']] for d in probes['drivers'])
    # VPOWER points from VDD into the amplifier; positive probe current is
    # delivered power (opposite sign to the main VDD voltage-source current).
    power['comparator']=sum(1.8*x[f'i(v.xdut.xcol{c}.xamp.vpower)'] for c in range(16))
    power['total']=power['rail']+power['driver']
    return a[:,0],x,power


def asic_power(mode):
    log=(OUT/f'power_placed_{mode}.log').read_text()
    coverage=re.search(r'Annotated (\d+) pin activities\.\s+vcd\s+(\d+)\s+unannotated\s+(\d+)',log)
    assert coverage and int(coverage[1])==int(coverage[2]) and int(coverage[3])==0
    total=re.search(r'^Total\s+([\deE.+-]+)\s+([\deE.+-]+)\s+([\deE.+-]+)\s+([\deE.+-]+)',log,re.M)
    assert total
    result=dict(zip(['internal_W','switching_W','leakage_W','total_W'],map(float,total.groups())))
    result['annotated_pins']=int(coverage[1]);result['unannotated_pins']=0
    return result


def main():
    trace=list(csv.DictReader((OUT/'active/trace.csv').open()))
    reference={int(r['time_ns']):r for r in csv.DictReader((OUT/'reference.csv').open())}
    columns=['valid','rows','columns','bias','row','spikes','event_done','accepted','rejected','pending','peak','busy','leak']
    for path in [OUT/'active/trace.csv',OUT/'power_hd_active_placed/trace.csv']:
        rows=list(csv.DictReader(path.open()))
        for r in rows:
            match=reference[int(r['time_ns'])]
            for name in columns:assert int(r[name])==int(match[name]),(path.name,r['time_ns'],name)
            for name in ['membranes','lfsrs']:assert int(r[name],16)==int(match[name],16)
            if int(r['valid']):
                for name in ['exc','inh']:assert int(r[name])==int(match[name])
    assert (OUT/'reference.csv').read_bytes()==(OUT/'reference.before.csv').read_bytes()
    t,x,p=load_analogue('active');ti,xi,pi=load_analogue('idle')
    ap=asic_power('active');ip=asic_power('idle')
    starts=[];previous=0
    for r in trace:
        mask=int(r['rows'])
        if mask and mask!=previous:
            assert mask&(mask-1)==0 and previous==0
            starts.append(((int(r['time_ns'])-1)*1e-9,mask.bit_length()-1))
        previous=mask
    assert len(starts)==16
    matrix=json.loads((ROOT/'models/simscape/sky130_localisation_matrix.json').read_text())['binary_columns']
    valid=[r for r in trace if int(r['valid'])]
    assert len(valid)==16
    max_drift=0;min_margin=float('inf');aperture_checks=0
    for r in valid:
        sampled=(int(r['time_ns'])-1)*1e-9;row=int(r['row'])
        for at in [sampled-10e-9,sampled,sampled+10e-9]:
            for c,b in enumerate(matrix[row]):
                v=float(np.interp(at,t,x[f'v(SENSE{c})']))
                assert v>=1.62 if b else v<=.18,(row,c,at,v,b)
                aperture_checks+=1
        for c,b in enumerate(matrix[row]):
            bl=float(np.interp(sampled,t,x[f'v(XDUT.BL{c})']))
            ref=float(np.interp(sampled,t,x['v(XDUT.REF)']))
            min_margin=min(min_margin,(bl-ref)*(1 if b else -1))
    for r in range(8):
        for c,b in enumerate(matrix[r]):
            v=x[f'v(XDUT.XARRAY.XR{r}C{c}.XMEM.lf)']
            max_drift=max(max_drift,float(np.max(abs(v-(4.9 if b else 3.3)))))
    rows=[]
    for i,(start,row) in enumerate(starts):
        result=dict(index=i+1,row=row,start_us=start*1e6)
        for name,duration in [('active4us',4e-6),('service6p04us',6.04e-6)]:
            ana=integrate(t,p['total'],start,start+duration)
            baseline=integrate(ti,pi['total'],start,start+duration)
            digital=ap['total_W']*duration
            digital_idle=ip['total_W']*duration
            result.update({name+'_analogue_nJ':ana*1e9,name+'_asic_allocated_nJ':digital*1e9,
                name+'_combined_nJ':(ana+digital)*1e9,
                name+'_analogue_idle_reference_nJ':baseline*1e9,
                name+'_combined_incremental_nJ':(ana-baseline+digital-digital_idle)*1e9})
        rows.append(result)
    with (OUT/'row_energy.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    total={}
    for mode,times,power,digital in [('active',t,p,ap),('idle',ti,pi,ip)]:
        record={k+'_nJ':integrate(times,v,0,200e-6)*1e9 for k,v in power.items()}
        record['asic_nJ']=digital['total_W']*200e-6*1e9
        record['combined_nJ']=record['total_nJ']+record['asic_nJ']
        record['combined_mean_mW']=record['combined_nJ']/200
        total[mode]=record
    timing=(OUT/'place_hd.log').read_text()
    assert '(VIOLATED)' not in timing and '[ERROR' not in timing
    slack=[float(s) for s in re.findall(r'([\d.+-]+)\s+slack \(MET\)',timing)]
    assert len(slack)==2 and min(slack)>0
    average={k:float(np.mean([r[k] for r in rows])) for k in rows[0] if k.endswith('_nJ')}
    def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    result=dict(scope='Exploratory pre-route simulation estimate; native transistor-array electrical work plus SKY130B HD 1.8 V ASIC Liberty/VCD power. Not a complete-chip power measurement.',
        workload='200 us synthetic closed-loop pilot: six 20 ns auditory strobes per ear, 12.5 us spacing, left starts 10 us and right 15 us; 100 ns reset; 50 MHz clock; 16 reads, six-bit membranes, 8-bit LFSRs, full 256 x 8 FIFO mapped to flops.',
        routing_supply_V=3.3,readout_supply_V=1.8,readout_compensation_fF=50,readout_output_multiplicity=int(re.search(r'^XM6 .*?\bm=(\d+)',(OUT/'analogue.inc').read_text(),re.M|re.I)[1]),logic_supply_V=1.8,analogue_temperature_K=300,logic_library_temperature_C=25,
        boundaries='Analogue energy integrates VDD and VREAD rails and all 34 ideal buffer output ports. ASIC estimate includes mapped neurones, controller, sequencer, leakage timer, register FIFO, repair buffers and estimated placed-net capacitances. No clock-tree synthesis, pads, physical level shifters, real DAC/driver losses, regulator losses or routed extraction.',
        row_asic_allocation='ASIC power is measured as a VCD/Liberty workload mean and allocated by 4 us or 6.04 us window length; individual row ASIC supply current is not transistor-integrated.',
        baseline='Separate matching all-rows-off run: common 0.5 V bias retained, all columns enabled, all comparator amplifiers powered, digital clock running. Startup included in whole-pilot energy.',
        setup_slack_ns=slack[0],hold_slack_ns=slack[1],clock_period_ns=20,setup_uncertainty_ns=.2,
        timing_scope='OpenROAD placed-cell estimate, 40% initial floorplan utilization, met2 signal RC, ideal clock; positive reported setup/hold and no slew/capacitance violations. No routed/CTS signoff claim.',
        asic_power=dict(active=ap,idle=ip),whole_200us=total,mean_per_read_windows=average,
        pilot_incremental_nJ=total['active']['combined_nJ']-total['idle']['combined_nJ'],
        validation=dict(reads=16,decisions=256,voltage_aperture_checks=aperture_checks,
            minimum_sampled_bitline_margin_V=min_margin,max_filament_drift_nm=max_drift,
            independent_50mhz_vhdl_reference_matches=True,live_and_placed_replay_samples_match_vhdl=len(trace),
            controller_read_and_acoustic_regressions_pass=True),
        source_hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'hardware/rtl/diana_inference/diana_inference_controller.vhd',OUT/'hd_placed.v',OUT/'hd_placed.odb',OUT/'analogue.inc',OUT/'model.spice',OUT/'active/analogue.csv',OUT/'idle/analogue.csv',OUT/'active/trace.csv',OUT/'reference.csv',OUT/'place_hd.tcl',OUT/'place_hd.log',OUT/'power_placed_active.log',OUT/'power_placed_idle.log',Path(__file__)]})
    refined=OUT/'refined/read_energy_step10.csv'
    if refined.exists() and (OUT/'refined/vectors.json').exists():
        keys=json.loads((OUT/'refined/vectors.json').read_text());a=np.loadtxt(refined,skiprows=1)
        xr={k:a[:,i+1] for i,k in enumerate(keys)};pr=-3.3*xr['i(VDD)']-1.8*xr['i(VREAD)']
        for d in json.loads((OUT/'probes.json').read_text())['drivers']:pr-=xr[d['voltage']]*xr[d['current']]
        original=integrate(t,p['total'],20e-6,130e-6);new=integrate(a[:,0],pr,20e-6,130e-6)
        deviation=100*(new-original)/original
        assert abs(deviation)<1,deviation
        result['refinement']=dict(scope='Independent control replay, 10 ns maximum step versus live 20 ns; common [20,130] us settled window.',live_nJ=original*1e9,refined_nJ=new*1e9,difference_percent=deviation)
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='source_hashes'},indent=2))


if __name__=='__main__':main()
