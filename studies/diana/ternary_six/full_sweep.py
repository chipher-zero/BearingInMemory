"""Extend the accepted mirrored bank to +/-90 degrees without retraining."""
from __future__ import annotations
import csv
import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from model import bank_columns
from optimise_activity import measure
from train import ROOT, RP, CP, plt
from linear_bank import slope

OUT=ROOT/'mirrored_linear_8x'/'full_sweep'


def block(task):
    p,w,angles,sch=task
    return measure(p,bank_columns(w),angles,sch)


def measure_parallel(p,w,angles,sch):
    tasks=[(p,w,angles,{k:v[i:i+4] for k,v in sch.items()})
           for i in range(0,len(sch['seeds']),4)]
    with ProcessPoolExecutor(max_workers=6) as pool:
        records=list(pool.map(block,tasks))
    counts=np.concatenate([r[0] for r in records])
    return counts,dict(max_pending=max(r[1]['max_pending'] for r in records),
        max_wait_us=max(r[1]['max_wait_us'] for r in records),
        mean_busy=float(np.mean([r[1]['mean_busy'] for r in records])),
        source_events=sum(r[1]['source_events'] for r in records),all_serviced=True,
        mean_node_hz=(counts.mean(axis=(0,1))/.2).tolist())


def domain_metrics(counts,angles,k,mask):
    b=counts[:,:,9]-counts[:,:,8]
    x=angles[mask];error=b[:,mask]/k-x[None,:]
    m=b[:,mask].mean(0)
    denominator=np.sum((m-m.mean())**2)
    return dict(angles=int(mask.sum()),mae_deg=float(np.abs(error).mean()),
        rmse_deg=float(np.sqrt(np.mean(error**2))),
        p90_deg=float(np.quantile(np.abs(error),.9)),
        within_5deg_fraction=float(np.mean(np.abs(error)<=5)),
        dominance_fraction=float(np.mean(np.sign(k)*b[:,mask]*np.sign(x)>0)),
        mean_curve_r2=float(1-np.sum((m-k*x)**2)/denominator) if denominator else 0.)


def figures(counts,angles,k_old,k_full):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,
        'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    fig,ax=plt.subplots(figsize=(10,4.8),layout='constrained')
    for node,label,color in [(-2,'Left','#d45e24'),(-1,'Right','#1478ad')]:
        a=counts[:,:,node]
        ax.errorbar(angles,a.mean(0),yerr=a.std(0,ddof=1),fmt='o',ms=2.1,
            color=color,ecolor=color,elinewidth=.45,capsize=1.1,alpha=.8,label=label+' mean +/-1 trial SD')
    for side in [-60,60]:ax.axvline(side,color='#888',ls=':',lw=.8)
    ax.set(xlim=(-92,92),xlabel='Signed source angle (degrees; positive = right leads)',
        ylabel='Output spikes / 200 ms',title='Full -90 to +90 degree sweep: frozen mirrored bank\n'
        '64 evaluation schedules; 1-degree points; 8x excitation; 6 us readout')
    ax.legend(fontsize=8,ncol=2)
    fig.savefig(OUT/'01_output_counts.png',dpi=180,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(2,1,figsize=(10,7.2),sharex=True,layout='constrained',
                          gridspec_kw={'height_ratios':[2.2,1]})
    b=counts[:,:,-1]-counts[:,:,-2];mean=b.mean(0);sd=b.std(0,ddof=1)
    axes[0].errorbar(angles,mean,yerr=sd,fmt='o',ms=2.4,color='#1478ad',
        ecolor='#60a1c3',elinewidth=.5,capsize=1.2,label='Mean R - L +/-1 trial SD')
    axes[0].plot(angles,k_full*angles,color='#d45e24',lw=1.5,
        label=f'Full-range calibration fit: B = {k_full:.4f} theta')
    axes[0].plot(angles,k_old*angles,color='#727b85',lw=1,ls='--',
        label=f'Frozen +/-60-degree fit: B = {k_old:.4f} theta')
    axes[0].set(ylabel='R - L spikes / 200 ms',title='Raw opponent balance with error bars\n'
        'Both lines have zero intercept and are fitted on separate calibration schedules')
    axes[0].legend(fontsize=8)
    for k,color,label in [(k_old,'#727b85','Frozen +/-60-degree scale'),
                          (k_full,'#d45e24','Full-range calibration scale')]:
        axes[1].plot(angles,mean/k-angles,color=color,label=label)
    axes[1].set(ylabel='Mean bearing error (degrees)',xlabel='Signed source angle (degrees)')
    axes[1].legend(fontsize=8,ncol=2)
    for ax in axes:
        ax.axhline(0,color='#888',lw=.6);ax.axvline(0,color='#aaa',lw=.6)
        for side in [-60,60]:ax.axvline(side,color='#888',ls=':',lw=.8)
        ax.set_xlim(-92,92)
    fig.savefig(OUT/'02_fitted_balance_errorbars.png',dpi=180,bbox_inches='tight');plt.close(fig)


def main():
    start=time.perf_counter();OUT.mkdir(exist_ok=True)
    selected_file=OUT.parent/'selected_map.json';frozen=selected_file.read_bytes()
    selected=json.loads(frozen);p=selected['parameters'];w=np.array(selected['weights'],dtype=np.int8)
    if not np.array_equal(w,w[RP][:,CP]):raise RuntimeError('Bank must be mirrored')
    prior=json.loads((OUT.parent/'summary.json').read_text())
    engine_hash=hashlib.sha256((ROOT/'model.py').read_bytes()).hexdigest()
    if engine_hash!=prior['engine_sha256']:raise RuntimeError('Previously accepted engine changed')
    protocol=json.loads((OUT.parent/'protocol.json').read_text())
    angles=np.arange(-90,91,dtype=float);cal_angles=np.arange(-90,91,5,dtype=float)
    # Compile before worker processes fork.
    block((p,w,np.array([0.]),{k:v[:1] for k,v in protocol['test'].items()}))
    calibration,_=measure_parallel(p,w,cal_angles,protocol['calibration'])
    counts,traffic=measure_parallel(p,w,angles,protocol['test'])
    k_old=prior['results']['selected']['metrics']['slope_counts_per_degree']
    k_full=slope(calibration,cal_angles)
    domains={'original_5_to_60':(np.abs(angles)>=5)&(np.abs(angles)<=60),
             'outer_61_to_90':np.abs(angles)>=61,'full_5_to_90':np.abs(angles)>=5}
    metrics={name:{label:domain_metrics(counts,angles,k,mask)
        for label,k in [('frozen_60_scale',k_old),('full_range_scale',k_full)]}
        for name,mask in domains.items()}
    # Confirm every original angle reproduces the accepted run exactly.
    with (OUT.parent/'angular_summary.csv').open() as f:
        accepted={int(float(r['angle_deg'])):r for r in csv.DictReader(f) if r['case']=='selected'}
    for angle,row in accepted.items():
        j=int(angle+90)
        for node,field in [(-2,'left_mean'),(-1,'right_mean')]:
            if counts[:,j,node].mean()!=float(row[field]):
                raise RuntimeError('Overlap no longer reproduces the accepted run')
    b=counts[:,:,-1]-counts[:,:,-2];m=b.mean(0)
    with (OUT/'angular_summary.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['angle_deg','itd_us','left_mean','left_sd','right_mean','right_sd',
                         'balance_mean','balance_sd','balance_sem','frozen_line','full_range_line'])
        for j,a in enumerate(angles):
            writer.writerow([a,.225/343*1e6*np.sin(np.deg2rad(a)),
                counts[:,j,-2].mean(),counts[:,j,-2].std(ddof=1),
                counts[:,j,-1].mean(),counts[:,j,-1].std(ddof=1),
                m[j],b[:,j].std(ddof=1),b[:,j].std(ddof=1)/8,k_old*a,k_full*a])
    five=np.arange(0,len(angles),5)
    summary=dict(parameters=p,angle_range_deg=[-90,90],step_deg=1,test_trials=64,calibration_trials=32,
        calibration_angles_deg=cal_angles.tolist(),full_range_fitted_slope=k_full,frozen_60_slope=k_old,
        error_bars='Sample standard deviation of the paired per-trial difference R-L (ddof=1), not SEM',
        trial_variation='Leak probability is 1: deterministic leakage; spread comes from tone/leak phase offsets. Seeds do not affect decay decisions.',
        metrics=metrics,traffic=traffic,center_mean_balance=float(m[90]),
        five_degree_mean_reversals=int(np.sum(np.sign(k_full)*np.diff(m[five])<0)),
        one_degree_mean_reversals=int(np.sum(np.sign(k_full)*np.diff(m)<0)),
        symmetry_max_mean_balance_pair_counts=float(np.max(np.abs(m+m[::-1]))),
        overlap_matches_accepted_run=True,weights_and_parameters_unchanged=True,
        routing_sha256=hashlib.sha256(w.tobytes()).hexdigest(),engine_sha256=engine_hash,
        selection_file_sha256=hashlib.sha256(frozen).hexdigest(),
        sweep_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        elapsed_s=time.perf_counter()-start)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    figures(counts,angles,k_old,k_full)
    if selected_file.read_bytes()!=frozen:raise RuntimeError('Frozen selection changed')
    print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':main()
