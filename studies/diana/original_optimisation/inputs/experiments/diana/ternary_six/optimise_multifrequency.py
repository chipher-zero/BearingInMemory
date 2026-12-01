"""Full-angle parameter optimisation with a frozen map and held-out tones.

A3-A5 uses A4=440 Hz equal temperament. One set of neuronal parameters and one
origin-constrained R-L slope are shared by every frequency. No angle lookup.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
from activity_sweep import fast_stimulus
from model import bank_columns
from optimise_activity import FIXED, PARAMS, key, valid, candidates, neighbours, run_one
from train import ROOT, RP, CP, schedules, plt

OUT=ROOT/'mirrored_linear_8x'/'multifrequency'
BASE=json.loads((OUT.parent/'selected_map.json').read_text())['parameters']
TRAIN_STEPS=[0,6,12,18,24]
DEV_STEPS=[3,9,15,21]
COARSE=np.array([-90,-75,-60,-45,-30,-15,-5,0,5,15,30,45,60,75,90.])
DEV_ANGLES=np.arange(-90,91,5,dtype=float)


def hz(step):return float(220*2**(step/12))


def phase_schedule(seed,n,excluded):
    s=schedules(seed,n,excluded)
    s['tone_fractions']=[v/3_333_333 for v in s.pop('onsets_ns')]
    return s


def measure_frequency(p,bank,angles,sch,frequency,cache=None):
    values=np.zeros((len(sch['seeds']),len(angles),10),dtype=np.int64)
    pending=0;wait=busy=0.;source=0
    for i,seed in enumerate(sch['seeds']):
        c=replace(FIXED,frequency_hz=frequency,seed=seed,
            initial_phase_ns=round(sch['tone_fractions'][i]*1e9/frequency))
        for j,angle in enumerate(angles):
            token=(frequency,i,float(angle))
            if cache is not None and token in cache:events=cache[token]
            else:
                events=fast_stimulus(c,angle)
                if cache is not None and len(cache)<192:cache[token]=events
            raw=run_one(p,bank,events,seed,sch['leak_fractions'][i])
            values[i,j]=raw[0];stats=raw[5]
            pending=max(pending,int(stats[1]));wait=max(wait,float(stats[3]/1000))
            busy+=stats[4]/200_000_000;source+=int(raw[4].sum())
    return values,dict(max_pending=pending,max_wait_us=wait,
        mean_busy=float(busy/(len(sch['seeds'])*len(angles))),source_events=source,all_serviced=True)


def fit_slope(counts,angles):
    # frequency x trial x angle x node
    b=counts[:,:,:,-1]-counts[:,:,:,-2]
    return float(np.sum(b.mean(axis=(0,1))*angles)/np.sum(angles**2))


def score(counts,angles,k_fixed=None):
    x=np.asarray(angles);b=(counts[:,:,:,-1]-counts[:,:,:,-2]).astype(float)
    k=fit_slope(counts,x) if k_fixed is None else float(k_fixed)
    if abs(k)<1e-8:return dict(loss=10000.,feasible=False,flat=True,slope=k)
    if k_fixed is None:
        means=(b.sum(1)[:,None,:]-b)/(b.shape[1]-1)
        slopes=np.sum(means.mean(0)*x[None,:],axis=1)/np.sum(x*x)
        if np.any(slopes*k<=0):return dict(loss=10000.,feasible=False,flat=False,slope=k)
        prediction=b/slopes[None,:,None]
    else:prediction=b/k
    error=prediction-x[None,None,:]
    per_rmse=np.sqrt(np.mean(error**2,axis=(1,2)))
    mean=b.mean(1);direction=np.sign(k)
    node_mean=counts[:,:,:,-2:].mean(1)
    mirror_rmse=float(np.sqrt(np.mean((node_mean[:,:,0]-node_mean[:,::-1,1])**2))/abs(k))
    reverse=np.maximum(0,-direction*np.diff(mean,axis=1)).sum(1)/abs(k)
    mask=np.abs(x)>=5;signed=direction*mean[:,mask]*np.sign(x[mask])
    dominance=float(np.maximum(0,-signed).mean()/abs(k))
    rmse=float(np.sqrt(np.mean(error**2)))
    return dict(loss=.5*rmse+.5*float(per_rmse.max())+mirror_rmse+float(reverse.mean())+dominance,
        slope=k,flat=False,feasible=bool(np.all(signed>0) and np.all(direction*np.diff(mean,axis=1)>0)),
        global_rmse_deg=rmse,global_mae_deg=float(np.abs(error[:,:,mask]).mean()),
        worst_frequency_rmse_deg=float(per_rmse.max()),per_frequency_rmse_deg=per_rmse.tolist(),
        per_frequency_mae_deg=np.abs(error[:,:,mask]).mean(axis=(1,2)).tolist(),
        mirror_rmse_deg=mirror_rmse,reversal_penalty_deg=float(reverse.mean()),
        dominance_penalty_deg=dominance,
        mean_curve_reversals=(direction*np.diff(mean,axis=1)<0).sum(1).tolist(),
        mean_curve_dominance_fraction=(signed>0).mean(1).tolist(),
        trial_dominance_fraction=(direction*b[:,:,mask]*np.sign(x[mask])>0).mean(axis=(1,2)).tolist())


_BANK=_ANGLES=_SCH=_FREQUENCIES=_CACHE=None


def init_worker(weights,angles,sch,frequencies):
    global _BANK,_ANGLES,_SCH,_FREQUENCIES,_CACHE
    _BANK=bank_columns(weights);_ANGLES=np.asarray(angles);_SCH=sch
    _FREQUENCIES=frequencies;_CACHE={}


def worker(p):
    try:
        values=np.array([measure_frequency(p,_BANK,_ANGLES,_SCH,f,_CACHE)[0] for f in _FREQUENCIES])
        return dict(parameters=p,metrics=score(values,_ANGLES),invalid=False)
    except ValueError as error:
        return dict(parameters=p,metrics=dict(loss=20000.,feasible=False),invalid=True,reason=str(error))


def stage(parameters,w,angles,sch,frequencies,workers,label,start):
    out=[]
    with ProcessPoolExecutor(max_workers=workers,initializer=init_worker,
            initargs=(w,angles,sch,frequencies)) as pool:
        for i,r in enumerate(pool.map(worker,parameters,chunksize=4)):
            out.append(r)
            if (i+1)%64==0 or i+1==len(parameters):
                print(f'{label} {i+1}/{len(parameters)}: best loss '
                      f'{min(v["metrics"]["loss"] for v in out):.3f}; '
                      f'{time.perf_counter()-start:.1f}s',flush=True)
    return sorted(out,key=lambda r:r['metrics']['loss'])


def grid(n,rng):
    out={key(BASE):BASE.copy()}
    for p in neighbours(BASE):out[key(p)]=p
    # Explore wide leak times around the original deterministic 416-us setting,
    # as well as probabilistic laws, without changing the event/array timing.
    for a in [2,3,4,6,8,10,12,16,24]:
        for h in [1,2,3,4,6,8,12]:
            for o in [1,2,3,4,6]:
                p={**BASE,'auditory_threshold':a,'hidden_threshold':h,'output_threshold':o}
                if rng.random()<.22:out[key(p)]=p
    for p in candidates(max(n,512),rng):out[key(p)]=p
    while len(out)<n:
        gain=int(rng.choice([1,1,2,3,4,6,8]))
        p=dict(zip(PARAMS,[*map(int,np.maximum(gain,np.rint(np.array([12,3,1])*gain*
              np.exp(rng.normal(0,.55,3))).astype(int))),gain,
              int(rng.choice([25000,50000,100000,200000,300000,416000,600000,1000000,2000000])),
              int(rng.choice([8192,16384,32768,49152,65536])),int(rng.choice([1,1,2,4]))]))
        if valid(p):out[key(p)]=p
    values=list(out.values());reference=values.pop(0)
    rng.shuffle(values)
    # Include exact accepted settings regardless of the sampling budget.
    return [reference]+values[:n-1]


def eval_task(task):
    p,w,angles,sch,frequency=task
    counts,traffic=measure_frequency(p,bank_columns(w),angles,sch,frequency)
    return frequency,counts,traffic


def evaluate(p,w,angles,sch,frequencies,workers):
    tasks=[(p,w,angles,{k:v[i:i+4] for k,v in sch.items()},f)
           for f in frequencies for i in range(0,len(sch['seeds']),4)]
    collected={f:[] for f in frequencies};traffic=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for f,a,t in pool.map(eval_task,tasks):collected[f].append(a);traffic.append(t)
    return np.array([np.concatenate(collected[f]) for f in frequencies]),dict(
        max_pending=max(t['max_pending'] for t in traffic),max_wait_us=max(t['max_wait_us'] for t in traffic),
        mean_busy=float(np.mean([t['mean_busy'] for t in traffic])),
        source_events=sum(t['source_events'] for t in traffic),all_serviced=True)


def save(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')


def plots(data,angles,frequencies,results,chosen):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,
        'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    shown=[0,6,12,18,22,24]
    fig,axes=plt.subplots(3,2,figsize=(11,10),sharex=True,layout='constrained')
    for ax,i in zip(axes.ravel(),shown):
        for node,label,color in [(-2,'Left','#d45e24'),(-1,'Right','#1478ad')]:
            a=data['selected'][i,:,:,node];m=a.mean(0);sd=a.std(0,ddof=1)
            ax.plot(angles,m,color=color,label=label)
            ax.fill_between(angles,np.maximum(0,m-sd),m+sd,color=color,alpha=.14)
        ax.set(title=f'{frequencies[i]:.2f} Hz'+(' (unseen tone)' if i not in TRAIN_STEPS+DEV_STEPS else ''),
               ylabel='Output spikes / 200 ms')
    for ax in axes[-1]:ax.set_xlabel('Signed source angle (degrees)')
    axes[0,0].legend(fontsize=8)
    fig.suptitle('One frozen mirrored bank; one selected parameter set; 64 test schedules per tone\n'
                 'A3-A5 range; 8x excitation; 6 us readout; shading +/-1 trial SD',fontsize=11)
    fig.savefig(OUT/'01_output_counts.png',dpi=160,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(3,2,figsize=(11,10),sharex=True,layout='constrained')
    points=np.arange(0,len(angles),5)
    for ax,i in zip(axes.ravel(),shown):
        for name,color,ls,label in [('baseline','#92999f','--','Accepted 300-Hz parameters'),
                                  ('selected','#1478ad','-','Selected parameters')]:
            b=data[name][i,:,:,-1]-data[name][i,:,:,-2];mean=b.mean(0)
            ax.plot(angles,mean,color=color,ls=ls,label=label)
            if name=='selected':
                ax.errorbar(angles[points],mean[points],yerr=b.std(0,ddof=1)[points],fmt='o',
                    ms=2,color=color,elinewidth=.55,capsize=1.2)
        k=results['selected']['slope']
        ax.plot(angles,k*angles,color='#d45e24',lw=1,label=f'Shared B = {k:.3g} theta')
        ax.axhline(0,color='#888',lw=.6);ax.axvline(0,color='#888',lw=.6)
        ax.set(title=f'{frequencies[i]:.2f} Hz'+(' (unseen tone)' if i not in TRAIN_STEPS+DEV_STEPS else ''),
               ylabel='R - L spikes / 200 ms')
    for ax in axes[-1]:ax.set_xlabel('Signed source angle (degrees)')
    axes[0,0].legend(fontsize=7)
    fig.suptitle('Raw opponent balance: same zero-intercept line at every frequency\n'
                 '64 test schedules; points every 5 deg with +/-1 trial SD; curves every 1 deg',fontsize=11)
    fig.savefig(OUT/'02_raw_balance_errorbars.png',dpi=160,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(2,1,figsize=(10,7),sharex=True,layout='constrained')
    for name,color,label in [('baseline','#92999f','Accepted 300-Hz parameters'),
                             ('selected','#1478ad','Selected parameters')]:
        axes[0].plot(frequencies,results[name]['per_frequency_mae_deg'],'o-',color=color,label=label)
        axes[1].plot(frequencies,100*np.array(results[name]['trial_dominance_fraction']),'o-',color=color)
    held=[i for i in range(25) if i not in TRAIN_STEPS+DEV_STEPS]
    axes[0].scatter(np.asarray(frequencies)[held],np.array(results['selected']['per_frequency_mae_deg'])[held],
                    marker='s',s=58,facecolors='none',edgecolors='#d45e24',label='Tones withheld from all selection')
    axes[0].set(ylabel='Raw linear MAE (degrees)',title='One shared slope; full +/-90-degree test (|theta| >= 5)')
    axes[0].legend(fontsize=8)
    axes[1].set(xlabel='Tone frequency (Hz)',ylabel='Correct output dominance (%)',ylim=(0,102))
    fig.savefig(OUT/'03_frequency_generalisation.png',dpi=160,bbox_inches='tight');plt.close(fig)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=6)
    parser.add_argument('--candidates',type=int,default=1024);args=parser.parse_args()
    start=time.perf_counter();OUT.mkdir(exist_ok=True)
    selection_file=OUT.parent/'selected_map.json';frozen=selection_file.read_bytes()
    w=np.array(json.loads(frozen)['weights'],dtype=np.int8)
    if not np.array_equal(w,w[RP][:,CP]):raise RuntimeError('Map not mirror symmetric')
    used=[]
    for path in [ROOT/'protocol.json',ROOT/'optimised_8x/protocol.json',OUT.parent/'protocol.json']:
        old=json.loads(path.read_text())
        for value in old.values():
            if isinstance(value,dict) and 'seeds' in value:used+=value['seeds']
    protocol={}
    for name,seed,n in [('training',20261028901,3),('development',20261028902,12),
                        ('calibration',20261028903,32),('test',20261028904,64)]:
        protocol[name]=phase_schedule(seed,n,used);used+=protocol[name]['seeds']
    protocol.update(training_frequencies_hz=[hz(i) for i in TRAIN_STEPS],
        development_frequencies_hz=[hz(i) for i in DEV_STEPS],
        test_frequencies_hz=[hz(i) for i in range(25)],
        withheld_test_steps=[i for i in range(25) if i not in TRAIN_STEPS+DEV_STEPS],
        training_angles_deg=COARSE.tolist(),development_angles_deg=DEV_ANGLES.tolist(),
        objective='0.5 pooled angular RMSE + 0.5 worst-frequency angular RMSE + mirror-channel '
                  'RMSE/abs(k) + mean backward-travel/abs(k) + wrong-dominance magnitude/abs(k). '
                  'One shared zero-intercept slope, leave-one-schedule-out; no frequency-specific fit.',
        fixed='Accepted mirrored bank, 8x binary excitation, 6us readout, 50ns release, 200ms counts, '
              '22.5cm spacing. A3=220Hz to A5=880Hz, A4=440Hz equal temperament.',
        rng_seed=20261028900,candidates=args.candidates)
    save('protocol.json',protocol)
    train_f=protocol['training_frequencies_hz'];dev_f=protocol['development_frequencies_hz']
    init_worker(w,COARSE,protocol['training'],train_f);worker(BASE)
    rng=np.random.default_rng(protocol['rng_seed'])
    coarse=stage(grid(args.candidates,rng),w,COARSE,protocol['training'],train_f,args.workers,'Coarse',start)
    existing={key(r['parameters']) for r in coarse};local={}
    for r in [r for r in coarse if not r['invalid']][:12]:
        for p in neighbours(r['parameters']):
            if key(p) not in existing:local[key(p)]=p
    refined=stage(list(local.values()),w,COARSE,protocol['training'],train_f,args.workers,'Local',start)
    ranked=sorted(coarse+refined,key=lambda r:r['metrics']['loss'])
    finalists=[r['parameters'] for r in ranked if not r['invalid']][:32]
    if key(BASE) not in [key(p) for p in finalists]:finalists.append(BASE.copy())
    development=stage(finalists,w,DEV_ANGLES,protocol['development'],dev_f,args.workers,'Development',start)
    # Training and development tones must both work: do not abandon endpoint tones
    # when selecting on the intermediate frequencies.
    records={key(r['parameters']):r for r in ranked}
    for r in development:
        r['selection_loss']=.5*(r['metrics']['loss']+records[key(r['parameters'])]['metrics']['loss'])
    development.sort(key=lambda r:r['selection_loss']);chosen=development[0]['parameters']
    save('selection.json',dict(selected=chosen,selected_record=development[0],
        baseline_record=next(r for r in development if key(r['parameters'])==key(BASE)),
        candidates_evaluated=len(ranked),selected_before_test=True,weights_unchanged=True))
    print('SELECTED '+json.dumps(chosen),flush=True)
    angles=np.arange(-90,91,dtype=float);frequencies=protocol['test_frequencies_hz']
    data={};results={};traffic={}
    for name,p in [('baseline',BASE),('selected',chosen)]:
        calibration,_=evaluate(p,w,DEV_ANGLES,protocol['calibration'],train_f,args.workers)
        k=fit_slope(calibration,DEV_ANGLES)
        values,t=evaluate(p,w,angles,protocol['test'],frequencies,args.workers)
        data[name]=values;results[name]=score(values,angles,k_fixed=k);traffic[name]=t
        held=protocol['withheld_test_steps']
        results[name]['held_frequency_mae_deg']=float(np.mean(np.array(results[name]['per_frequency_mae_deg'])[held]))
        # 5-degree ordering is also assessed without smoothing the fine curves.
        m5=score(values[:,:,::5],DEV_ANGLES,k_fixed=k)
        results[name]['five_degree_mean_reversals']=m5['mean_curve_reversals']
        results[name]['five_degree_feasible']=m5['feasible']
        for label,mask in [('core_5_to_60',(np.abs(angles)>=5)&(np.abs(angles)<=60)),
                           ('outer_61_to_90',np.abs(angles)>=61)]:
            b=values[:,:,:,-1]-values[:,:,:,-2]
            results[name][label+'_mae_deg']=float(np.abs(b[:,:,mask]/k-angles[mask]).mean())
        print(name.upper()+' '+json.dumps(results[name]),flush=True)
    plots(data,angles,frequencies,results,chosen)
    with (OUT/'angular_summary.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['case','frequency_hz','angle_deg','left_mean','right_mean',
            'left_sd','right_sd','balance_mean','balance_sd'])
        for name,a in data.items():
            for i,freq in enumerate(frequencies):
                for j,angle in enumerate(angles):
                    b=a[i,:,j,-1]-a[i,:,j,-2]
                    writer.writerow([name,freq,angle,*a[i,:,j,-2:].mean(0),
                        *a[i,:,j,-2:].std(0,ddof=1),b.mean(),b.std(ddof=1)])
    if selection_file.read_bytes()!=frozen:raise RuntimeError('Bank/accepted selection changed')
    save('summary.json',dict(selected_parameters=chosen,baseline_parameters=BASE,results=results,traffic=traffic,
        weights_unchanged=True,routing_sha256=hashlib.sha256(w.tobytes()).hexdigest(),
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        engine_sha256=hashlib.sha256((ROOT/'model.py').read_bytes()).hexdigest(),
        test_frequencies_hz=frequencies,heldout_frequency_steps=protocol['withheld_test_steps'],
        test_trials=64,elapsed_s=time.perf_counter()-start,
        calibration='32 separate schedules, five training tones, full angle grid; one slope shared across all tones'))
    print('COMPLETE',flush=True)


if __name__=='__main__':main()
