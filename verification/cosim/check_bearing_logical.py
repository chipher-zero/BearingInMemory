#!/usr/bin/env python3
"""Fast fixed-weight bearing evaluation with the new, RTL-checked service timing.

Default is a bounded coarse pilot, not the full publication protocol. --full
uses the retained 32 calibration/64 test schedules and every integer angle.
No SPICE/Simscape plant runs here; electrical qualification stays separate.
"""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import time
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'studies/diana/ternary_six')]
from noise_twin import CASES,prepare,events
from studies.diana.miniaturised.engine import _simulate


def run_wave(job):
    case,wave_seed,seed,phase,directions,matrix=job
    bank=np.array(matrix['binary_columns'],dtype=np.int64)
    rows=np.array(matrix['row_logical_nodes'],dtype=np.int64)
    dest=np.array(matrix['destination_logical_nodes'],dtype=np.int64)
    thresholds=np.array([3,3]+[7]*6+[2,2],dtype=np.int64)
    wave=prepare(wave_seed,case)
    counts=[];reads=pending=0;wait=0.
    for angle in directions:
        t,k,s=events(wave,case,angle)
        t=np.rint(t/10).astype(np.int64)*10
        raw=_simulate(t,k,s,bank,thresholds,2,3010,3010,30,312000,
            phase,224,1,-16,seed,True,0,50_000_000,250_000_000,
            256,10,False,50000,rows,dest)
        assert np.array_equal(raw[3],raw[4]),'Accepted source event failed to drain'
        assert raw[5][1]<=256
        counts.append(raw[0]);reads+=int(raw[5][0])
        pending=max(pending,int(raw[5][1]));wait=max(wait,float(raw[5][3]/1000))
    return np.array(counts),reads,pending,wait


def write_response_outputs(report,data,calibration,out):
    # Report the nonlinear transfer response directly. No straight-line angle
    # decoder, MAE, RMSE or regression-based accuracy is used here.
    report.pop('metrics',None);report.pop('calibration_slope_refitted',None)
    angles=np.array(report['angles_deg']);nonzero=angles!=0
    response=[]
    for c,case in enumerate(report['cases']):
        balance=data[c,:,:,-1]-data[c,:,:,-2]
        means=balance.mean(0)
        response.append(dict(case=case,
            mean_curve_reversals=int(np.sum(np.diff(means)<0)),
            mean_curve_flat_steps=int(np.sum(np.diff(means)==0)),
            mean_hemisphere_fraction=float(np.mean(means[nonzero]*np.sign(angles[nonzero])>0)),
            trial_hemisphere_fraction=float(np.mean(balance[:,nonzero]*np.sign(angles[nonzero])>0))))
    report['response_summary']=response
    report['evaluation']='Raw OL/OR counts and nonlinear R-L response versus angle; variability and hemisphere signs. No fitted angle-error metric.'
    (out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    with (out/'angular_summary.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['case','angle_deg','left_mean','right_mean','left_sd','right_sd','balance_mean','balance_sd'])
        for c,case in enumerate(report['cases']):
            for j,angle in enumerate(angles):
                counts=data[c,:,j,-2:];b=counts[:,1]-counts[:,0]
                writer.writerow([case,angle,*counts.mean(0),*counts.std(0,ddof=1),b.mean(),b.std(ddof=1)])
    np.savez_compressed(out/'trial_counts.npz',test=data,calibration=calibration)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for mode in ('balance','output_counts'):
        fig,axes=plt.subplots(2,4,figsize=(15,7),sharex=True)
        for c,(case,ax) in enumerate(zip(report['cases'],axes.flat)):
            if mode=='balance':
                values=data[c,:,:,-1]-data[c,:,:,-2]
                mean,sd=values.mean(0),values.std(0,ddof=1)
                ax.plot(angles,mean,color='#176b93');ax.fill_between(angles,mean-sd,mean+sd,color='#176b93',alpha=.18)
                ax.axhline(0,color='0.6',lw=.7)
            else:
                for node,label,color in ((8,'OL','#176b93'),(9,'OR','#b14d28')):
                    values=data[c,:,:,node];mean,sd=values.mean(0),values.std(0,ddof=1)
                    ax.plot(angles,mean,label=label,color=color);ax.fill_between(angles,mean-sd,mean+sd,color=color,alpha=.13)
                if c==0: ax.legend(frameon=False)
            ax.set_title(case);ax.grid(alpha=.2);ax.set_xlabel('Source angle (deg)')
            ax.set_ylabel('R-L spikes / 200 ms' if mode=='balance' else 'Output spikes / 200 ms')
        fig.suptitle(f"Fixed-weight logical inference, new read timing: {report['test_waveforms_per_condition']} waveforms per condition; mean +/- trial SD")
        fig.tight_layout();fig.savefig(out/f'{mode}.png',dpi=160);fig.savefig(out/f'{mode}.svg');plt.close(fig)
    print(json.dumps(report),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full',action='store_true')
    parser.add_argument('--summarise-existing',action='store_true',help='Regenerate unfitted response summaries/plots from retained trial counts')
    parser.add_argument('--workers',type=int,default=6)
    parser.add_argument('--output',type=Path,default=ROOT/'build/verification/logical_bearing')
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    if args.summarise_existing:
        report=json.loads((args.output/'results.json').read_text())
        with np.load(args.output/'trial_counts.npz') as saved:
            write_response_outputs(report,saved['test'],saved['calibration'],args.output)
        return
    source=ROOT/'models/simscape/sky130_localisation_matrix.json'
    matrix=json.loads(source.read_text())
    protocol_path=ROOT/'studies/diana/miniaturised/protocol.json'
    protocol=json.loads(protocol_path.read_text())
    angles=np.arange(-90,91,1 if args.full else 15,dtype=float)
    calibration_angles=np.arange(-90,91,5 if args.full else 15,dtype=float)
    cases=[c[0] for c in CASES]
    traffic=dict(reads=0,max_pending=0,max_wait_us=0.,all_serviced=True)
    started=time.monotonic()
    def evaluate(schedule,conditions,directions,limit):
        n=len(schedule['seeds']) if args.full else limit
        data=np.zeros((len(conditions),n,len(directions),10),dtype=np.int64)
        jobs=[(case,schedule['wave_seeds'][i],int(schedule['seeds'][i]),
               round(schedule['leak_fractions'][i]*312000/10)*10,directions,matrix)
              for case in conditions for i in range(n)]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for index,(counts,reads,pending,wait) in enumerate(pool.map(run_wave,jobs)):
                c,i=divmod(index,n);data[c,i]=counts
                traffic['reads']+=reads
                traffic['max_pending']=max(traffic['max_pending'],pending)
                traffic['max_wait_us']=max(traffic['max_wait_us'],wait)
                if i==n-1: print(f'Completed {conditions[c]}: {n} waveforms x {len(directions)} angles',flush=True)
        return data
    calibration=evaluate(protocol['calibration'],cases[:4],calibration_angles,4)
    data=evaluate(protocol['test'],cases,angles,8)
    report=dict(completed=True,scope='Fixed-weight logical acoustic model with new production RTL timing; no electrical plant or hardware accuracy claim.',
        protocol='full retained schedules' if args.full else 'coarse functional pilot; reused schedule subset',
        calibration_waveforms_per_condition=calibration.shape[1],test_waveforms_per_condition=data.shape[1],
        angles_deg=angles.tolist(),cases=cases,traffic=traffic,
        weights_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        workers=args.workers,source_protocol_sha256=hashlib.sha256(protocol_path.read_bytes()).hexdigest(),
        clock_grid_ns=10,dispatch_to_consume_ns=3010,dispatch_to_next_dispatch_min_ns=6020,
        row_select_to_consume_ns=3000,row_active_ns=4000,row_break_ns=2000,
        state_mode='fixed binary weights; dynamic neuronal states, stochastic leakage, event queue and feedback',
        weights_or_neurone_parameters_retuned=False,
        wall_s=time.monotonic()-started)
    write_response_outputs(report,data,calibration,args.output)

if __name__=='__main__':main()
