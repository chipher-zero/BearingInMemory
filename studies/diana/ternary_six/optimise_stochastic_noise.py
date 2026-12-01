"""Fixed-bank stochastic parameter search, clean-noise fit and held-scene test."""
from __future__ import annotations
import argparse,csv,hashlib,json,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from model import bank_columns
from noise_twin import CASES,measure_noise
from optimise_activity import PARAMS,key,valid,neighbours
from optimise_multifrequency import score,fit_slope
from train import ROOT,RP,CP,plt

OUT=ROOT/'stochastic_noise'
BASE=json.loads((ROOT/'mirrored_linear_8x/selected_map.json').read_text())['parameters']
PROB_MIN=8192
PROB_MAX=57344
COARSE=np.array([-90,-75,-60,-45,-30,-15,-5,0,5,15,30,45,60,75,90.])
GRID=np.arange(-90,91,5,dtype=float)
CLEAN=[c[0] for c in CASES[:4]]


def valid_stochastic(p):return valid(p) and PROB_MIN<=p['leak_prob']<=PROB_MAX


def schedule(seed,n,excluded=()):
    rng=np.random.default_rng(seed)
    possible=np.array(sorted(set(range(1,65536))-set(excluded)))
    return dict(seeds=rng.choice(possible,n,replace=False).tolist(),
        wave_seeds=rng.choice(np.arange(1_000_000,2_000_000),n,replace=False).tolist(),
        leak_fractions=rng.random(n).tolist())


def candidates(n,rng):
    result={}
    for probability in [8192,16384,32768,49152,57344]:
        for step in [1,2,4]:
            # Start around the archived mean leak rate while retaining random gating.
            period=int(round(416000*probability/65536*step))
            for profile in [(12,3,1),(6,3,1),(12,6,3),(6,6,6)]:
                p=dict(zip(PARAMS,[*profile,1,period,probability,step]));result[key(p)]=p
    while len(result)<n:
        gain=int(rng.choice([1,1,1,2,3,4,6,8]))
        threshold=np.maximum(gain,np.rint(np.array([12,3,1])*gain*np.exp(rng.normal(0,.6,3))).astype(int))
        p=dict(zip(PARAMS,[*map(int,threshold),gain,
            int(rng.choice([25000,50000,100000,150000,208000,312000,364000,416000,600000,1000000,2000000])),
            int(rng.choice([8192,16384,32768,49152,57344])),int(rng.choice([1,1,2,4,8]))]))
        if valid_stochastic(p):result[key(p)]=p
    return list(result.values())[:n]


_BANK=_ANGLES=_SCHEDULE=_CACHE=None


def init_worker(w,angles,sch):
    global _BANK,_ANGLES,_SCHEDULE,_CACHE
    _BANK=bank_columns(w);_ANGLES=np.asarray(angles);_SCHEDULE=sch;_CACHE={}


def worker(p):
    if not valid_stochastic(p):raise ValueError('Non-stochastic candidate forbidden')
    try:
        counts,t=measure_noise(p,_BANK,_ANGLES,_SCHEDULE,CLEAN,_CACHE)
        m=score(counts,_ANGLES)
        return dict(parameters=p,metrics=m,invalid=False,max_pending=t['max_pending'])
    except ValueError as error:
        return dict(parameters=p,metrics=dict(loss=20000.,feasible=False),invalid=True,reason=str(error))


def stage(parameters,w,angles,sch,workers,label,start):
    result=[]
    with ProcessPoolExecutor(max_workers=workers,initializer=init_worker,initargs=(w,angles,sch)) as pool:
        for i,r in enumerate(pool.map(worker,parameters,chunksize=4)):
            result.append(r)
            if (i+1)%64==0 or i+1==len(parameters):
                print(f'{label} {i+1}/{len(parameters)} best loss '
                      f'{min(s["metrics"]["loss"] for s in result):.3f}; {time.perf_counter()-start:.1f}s',flush=True)
    return sorted(result,key=lambda r:r['metrics']['loss'])


def task_eval(task):
    p,w,angles,sch,case=task
    counts,t=measure_noise(p,bank_columns(w),angles,sch,[case])
    return case,counts[0],t


def evaluate(p,w,angles,sch,cases,workers):
    jobs=[(p,w,angles,{k:v[i:i+4] for k,v in sch.items()},case)
          for case in cases for i in range(0,len(sch['seeds']),4)]
    data={case:[] for case in cases};traffic=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for case,a,t in pool.map(task_eval,jobs):data[case].append(a);traffic.append(t)
    return np.array([np.concatenate(data[case]) for case in cases]),dict(
        max_pending=max(t['max_pending'] for t in traffic),max_wait_us=max(t['max_wait_us'] for t in traffic),
        mean_busy=float(np.mean([t['mean_busy'] for t in traffic])),source_events=sum(t['source_events'] for t in traffic),
        all_serviced=True)


def save(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')


def extra_metrics(counts,angles,k):
    b=counts[:,:,:,-1]-counts[:,:,:,-2];result=[]
    for i,(case,label) in enumerate(CASES):
        entry=dict(case=case,label=label)
        for name,mask in [('full',np.abs(angles)>=5),('core',(np.abs(angles)>=5)&(np.abs(angles)<=60)),
                           ('outer',np.abs(angles)>=61)]:
            e=b[i,:,mask]/k-angles[mask,None]  # boolean advanced indexing -> angle x trial
            entry[name+'_mae_deg']=float(np.abs(e).mean())
        entry['center_mean_counts']=float(b[i,:,len(angles)//2].mean())
        entry['mean_node_hz']=(counts[i].mean(axis=(0,1))/.2).tolist()
        result.append(entry)
    return result


def plots(data,angles,results,p):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,
        'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    fig,axes=plt.subplots(4,2,figsize=(11,12),sharex=True,layout='constrained')
    for i,(case,label) in enumerate(CASES):
        ax=axes.ravel()[i]
        for node,name,color in [(-2,'Left','#d45e24'),(-1,'Right','#1478ad')]:
            a=data['stochastic'][i,:,:,node];mean=a.mean(0);sd=a.std(0,ddof=1)
            ax.plot(angles,mean,color=color,label=name+', stochastic')
            ax.fill_between(angles,np.maximum(0,mean-sd),mean+sd,color=color,alpha=.13)
            ax.plot(angles,data['deterministic'][i,:,:,node].mean(0),ls='--',color=color,alpha=.5)
        ax.set(title=label,ylabel='Spikes / 200 ms')
    axes[0,0].legend(fontsize=7)
    for ax in axes[-1]:ax.set_xlabel('Signed source angle (degrees)')
    fig.suptitle('Synthetic acoustic noise, frozen mirrored bank\n'
                 'Solid: stochastic; dashed: archived deterministic; shading +/-1 trial SD; 64 test scenes',fontsize=11)
    fig.savefig(OUT/'01_output_counts.png',dpi=160,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(4,2,figsize=(11,12),sharex=True,layout='constrained')
    points=np.arange(0,len(angles),5)
    for i,(case,label) in enumerate(CASES):
        ax=axes.ravel()[i]
        for name,color,ls,title in [('deterministic','#8b9399','--','Archived deterministic'),
                                    ('stochastic','#1478ad','-','Stochastic')]:
            b=data[name][i,:,:,-1]-data[name][i,:,:,-2];mean=b.mean(0)
            ax.plot(angles,mean,color=color,ls=ls,label=title)
            if name=='stochastic':ax.errorbar(angles[points],mean[points],yerr=b.std(0,ddof=1)[points],
                                            fmt='o',ms=2,color=color,elinewidth=.5,capsize=1.2)
        ax.plot(angles,results['stochastic']['slope']*angles,color='#d45e24',lw=1,label='Shared stochastic calibration line')
        ax.axhline(0,color='#888',lw=.6);ax.axvline(0,color='#888',lw=.6)
        ax.set(title=label,ylabel='R - L spikes / 200 ms')
    axes[0,0].legend(fontsize=7)
    for ax in axes[-1]:ax.set_xlabel('Signed source angle (degrees)')
    fig.suptitle('Raw opponent balance: no nonlinear decoder or bias subtraction\n'
                 'Points every 5 deg with +/-1 trial SD; curves every 1 deg; 64 independent scenes',fontsize=11)
    fig.savefig(OUT/'02_noise_balance_errorbars.png',dpi=160,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(2,1,figsize=(11,7),layout='constrained',sharex=True)
    x=np.arange(len(CASES))
    for name,color,label in [('deterministic','#8b9399','Archived deterministic'),('stochastic','#1478ad','Stochastic')]:
        axes[0].plot(x,results[name]['per_frequency_mae_deg'],'o-',color=color,label=label)
        axes[1].plot(x,100*np.array(results[name]['trial_dominance_fraction']),'o-',color=color)
    axes[0].set(ylabel='Linear bearing MAE (degrees)',title='Noise-conditioned test, full +/-90 deg (|theta| >= 5)')
    axes[0].legend()
    axes[1].set(ylabel='Correct output dominance (%)',ylim=(0,102),xticks=x,
        xticklabels=['Low white','Full white','High white','Full pink','20 dB','10 dB','0 dB','Echo'])
    fig.savefig(OUT/'03_noise_errors.png',dpi=160,bbox_inches='tight');plt.close(fig)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=6)
    parser.add_argument('--candidates',type=int,default=1024);args=parser.parse_args()
    start=time.perf_counter();OUT.mkdir(exist_ok=True)
    selection_file=ROOT/'mirrored_linear_8x/selected_map.json';frozen=selection_file.read_bytes()
    w=np.array(json.loads(frozen)['weights'],dtype=np.int8)
    if not np.array_equal(w,w[RP][:,CP]):raise RuntimeError('Unbalanced memory bank')
    used=[]
    for path in [ROOT/'protocol.json',ROOT/'mirrored_linear_8x/protocol.json',ROOT/'mirrored_linear_8x/multifrequency/protocol.json']:
        for value in json.loads(path.read_text()).values():
            if isinstance(value,dict) and 'seeds' in value:used+=value['seeds']
    protocol={}
    for name,seed,n in [('training',20261029001,3),('development',20261029002,12),
                        ('calibration',20261029003,32),('test',20261029004,64)]:
        protocol[name]=schedule(seed,n,used);used+=protocol[name]['seeds']
    # Waveform identities are disjoint across stages too.
    assert len({v for s in protocol.values() for v in s['wave_seeds']})==sum(len(s['wave_seeds']) for s in protocol.values())
    protocol.update(probability_threshold_bounds=[PROB_MIN,PROB_MAX],probability_bounds=[.125,.875],
        training_cases=CLEAN,test_cases=[name for name,_ in CASES],training_angles=COARSE.tolist(),development_angles=GRID.tolist(),
        frontend='192-kHz band-limited Gaussian waveform; pulses every 12.5us during positive excursions, restart at interpolated rising zero. '
                 'Clean target is shared by both ears with exact integer-ns ITD; backgrounds/echo mixed before encoding. E/I remain binary.',
        scenes='White 220-440, white 220-880, white 440-880, pink 220-880; low-band target with independent 220-880 backgrounds at 20/10/0dB; '
               'one opposite-angle 3ms reflection of amplitude 0.35. All source/background spectra remain in 220-880Hz.',
        objective='Shared zero-intercept R-L calibration across clean scenes; pooled/worst-scene RMSE, mirror mismatch, reversals and dominance. '
                  'Same score as the preceding multi-frequency study. Noise conditions are not used to retune the parameters.',
        archive='archives/deterministic_12_3_1_416us.tar.gz',seed=20261029000,candidates=args.candidates)
    save('protocol.json',protocol)
    initial=candidates(args.candidates,np.random.default_rng(protocol['seed']))
    init_worker(w,COARSE,protocol['training']);worker(initial[0])
    coarse=stage(initial,w,COARSE,protocol['training'],args.workers,'Coarse',start)
    seen={key(r['parameters']) for r in coarse};local={}
    for r in [r for r in coarse if not r['invalid']][:12]:
        for p in neighbours(r['parameters']):
            if valid_stochastic(p) and key(p) not in seen:local[key(p)]=p
    refined=stage(list(local.values()),w,COARSE,protocol['training'],args.workers,'Local',start)
    ranked=sorted(coarse+refined,key=lambda r:r['metrics']['loss'])
    finalists=[r['parameters'] for r in ranked if not r['invalid']][:32]
    development=stage(finalists,w,GRID,protocol['development'],args.workers,'Development',start)
    selected=development[0]['parameters']
    assert valid_stochastic(selected)
    save('selection.json',dict(selected=selected,development=development[0],selected_before_test=True,
        candidates_evaluated=len(ranked),deterministic_candidate_never_eligible=True))
    print('SELECTED '+json.dumps(selected),flush=True)
    angles=np.arange(-90,91,dtype=float);data={};results={};traffic={};details={}
    all_cases=[c[0] for c in CASES]
    for name,p in [('deterministic',BASE),('stochastic',selected)]:
        calibration,_=evaluate(p,w,GRID,protocol['calibration'],CLEAN,args.workers)
        k=fit_slope(calibration,GRID)
        values,t=evaluate(p,w,angles,protocol['test'],all_cases,args.workers)
        m=score(values,angles,k_fixed=k)
        m5=score(values[:,:,::5],GRID,k_fixed=k)
        m['five_degree_mean_reversals']=m5['mean_curve_reversals'];m['five_degree_feasible']=m5['feasible']
        data[name]=values;results[name]=m;traffic[name]=t;details[name]=extra_metrics(values,angles,k)
        print(name.upper()+' '+json.dumps(m),flush=True)
    plots(data,angles,results,selected)
    save('summary.json',dict(stochastic_parameters=selected,archived_deterministic_parameters=BASE,
        results=results,traffic=traffic,details=details,cases=CASES,test_trials=64,
        probability_bounds=[.125,.875],weights_unchanged=True,prior_selection_unchanged=True,
        routing_sha256=hashlib.sha256(w.tobytes()).hexdigest(),
        engine_sha256=hashlib.sha256((ROOT/'model.py').read_bytes()).hexdigest(),
        noise_source_sha256=hashlib.sha256((ROOT/'noise_twin.py').read_bytes()).hexdigest(),
        optimiser_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),elapsed_s=time.perf_counter()-start))
    with (OUT/'angular_summary.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['configuration','case','angle_deg','left_mean','right_mean','left_sd','right_sd','balance_mean','balance_sd'])
        for name,a in data.items():
            for i,case in enumerate(all_cases):
                for j,angle in enumerate(angles):
                    b=a[i,:,j,-1]-a[i,:,j,-2]
                    writer.writerow([name,case,angle,*a[i,:,j,-2:].mean(0),*a[i,:,j,-2:].std(0,ddof=1),b.mean(),b.std(ddof=1)])
    if selection_file.read_bytes()!=frozen:raise RuntimeError('Prior deterministic setup was altered')
    print('COMPLETE',flush=True)


if __name__=='__main__':main()
