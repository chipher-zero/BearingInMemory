"""Train a strictly mirrored ternary bank for a directly linear spike balance.

The only readout fitted is B=k*theta, with its intercept fixed at zero. Both
signs of k are allowed. No two-count decoder or angle lookup is used for fitness.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from model import bank_columns, original_map
from train import ROOT, ROWS, DEST, RP, CP, pack, unpack, mutate, initial_maps, schedules, plt
from optimise_activity import BASELINE, PARAMS, key as parameter_key, valid, measure, candidates, neighbours

OUT = ROOT / 'mirrored_linear_8x'
COARSE = np.array([-60,-50,-40,-30,-20,-10,-5,0,5,10,20,30,40,50,60.])
DENSE = np.arange(-60, 61, 5, dtype=float)


def slope(counts, angles):
    b = counts[:, :, -1] - counts[:, :, -2]
    return float(np.sum(np.asarray(angles)*b.mean(0)) / np.sum(np.asarray(angles)**2))


def metrics(counts, angles, fixed_slope=None):
    """Raw-balance straightness, noise, symmetry, dominance and ordering.

    Normalising by k expresses count errors in degrees and excludes flat silent
    solutions. For selection, leave one schedule out when estimating k. The
    final test instead uses one frozen k fitted on separate calibration trials.
    """
    x = np.asarray(angles, dtype=float)
    b = (counts[:, :, -1]-counts[:, :, -2]).astype(float)
    k = slope(counts, x) if fixed_slope is None else float(fixed_slope)
    if abs(k) < 1e-8:
        return dict(loss=10000., flat=True, feasible=False, slope_counts_per_degree=k)
    orientation = float(np.sign(k))
    if fixed_slope is None:
        fit = (b.sum(0)[None, :]-b)/(len(b)-1)
        ks = np.sum(fit*x[None, :], axis=1)/np.sum(x*x)
        if np.any(ks*k <= 0):
            return dict(loss=10000., flat=False, feasible=False, slope_counts_per_degree=k)
        predicted = b/ks[:, None]
    else:
        predicted = b/k
    residual = predicted-x[None, :]
    mean = b.mean(0)
    # The grid is symmetric, so reversal of the angle axis is exact reflection.
    if not np.array_equal(x, -x[::-1]):
        raise ValueError('Symmetric angle grid required')
    mean_nodes = counts[:, :, -2:].mean(0)
    mirror = mean_nodes[:, 0]-mean_nodes[::-1, 1]
    mirror_rmse = float(np.sqrt(np.mean(mirror**2))/abs(k))
    rmse = float(np.sqrt(np.mean(residual**2)))
    reversal = float(np.maximum(0, -orientation*np.diff(mean)).sum()/abs(k))
    nonzero = np.abs(x) >= 5
    signed = orientation*mean[nonzero]*np.sign(x[nonzero])
    dominance = float(np.mean(np.maximum(0, -signed))/abs(k))
    zero = np.flatnonzero(x == 0)
    center = float(mean[zero[0]]/k) if len(zero) else 0.
    pair_probability = []
    for j in range(len(x)-1):
        if x[j+1]-x[j] != 5:
            continue
        delta = orientation*(b[:, j+1, None]-b[None, :, j])
        delta = delta[~np.eye(len(b), dtype=bool)]
        pair_probability.append(float(np.mean(delta>0)+.5*np.mean(delta==0)))
    valid_errors = residual[:, nonzero]
    return dict(loss=rmse+mirror_rmse+reversal+dominance,
        flat=False, feasible=bool(np.all(signed>0) and np.all(orientation*np.diff(mean)>0)),
        slope_counts_per_degree=k, raw_linear_rmse_deg=rmse,
        raw_linear_mae_deg=float(np.abs(valid_errors).mean()),
        p90_absolute_error_deg=float(np.quantile(np.abs(valid_errors), .9)),
        within_5deg_fraction=float(np.mean(np.abs(valid_errors)<=5)),
        mirror_rmse_deg=mirror_rmse, reversal_penalty_deg=reversal,
        dominance_penalty_deg=dominance, center_offset_equivalent_deg=center,
        dominance_fraction_of_mean_angles=float(np.mean(signed>0)),
        dominance_fraction_of_trials=float(np.mean(orientation*b[:,nonzero]*np.sign(x[nonzero])>0)),
        mean_curve_reversals=int(np.sum(orientation*np.diff(mean)<0)),
        mean_curve_plateaus=int(np.sum(np.diff(mean)==0)),
        mean_5deg_ordering=float(np.mean(pair_probability)) if pair_probability else 0.,
        worst_5deg_ordering=float(np.min(pair_probability)) if pair_probability else 0.,
        negative_mae_deg=float(np.abs(residual[:, x<=-5]).mean()),
        positive_mae_deg=float(np.abs(residual[:, x>=5]).mean()),
        fixed_zero_intercept=True)


def individual(genes, parameters):
    return tuple(genes)+parameter_key(parameters)


def split(item):
    return item[:32], dict(zip(PARAMS, item[32:]))


_SCH = _ANGLES = _CACHE = None


def init_worker(sch, angles):
    global _SCH, _ANGLES, _CACHE
    _SCH = sch
    _ANGLES = np.asarray(angles)
    _CACHE = {}


def worker(item):
    genes, p = split(item)
    try:
        counts, traffic = measure(p, bank_columns(unpack(genes)), _ANGLES, _SCH, _CACHE)
        m = metrics(counts, _ANGLES)
        return dict(metrics=m, invalid=False, max_pending=traffic['max_pending'])
    except ValueError as error:
        return dict(metrics=dict(loss=20000., feasible=False), invalid=True, reason=str(error))


def save(name, data):
    (OUT/name).write_text(json.dumps(data, indent=2, allow_nan=False,
        default=lambda v: v.item() if isinstance(v, np.generic) else v.tolist())+'\n')


def evaluate(items, sch, angles, workers):
    with ProcessPoolExecutor(max_workers=workers, initializer=init_worker,
                             initargs=(sch, angles)) as pool:
        return dict(zip(items, pool.map(worker, items, chunksize=4)))


def rank(records, require_feasible=False):
    return sorted(records, key=lambda k: (
        (not records[k]['metrics']['feasible']) if require_feasible else False,
        records[k]['metrics']['loss']))


def diverse(records, limit):
    chosen = []
    for item in rank(records):
        if records[item]['invalid']:
            continue
        if all(sum(a!=b for a,b in zip(item[:32], old[:32]))>=2 or
               item[32:]!=old[32:] for old in chosen):
            chosen.append(item)
        if len(chosen)==limit:
            break
    return chosen


def maps_initial(rng, population):
    maps = initial_maps(rng, max(192, population))
    result = []
    parameter_pool = candidates(256, rng)
    for i, genes in enumerate(maps[:population]):
        # The current role profile is the central starting point. Other profiles
        # allow routing and neuronal operating point to adapt together.
        p = BASELINE.copy() if i%2==0 else parameter_pool[int(rng.integers(len(parameter_pool)))]
        result.append(individual(genes, p))
    for ti in [2,3,4,6,8,12,16]:
        for period in [25000,100000,500000,1000000]:
            w = np.zeros((8,8), dtype=np.int8)
            w[0,-2:] = [1,-1]; w[1,-2:] = [-1,1]
            result.append(individual(pack(w), {**BASELINE, 'auditory_threshold':ti,
                                               'leak_period_ns':period}))
    # Project the previous asymmetric map onto mirrored alternatives, never
    # average ternary values into an analogue weight.
    old = np.asarray(json.loads((ROOT/'selected_map.json').read_text())['weights'], dtype=np.int8)
    from train import ORBITS
    for source in [0,1]:
        genes = tuple(int(old[pair[source]]) for pair in ORBITS)
        for p in [BASELINE, {**BASELINE,'leak_period_ns':100000}]:
            result.append(individual(genes,p))
    return list(dict.fromkeys(result))


def mutate_item(parent, rng, pool):
    genes, p = split(parent)
    if rng.random()<.82:
        genes = mutate(genes, rng)
    if rng.random()<.30:
        if rng.random()<.12:
            p = pool[int(rng.integers(len(pool)))].copy()
        else:
            nearby = neighbours(p)
            if nearby:
                p = nearby[int(rng.integers(len(nearby)))]
    return individual(genes,p)


def figures(data, angles, results, chosen):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,
        'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    fig, axes = plt.subplots(1,2,figsize=(12,4.8),layout='constrained')
    for ax, name, label in zip(axes, ['baseline','selected'], ['Previous asymmetric bank / 12/6/3',
                                                              'New mirrored bank and selected parameters']):
        for node, channel, color in [(-2,'Left','#d45e24'),(-1,'Right','#1478ad')]:
            values = data[name][:,:,node]
            mean, sd = values.mean(0), values.std(0,ddof=1)
            ax.plot(angles,mean,color=color,label=channel)
            ax.fill_between(angles,np.maximum(0,mean-sd),mean+sd,color=color,alpha=.15)
        ax.set(title=label,xlabel='Signed source angle (degrees)',ylabel='Output spikes / 200 ms')
        ax.legend()
    profile='/'.join(str(chosen[k]) for k in PARAMS[:3])
    fig.suptitle(f'8x excitation; 6 us readout; 64 fresh trials; shading +/-1 trial SD\n'
                 f'Selected thresholds {profile}; common gain {chosen["synaptic_gain"]}; '
                 f'leak tick {chosen["leak_period_ns"]/1000:g} us, '
                 f'p={chosen["leak_prob"]/65536:.3g}, step {chosen["leak_step"]}',fontsize=11)
    fig.savefig(OUT/'01_output_counts.png',dpi=160,bbox_inches='tight');plt.close(fig)
    fig, axes=plt.subplots(2,1,figsize=(10,8),sharex=True,layout='constrained')
    for ax,name,label in zip(axes,['baseline','selected'],['Previous asymmetric bank','New mirrored bank']):
        b=data[name][:,:,-1]-data[name][:,:,-2]
        mean,sd=b.mean(0),b.std(0,ddof=1)
        ax.plot(angles,mean,color='#1478ad',label='Raw R - L mean')
        ax.fill_between(angles,mean-sd,mean+sd,color='#1478ad',alpha=.15,label='+/-1 trial SD')
        k=results[name]['metrics']['slope_counts_per_degree']
        ax.plot(angles,k*angles,color='#d45e24',ls='--',label=f'Calibration line: B = {k:.4g} theta')
        ax.axhline(0,color='#777',lw=.7);ax.axvline(0,color='#777',lw=.7)
        m=results[name]['metrics']
        ax.set(title=f'{label}: raw linear MAE {m["raw_linear_mae_deg"]:.2f} deg; '
                     f'5-deg mean reversals {m["five_degree_mean_reversals"]}',ylabel='R - L spikes / 200 ms')
        ax.legend(fontsize=8)
    axes[-1].set_xlabel('Signed source angle (degrees; positive = right leads)')
    fig.suptitle('Raw opponent balance: no offset removal and no nonlinear decoder\n'
                 'Slope fitted on 32 separate calibration trials; intercept fixed at zero',fontsize=11)
    fig.savefig(OUT/'02_raw_balance.png',dpi=160,bbox_inches='tight');plt.close(fig)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=6)
    parser.add_argument('--population',type=int,default=96)
    parser.add_argument('--generations',type=int,default=80)
    args=parser.parse_args()
    start=time.perf_counter();OUT.mkdir(exist_ok=True)
    rng=np.random.default_rng(20261028800)
    used=[]
    for path,names in [(ROOT/'protocol.json',['train','development','calibration','test']),
                       (ROOT/'optimised_8x/protocol.json',['training','development','calibration','test'])]:
        prior=json.loads(path.read_text())
        used += [s for name in names for s in prior[name]['seeds']]
    protocol={}
    for name,seed,n in [('training',20261028801,4),('development',20261028802,16),
                        ('calibration',20261028803,32),('test',20261028804,64)]:
        protocol[name]=schedules(seed,n,used);used+=protocol[name]['seeds']
    save('protocol.json',dict(**protocol,train_angles=COARSE.tolist(),selection_angles=DENSE.tolist(),
        population=args.population,generations=args.generations,seed=20261028800,
        objective='Leave-one-schedule-out RMSE of B/k-theta, plus mirror-channel RMSE/abs(k), '
                  'plus total backward travel/abs(k), plus wrong-dominance magnitude/abs(k). '
                  'k is a single origin-constrained slope; both signs allowed. No nonlinear decoder.',
        symmetry='W = W[RP][:,CP] exactly, ternary -1/0/+1. RP pairs auditory L/R and '
                 'N1/N4,N2/N5,N3/N6; CP swaps those hidden pairs and OL/OR. '
                 'No untied final stage. This is routing symmetry, not identical stochastic realizations.',
        parameters='Thresholds shared within each role; one gain/leak law shared by all 10. '
                   '8x binary excitation, 300Hz sound, 22.5cm spacing, 200ms windows, '
                   '6us readout/50ns release and event capture remain unchanged.',
        limits='Ideal noiseless encoder; finite evolutionary search, no global-optimum claim. '
               'Distinct LFSR states use one recurrence. Queue conservation checked every simulation.'))
    initial=maps_initial(rng,args.population)
    # Compile before numeric worker processes fork.
    init_worker(protocol['training'],COARSE);worker(initial[0])
    archive={};history=[];pool_parameters=candidates(512,rng)
    with ProcessPoolExecutor(max_workers=args.workers,initializer=init_worker,
                             initargs=(protocol['training'],COARSE)) as pool:
        pending=initial
        for generation in range(args.generations):
            archive.update(zip(pending,pool.map(worker,pending,chunksize=4)))
            ordered=rank(archive);best=archive[ordered[0]]
            history.append(dict(generation=generation,candidates=len(archive),
                                loss=best['metrics']['loss'],feasible=best['metrics']['feasible']))
            if generation%5==0 or generation==args.generations-1:
                print(f'Evolution {generation+1}/{args.generations}: {len(archive)} candidates; '
                      f'loss {best["metrics"]["loss"]:.3f}; {time.perf_counter()-start:.1f}s',flush=True)
            parents=diverse(archive,max(12,args.population//4))
            pending=[];seen=set(archive)
            while len(pending)<args.population:
                parent=parents[int(rng.integers(len(parents)))]
                item=mutate_item(parent,rng,pool_parameters)
                if item not in seen:
                    pending.append(item);seen.add(item)
    # Refine neuron parameters around multiple good maps, preserving all mirrors.
    extra=set()
    for item in diverse(archive,8):
        genes,p=split(item)
        extra.update(individual(genes,q) for q in neighbours(p))
    extra=list(extra-set(archive))
    archive.update(evaluate(extra,protocol['training'],COARSE,args.workers))
    finalists=diverse(archive,48)
    # Always evaluate the original mirror-symmetric ISCAS routing too.
    reference=individual(pack(original_map(6)),BASELINE)
    if reference not in finalists:finalists.append(reference)
    development=evaluate(finalists,protocol['development'],DENSE,args.workers)
    chosen_item=rank(development,require_feasible=True)[0]
    genes,chosen=split(chosen_item);weights=unpack(genes)
    if not np.array_equal(weights,weights[RP][:,CP]):raise RuntimeError('Mirror symmetry broken')
    save('selected_map.json',dict(weights=weights.tolist(),binary_columns=bank_columns(weights).tolist(),
        rows=ROWS,destinations=DEST,mirror_symmetric=True,parameters=chosen,
        development=development[chosen_item],selected_before_test=True))
    with (OUT/'memory_map.txt').open('w') as f:
        f.write('Each pair: Exc,Inh; 10 excitation, 01 inhibition, 00 disconnected.\n')
        f.write('Destinations: '+' '.join(DEST)+'\n')
        for name,row in zip(ROWS,weights):
            f.write(name+'  '+' '.join({1:'10',-1:'01',0:'00'}[int(v)] for v in row)+'\n')
    print('SELECTED '+json.dumps(chosen)+'; development '+json.dumps(development[chosen_item]),flush=True)
    # Final test never influences settings or map selection.
    baseline_weights=np.array(json.loads((ROOT/'selected_map.json').read_text())['weights'],dtype=np.int8)
    angles=np.arange(-60,61,dtype=float);data={};results={}
    for name,w,p in [('baseline',baseline_weights,BASELINE),('selected',weights,chosen)]:
        calibration,_=measure(p,bank_columns(w),DENSE,protocol['calibration'])
        k=slope(calibration,DENSE)
        observations,traffic=measure(p,bank_columns(w),angles,protocol['test'])
        m=metrics(observations,angles,fixed_slope=k)
        coarse_m=metrics(observations[:,::5],DENSE,fixed_slope=k)
        m['five_degree_mean_reversals']=coarse_m.get('mean_curve_reversals',24)
        m['five_degree_mean_plateaus']=coarse_m.get('mean_curve_plateaus',24)
        m['five_degree_feasible']=coarse_m['feasible']
        m['mean_5deg_ordering']=coarse_m.get('mean_5deg_ordering',0.)
        m['worst_5deg_ordering']=coarse_m.get('worst_5deg_ordering',0.)
        data[name]=observations;results[name]=dict(metrics=m,traffic=traffic)
        print(name.upper()+' '+json.dumps(results[name]),flush=True)
    figures(data,angles,results,chosen)
    save('summary.json',dict(results=results,parameters=chosen,mirror_symmetric=True,
        routing_sha256=hashlib.sha256(weights.tobytes()).hexdigest(),
        candidates_evaluated=len(archive),elapsed_s=time.perf_counter()-start,
        development=development[chosen_item],no_decoder=True,
        engine_sha256=hashlib.sha256((ROOT/'model.py').read_bytes()).hexdigest(),
        optimiser_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    with (OUT/'angular_summary.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['case','angle_deg','left_mean','right_mean','balance_mean','balance_sd'])
        for name,a in data.items():
            for j,angle in enumerate(angles):
                b=a[:,j,-1]-a[:,j,-2]
                writer.writerow([name,angle,*a[:,j,-2:].mean(0),b.mean(),b.std(ddof=1)])
    print('COMPLETE',flush=True)


if __name__=='__main__':main()
