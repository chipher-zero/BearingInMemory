"""Figures-only excitation-rate sweep; frozen ternary map and 12/6/3 neurones."""
from __future__ import annotations
import argparse,hashlib,json,time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
import numpy as np
from model import Config,_simulate,bank_columns,stimulus
from profile_run import vector
from train import ROOT,plt


def fast_stimulus(config,angle):
    """Vectorisation of the existing ideal half-wave pulse encoder, same events/order."""
    if config.input_mode!='binary_halfwave' or config.paired_jitter_ns:
        return stimulus(config,angle)
    period=1e9/config.frequency_hz
    n=max(0,int(np.ceil((config.measurement_end_ns-config.start_ns)/period))+2)
    count=int(np.ceil((period/2)/config.input_packet_step_ns))
    onsets=np.rint(config.start_ns+config.initial_phase_ns+np.arange(n)*period).astype(np.int64)
    tau=round(1e9*config.spacing_m*np.sin(np.deg2rad(angle))/config.sound_speed_m_s)
    delays=np.array([max(tau,0),max(-tau,0)],dtype=np.int64)
    times=(onsets[:,None,None]+delays[None,:,None]+
        np.arange(count,dtype=np.int64)[None,None,:]*config.input_packet_step_ns).ravel()
    sources=np.tile(np.repeat(np.array([0,1],dtype=np.int64),count),n)
    valid=(times>=0)&(times<config.measurement_end_ns)
    times=times[valid];sources=sources[valid]
    order=np.argsort(times,kind='stable')
    return times[order],np.ones(len(times),dtype=np.int64),sources[order]


def trial_task(task):
    factor,indices,sch,weights=task
    bank=bank_columns(weights);thresholds=vector('12/6/3',6)
    angles=np.arange(-60,61,dtype=float)
    count_sum=np.zeros((len(angles),10),dtype=np.float64)
    output_square=np.zeros((len(angles),2));balance_square=np.zeros(len(angles))
    pending=0;wait=0.;busy=0.;source=0
    for i in indices:
        config=replace(Config(),input_packet_step_ns=100000//factor,seed=sch['seeds'][i],
            initial_phase_ns=sch['onsets_ns'][i],leak_phase_ns=int(sch['leak_fractions'][i]*Config().leak_period_ns))
        for j,angle in enumerate(angles):
            times,kinds,sources=fast_stimulus(config,angle)
            try:
                raw=_simulate(times,kinds,sources,bank,thresholds,config.synaptic_gain,config.settle_ns,
                    config.hold_ns,config.spike_latency_ns,config.leak_period_ns,config.leak_phase_ns,
                    config.leak_prob,config.leak_step,config.floor,config.seed,config.independent_seeds,
                    0,config.measurement_start_ns,config.measurement_end_ns,config.queue_capacity,
                    config.raw_pulse_width_ns,False,config.max_row_events)
            except ValueError as error:
                return dict(factor=factor,error=str(error),failed_trial=i,failed_angle=float(angle))
            counts,high,emitted,serviced,arrivals,stats,v,lfsr,trace=raw
            if not np.array_equal(serviced,arrivals):raise RuntimeError('Undelivered source spike')
            count_sum[j]+=counts;output_square[j]+=counts[-2:]**2
            balance_square[j]+=(counts[-1]-counts[-2])**2
            pending=max(pending,int(stats[1]));wait=max(wait,float(stats[3]/1000))
            busy+=float(stats[4]/(config.measurement_end_ns-config.measurement_start_ns));source+=int(arrivals.sum())
    return dict(factor=factor,trials=len(indices),count_sum=count_sum,
        output_square=output_square,balance_square=balance_square,
        max_pending=pending,max_wait_us=wait,busy_sum=busy,source_events=source)


def figures(results,factors,angles,output):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    for kind,name in [('counts','01_output_counts.png'),('balance','02_output_balance.png')]:
        fig,axes=plt.subplots(3,2,figsize=(11,10),sharex=True,layout='constrained')
        for ax,factor in zip(axes.ravel(),factors):
            result=results[factor]
            if result.get('error'):
                ax.text(.5,.5,'Traffic failed:\n'+result['error'],ha='center',va='center',transform=ax.transAxes,wrap=True)
                ax.set_title(f'{factor}x excitation; {100/factor:g} us between excitation pulses')
                continue
            means=result['mean'];sd=result['output_sd'];input_hz=means[:,:2].mean(axis=0)/.2
            ax.set_title(f'{factor}x excitation; {100/factor:g} us pulses\nInput firing: L {input_hz[0]:,.0f}, R {input_hz[1]:,.0f} Hz',fontsize=10)
            if kind=='counts':
                for node,label,color in [(0,'Left','#d45e24'),(1,'Right','#1478ad')]:
                    value=means[:,8+node]
                    ax.plot(angles,value,color=color,label=label)
                    ax.fill_between(angles,np.maximum(0,value-sd[:,node]),value+sd[:,node],color=color,alpha=.15)
                ax.set_ylabel('Output spikes / 200 ms')
                if means[:,-2:].sum()==0:ax.set_ylim(-.05,1);ax.text(.5,.5,'No output spikes',ha='center',transform=ax.transAxes,color='#555')
            else:
                value=means[:,-1]-means[:,-2];spread=result['balance_sd']
                ax.plot(angles,value,color='#1478ad')
                ax.fill_between(angles,value-spread,value+spread,color='#1478ad',alpha=.15)
                ax.axhline(0,color='#888',lw=.6)
                ax.set_ylabel('R - L spikes / 200 ms')
                if means[:,-2:].sum()==0:ax.set_ylim(-1,1);ax.text(.5,.65,'No output spikes',ha='center',transform=ax.transAxes,color='#555')
            ax.text(.02,.03,f'Controller busy {100*result["mean_busy"]:.1f}%; max queue {result["max_pending"]}',transform=ax.transAxes,fontsize=8,color='#555')
        for ax in axes[-1]:ax.set_xlabel('Signed source angle (degrees)')
        if kind=='counts':axes[0,0].legend(fontsize=8,loc='upper right')
        fig.suptitle('Higher input activity; fixed 12/6/3 thresholds and identical frozen 8 x 16 bank\n300 Hz sound; 6 us readout; 64 matched trials; shading +/-1 trial SD',fontsize=12)
        fig.savefig(output/name,dpi=150,bbox_inches='tight');plt.close(fig)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=6);args=parser.parse_args()
    start=time.perf_counter();output=ROOT/'input_activity';output.mkdir(exist_ok=True)
    selected_file=ROOT/'selected_map.json';frozen=selected_file.read_bytes()
    weights=np.asarray(json.loads(frozen)['weights'],dtype=np.int8)
    sch=json.loads((ROOT/'protocol.json').read_text())['test']
    factors=[1,2,4,8,16,32];angles=np.arange(-60,61,dtype=float)
    tasks=[(factor,list(range(i,min(i+4,len(sch['seeds'])))),sch,weights)
        for factor in factors for i in range(0,len(sch['seeds']),4)]
    results={factor:dict(trials=0,count_sum=np.zeros((121,10)),output_square=np.zeros((121,2)),
        balance_square=np.zeros(121),max_pending=0,max_wait_us=0.,busy_sum=0.,source_events=0) for factor in factors}
    # Compile the existing engine before workers fork.
    trial_task((1,[0],sch,weights))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for j,r in enumerate(pool.map(trial_task,tasks)):
            aggregate=results[r['factor']]
            if r.get('error'):aggregate.update(r)
            elif not aggregate.get('error'):
                for field in ['trials','count_sum','output_square','balance_square','busy_sum','source_events']:aggregate[field]+=r[field]
                for field in ['max_pending','max_wait_us']:aggregate[field]=max(aggregate[field],r[field])
            print(f'Completed {j+1}/{len(tasks)} chunks; factor {r["factor"]}; elapsed {time.perf_counter()-start:.1f}s',flush=True)
    metadata={}
    for factor,r in results.items():
        if r.get('error'):
            metadata[str(factor)]={k:v for k,v in r.items() if k in ['error','failed_trial','failed_angle']}
            continue
        n=r['trials'];mean=r['count_sum']/n;r['mean']=mean
        r['output_sd']=np.sqrt(np.maximum(0,(r['output_square']-r['count_sum'][:,-2:]**2/n)/(n-1)))
        r['balance_sd']=np.sqrt(np.maximum(0,(r['balance_square']-(r['count_sum'][:,-1]-r['count_sum'][:,-2])**2/n)/(n-1)))
        r['mean_busy']=r['busy_sum']/(n*len(angles))
        metadata[str(factor)]=dict(excitation_spacing_ns=100000//factor,trials=n,
            mean_node_hz=(mean.mean(axis=0)/.2).tolist(),output_spikes=r['count_sum'][:,-2:].sum(axis=0).astype(int).tolist(),
            max_pending=r['max_pending'],max_wait_us=r['max_wait_us'],mean_busy=r['mean_busy'],all_serviced=True)
    figures(results,factors,angles,output)
    if selected_file.read_bytes()!=frozen:raise RuntimeError('Weights changed')
    (output/'settings.json').write_text(json.dumps(dict(profile='12/6/3',weights_unchanged=True,
        map_sha256=hashlib.sha256(weights.tobytes()).hexdigest(),selection_file_sha256=hashlib.sha256(frozen).hexdigest(),
        frequency_hz=300,readout_us=6,change='Only binary excitation spacing into the two auditory neurones; gain/leakage/thresholds/map unchanged',
        observations=metadata,elapsed_s=time.perf_counter()-start),indent=2)+'\n')
    print(json.dumps(metadata),flush=True)
    print('COMPLETE',flush=True)


if __name__=='__main__':main()
