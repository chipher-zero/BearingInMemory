"""Evaluate explicit fixed role thresholds with the already-frozen memory map.

The waveform configuration is unchanged. The engine receives the actual role
threshold vector, including the new auditory threshold; no captured T=6 source
spike trains or previously calibrated output decoder are reused.
"""
from __future__ import annotations
import argparse,hashlib,json
from dataclasses import asdict,replace
from pathlib import Path
import numpy as np
from model import Config,_simulate,bank_columns,stimulus,simulate
from decoder import decode,errors
from train import ROOT,ROWS,DEST,csv_save,dump,plt


def vector(profile,hidden):
    a,b,c=(int(x) for x in profile.split('/'))
    if min(a,b,c)<1 or max(a,b,c)>32767:raise ValueError('Invalid threshold')
    return np.array([a,a]+[b]*hidden+[c,c],dtype=np.int64)


def simulate_profile(config,weights,angle,profile):
    config.validate();bank=bank_columns(weights)
    times,kinds,sources=stimulus(config,float(angle))
    th=vector(profile,weights.shape[0]-2)
    raw=_simulate(times,kinds,sources,bank,th,config.synaptic_gain,config.settle_ns,config.hold_ns,
        config.spike_latency_ns,config.leak_period_ns,config.leak_phase_ns,config.leak_prob,
        config.leak_step,config.floor,config.seed,config.independent_seeds,
        {'round_robin':0,'left_first':1,'right_first':2}[config.arbitration],
        config.measurement_start_ns,config.measurement_end_ns,config.queue_capacity,
        config.raw_pulse_width_ns,False,config.max_row_events)
    counts,high,emitted,serviced,arrivals,stats,v,lfsr,trace=raw
    if not np.array_equal(serviced,arrivals):raise RuntimeError('Undelivered source event')
    return dict(counts=counts,source_events=arrivals,serviced_events=serviced,
        max_pending=int(stats[1]),max_wait_us=float(stats[3]/1000),
        utilisation=float(stats[4]/(config.measurement_end_ns-config.measurement_start_ns)))


def measure(w,angles,sch,profile):
    values=np.zeros((len(sch['seeds']),len(angles),10),dtype=np.int64)
    pending=0;wait=0.;busy=0.;source=0
    for i,seed in enumerate(sch['seeds']):
        c=replace(Config(),seed=seed,initial_phase_ns=sch['onsets_ns'][i],
            leak_phase_ns=int(sch['leak_fractions'][i]*Config().leak_period_ns))
        for j,angle in enumerate(angles):
            r=simulate_profile(c,w,angle,profile);values[i,j]=r['counts']
            pending=max(pending,r['max_pending']);wait=max(wait,r['max_wait_us'])
            busy+=r['utilisation'];source+=int(r['source_events'].sum())
    return values,dict(max_pending=pending,max_wait_us=wait,mean_busy=busy/(values.shape[0]*values.shape[1]),
        source_events=source,all_serviced=True,mean_node_hz=(values.mean(axis=(0,1))/.2).tolist())


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--profile',default='12/6/3');args=parser.parse_args()
    import time,csv
    start=time.perf_counter()
    selection_file=ROOT/'selected_map.json';original_bytes=selection_file.read_bytes()
    selected=json.loads(original_bytes);w=np.array(selected['weights'],dtype=np.int8)
    prior=json.loads((ROOT/'protocol.json').read_text())
    output=ROOT/('profile_'+args.profile.replace('/','_'));output.mkdir(exist_ok=True)
    def save(name,data):
        (output/name).write_text(json.dumps(data,indent=2,allow_nan=False,
            default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist())+'\n')
    fixed=asdict(Config());fixed.pop('threshold');fixed.pop('profile')
    save('config.json',dict(profile=args.profile,threshold_vector=vector(args.profile,6).tolist(),
        fixed_settings=fixed,map_sha256=hashlib.sha256(w.tobytes()).hexdigest(),
        selection_file_sha256=hashlib.sha256(original_bytes).hexdigest(),
        retraining=False,decoder='Separately calibrated for this profile on the existing 32 calibration schedules',
        schedules='Same fixed calibration/test schedules as the trained-map comparison in ../protocol.json'))
    dense=np.r_[np.arange(-60,-4,5),np.arange(5,61,5)].astype(float)
    angles=np.arange(-60,61,dtype=float);mask=np.abs(angles)>=5
    calibration,_=measure(w,dense,prior['calibration'],args.profile)
    observations,traffic=measure(w,angles,prior['test'],args.profile)
    pred,conditional=decode(calibration[:,:,-2:],dense,observations[:,mask,-2:],angles[mask])
    metrics={**errors(pred,conditional,angles[mask]),**traffic,
        'output_spikes_in_test':observations[:,:,-2:].sum(axis=(0,1)).tolist()}
    rows=[]
    for j,angle in enumerate(angles):
        rows.append(dict(angle_deg=float(angle),left_mean=float(observations[:,j,-2].mean()),
            right_mean=float(observations[:,j,-1].mean()),left_sd=float(observations[:,j,-2].std(ddof=1)),
            right_sd=float(observations[:,j,-1].std(ddof=1))))
    with (output/'angular_summary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    prior_summary=json.loads((ROOT/'summary.json').read_text())
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    fig,axes=plt.subplots(2,1,figsize=(10,7),layout='constrained')
    for node,name,color in [(-2,'Left','#d45e24'),(-1,'Right','#1478ad')]:
        x=observations[:,:,node];mean=x.mean(0);sd=x.std(0,ddof=1)
        axes[0].plot(angles,mean,color=color,label=name+' output')
        axes[0].fill_between(angles,mean-sd,mean+sd,color=color,alpha=.15)
    axes[0].set(title='Frozen 8 x 16 ternary bank; thresholds '+args.profile+'\nNo retraining; same 64 test schedules; 6 us readout',
        xlabel='Signed source angle (degrees)',ylabel='Output spikes / 200 ms')
    axes[0].legend()
    profiles=[('6/3/1','#d45e24'),('6/6/6','#1478ad'),(args.profile,'#4c965a')]
    for i,(profile,color) in enumerate(profiles):
        rates=metrics['mean_node_hz'] if profile==args.profile else prior_summary['cases']['trained_'+profile]['mean_node_hz']
        axes[1].bar(np.arange(10)+(i-1)*.25,rates,width=.25,color=color,label=profile)
    axes[1].set(xticks=np.arange(10),xticklabels=['aL','aR',*DEST],ylabel='Mean firing rate (Hz)',
        title='Same memory map: activity of all ten neurones')
    axes[1].legend(ncol=3)
    fig.savefig(output/'activity.png',dpi=150,bbox_inches='tight');plt.close(fig)
    if selection_file.read_bytes()!=original_bytes:raise RuntimeError('Frozen weights file changed')
    save('summary.json',dict(metrics=metrics,weights_unchanged=True,map_sha256=hashlib.sha256(w.tobytes()).hexdigest(),
        profile=args.profile,calibration_trials=32,test_trials=64,scored_angles=112,
        elapsed_s=time.perf_counter()-start,source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        engine_sha256=hashlib.sha256((ROOT/'model.py').read_bytes()).hexdigest()))
    print(json.dumps(metrics,indent=2),flush=True)


if __name__=='__main__':main()
