#!/usr/bin/env python3
"""Summarize accepted floating-supply tests and draw measured waveforms."""
from pathlib import Path
import csv
import hashlib
import json
import re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/'build/sky130_operations/drive16_ref20mV/wakeup'


def load(name):
    path=OUT/(name+'.csv')
    keys=path.open().readline().lower().split()
    a=np.loadtxt(path,skiprows=1)
    assert a.shape[1]==len(keys) and np.isfinite(a).all()
    return dict(zip(keys,a.T))


def settled(t,y,start,target,tolerance):
    ii=np.flatnonzero(t>=start);bad=np.flatnonzero(abs(y[ii]-target)>tolerance)
    index=bad[-1]+1 if len(bad) else 0
    assert index<len(ii)
    return float(t[ii[index]]-start)


def main():
    suites={key:json.loads((OUT/(key+'_results.json')).read_text()) for key in ['nominal','corners','sensitivity','array']}
    assert all(s['passed'] for s in suites.values())
    digest=hashlib.sha256((HERE.parents[2]/'verification/spice/readout_low_voltage/historical_3v3/opamp5v.spice').read_bytes()).hexdigest()
    assert all(s['source_opamp_sha256']==digest for s in suites.values())
    fixtures={r['name']:r for s in suites.values() for r in s['observations']}
    for name in fixtures:
        log=(OUT/(name+'.log')).read_text()
        assert not re.search(r'warning|error|failed|timestep too small|aborted',log,re.I),name
    rows=[]
    for r in fixtures.values():
        for c in r['channels']:
            rows.append(dict(fixture=r['name'],corner=r['corner'],temperature_C=r['temperature_C'],
                history=r['history'],off_us=r['off_us'],rail_cap_pF=r['extra_rail_cap_pF'],
                output_load_pF=r['output_load_pF'],channel=c.get('column',c['bit']),
                bit=c['bit'],ready_s=c['ready_s']))
    with (OUT/'wakeup_measurements.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    def worst(rs):
        return max((dict(c,fixture=r['name']) for r in rs for c in r['channels']),key=lambda c:c['ready_s'])
    nominal=suites['nominal']['observations'];array=suites['array']['observations'][0]
    x=load(array['name']);t=x['time'];start=array['on_time_s']
    ref_time=settled(t,x['v(xdut.ref)'],start,.020,.0002)
    rail_time=max(settled(t,x['v(ampp)'],start,3.3,.033),settled(t,x['v(ampn)'],start,0,.033))
    corner_worst=worst(suites['corners']['observations'])
    fine=[]
    for history in ['cold','opposite']:
        coarse=next(r for r in nominal if r['history']==history and r['extra_rail_cap_pF']==0)
        refined=next(r for r in suites['sensitivity']['observations'] if r['history']==history and r['step_ns']==5)
        fine.extend(abs(c['ready_s']-d['ready_s']) for c,d in zip(coarse['channels'],refined['channels']))
    summary=dict(passed=True,source_opamp_sha256=digest,unique_fixtures=len(fixtures),
        measured_channel_cases=len(rows),nominal_cold=worst([r for r in nominal if r['history']=='cold']),
        nominal_retained=worst([r for r in nominal if r['history']=='opposite']),
        corner_worst=corner_worst,sensitivity_worst=worst(suites['sensitivity']['observations']),
        array_worst=worst([array]),array_rail_settling_s=rail_time,
        array_reference_settling_1percent_s=ref_time,array_reference_min_V=float(x['v(xdut.ref)'].min()),
        array_min_V=array['min_observed_V'],array_max_V=array['max_observed_V'],
        max_timestep_ready_change_s=max(fine),candidate_guard_s=1e-6,
        definition='From start of 100 ns connection edge until supplies within 1% and correct output below 0.33 V or above 2.97 V, remaining valid to trace end (at least 5 us).',
        scope='3.3 V, unchanged eight-MOS op-amp; both rails disconnect, no latch/reset, inputs remain connected. Standalone read inputs 1.902/110.008 mV versus 20 mV. One TT actual 8x16 array case. Corner tests isolated comparator only; no mismatch/physical power-switch or extracted-well implementation.',
        suites={k:len(s['observations']) for k,s in suites.items()})
    (OUT/'wakeup_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none'})
    fig,axs=plt.subplots(4,1,figsize=(10,10.5),sharex=True,constrained_layout=True)
    us=(t-start)*1e6
    axs[0].plot(us,x['v(ampp)'],label='Comparator VDD pin',color='#09677a')
    axs[0].plot(us,x['v(ampn)'],label='Comparator VSS pin',color='#b45a21')
    axs[0].set_ylabel('Supply pins (V)');axs[0].legend(ncol=2,fontsize=9)
    axs[1].plot(us,x['v(xdut.bl0)']*1e3,label='BL0: HRS',color='#09677a')
    axs[1].plot(us,x['v(xdut.bl1)']*1e3,label='BL1: LRS',color='#b45a21')
    axs[1].plot(us,x['v(xdut.ref)']*1e3,label='Shared reference',color='#7d4b92')
    axs[1].set_ylabel('Input nodes (mV)');axs[1].legend(ncol=3,fontsize=9)
    axs[2].plot(us,x['v(sense0)'],label='Column 0: new decision 0',color='#09677a')
    axs[2].plot(us,x['v(sense1)'],label='Column 1: new decision 1',color='#b45a21')
    axs[2].axvline(summary['array_worst']['ready_s']*1e6,color='#536760',ls='--',label='All 16 valid')
    axs[2].set_ylabel('Array outputs (V)');axs[2].legend(fontsize=9)
    w=next(r for r in suites['corners']['observations'] if r['name']==corner_worst['fixture'])
    y=load(w['name']);ut=(y['time']-w['on_time_s'])*1e6
    axs[3].plot(ut,y['v(outc0)'],label='SS / -40°C: HRS output',color='#09677a')
    axs[3].plot(ut,y['v(outc1)'],label='SS / -40°C: LRS output',color='#b45a21')
    axs[3].axvline(corner_worst['ready_s']*1e6,color='#536760',ls='--',label='Worst screened ready time')
    axs[3].set_ylabel('Isolated outputs (V)');axs[3].legend(fontsize=9)
    for ax in axs:
        ax.axvspan(0,.1,color='#09677a',alpha=.10)
        ax.axvline(0,color='#536760',lw=.7)
        ax.grid(alpha=.18);ax.spines[['top','right']].set_visible(False)
    for ax in [axs[2],axs[3]]:
        for level in [.33,2.97]:ax.axhline(level,color='#999999',ls=':',lw=.8)
        ax.set_ylim(-.1,3.5)
    axs[-1].set_xlim(-.15,1.2);axs[-1].set_xlabel('Time from start of supply reconnection (µs); shaded edge = 100 ns')
    fig.savefig(OUT/'wakeup_waveforms.svg');fig.savefig(OUT/'wakeup_waveforms.png',dpi=150);plt.close(fig)
    paths=[HERE/'verify_wakeup.py',Path(__file__),HERE.parents[2]/'verification/spice/readout_low_voltage/historical_3v3/opamp5v.spice',HERE/'pdk_models.spice',
        OUT/'wakeup_summary.json',OUT/'wakeup_measurements.csv',OUT/'wakeup_waveforms.svg',OUT/'wakeup_waveforms.png']
    for name in fixtures:paths.extend(OUT/(name+suffix) for suffix in ['.spice','.log','.csv','.json'])
    paths.extend(OUT/(k+'_results.json') for k in suites)
    manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    (OUT/'wakeup_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
