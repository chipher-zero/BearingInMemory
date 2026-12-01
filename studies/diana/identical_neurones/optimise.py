"""Identical-neurone optimisation for bearing within each hemisphere.

No pair crosses the midline. No correct-side or spike-rate term is rewarded.
Candidate and selection measurements remain in RAM; only compact scores, summary,
parameters, angular means and two graphs are retained. Numerical workers are CPU
processes running this same fixed experiment, not autonomous agents.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,os,platform,sys,tempfile,time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict,replace
from itertools import product
from pathlib import Path
import numpy as np
_mpl=tempfile.TemporaryDirectory(prefix='edf-identical-mpl-')
os.environ.setdefault('MPLCONFIGDIR',_mpl.name)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import Config,simulate,stimulus,BILATERAL

ROOT=Path(__file__).resolve().parent
BASE=Config(**json.loads((ROOT/'baseline.json').read_text()))
PARAMS=['threshold','synaptic_gain','leak_period_ns','leak_prob','leak_step']

def dump(name,value):
    (ROOT/name).write_text(json.dumps(value,indent=2,allow_nan=False,
        default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist())+'\n')

def save_csv(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def schedule(seed,n,excluded=()):
    rng=np.random.default_rng(seed)
    possible=np.array(sorted(set(range(1,65536))-set(excluded)))
    return dict(seeds=rng.choice(possible,size=n,replace=False).tolist(),
        onsets_ns=rng.integers(0,3_333_333,size=n).tolist(),leak_fractions=rng.random(n).tolist())

def evaluate(c,angles,sch,cache):
    n=len(sch['seeds']);counts=np.zeros((n,len(angles),6),dtype=np.int64)
    max_queue=0;max_wait=0.;busy=[];source_total=0
    for i in range(n):
        cc=replace(c,seed=sch['seeds'][i],initial_phase_ns=sch['onsets_ns'][i],
            leak_phase_ns=int(sch['leak_fractions'][i]*c.leak_period_ns))
        for j,angle in enumerate(angles):
            key=(i,float(angle))
            if key not in cache:cache[key]=stimulus(cc,float(angle))
            r=simulate(cc,float(angle),events=cache[key])
            counts[i,j]=[r['input_left'],r['input_right'],*r['row_source_counts'][2:],r['left'],r['right']]
            max_queue=max(max_queue,r['max_pending']);max_wait=max(max_wait,r['max_wait_us'])
            busy.append(r['utilisation']);source_total+=sum(r['source_events'])
    return counts,dict(max_pending=max_queue,max_wait_us=max_wait,mean_busy=float(np.mean(busy)),
        source_events=source_total,all_serviced=True)

def probability(a,b):
    d=b[None,:]-a[:,None]
    d=d[~np.eye(len(a),dtype=bool)]
    return float(np.mean(d>0)+.5*np.mean(d==0))

def ordering(balance,angles,orientation):
    result={}
    for side,valid in [('negative',(angles>=-60)&(angles<=-5)),('positive',(angles>=5)&(angles<=60))]:
        rows={}
        for separation in [5,10]:
            p=[]
            for i in np.flatnonzero(valid):
                hit=np.flatnonzero((angles==angles[i]+separation)&valid)
                if len(hit):
                    p.append(probability(orientation*balance[:,i],orientation*balance[:,hit[0]]))
            rows[str(separation)]=p
        result[side]=rows
    return result

def score(counts,angles,orientation=None):
    b=counts[:,:,5]-counts[:,:,4];options=[]
    for direction in ([1,-1] if orientation is None else [orientation]):
        p=ordering(b,angles,direction)
        m5=min(float(np.mean(p[s]['5'])) for s in p)
        q5=min(float(np.quantile(p[s]['5'],.2)) for s in p)
        minimum5=min(float(np.min(p[s]['5'])) for s in p)
        m10=min(float(np.mean(p[s]['10'])) for s in p)
        value=.40*m5+.35*minimum5+.10*q5+.15*m10
        options.append(dict(score=value,orientation=direction,worse_side_mean_5deg=m5,
            worst_interval_5deg=minimum5,
            worse_side_quintile_5deg=q5,worse_side_mean_10deg=m10,
            positive_mean_5deg=float(np.mean(p['positive']['5'])),
            negative_mean_5deg=float(np.mean(p['negative']['5'])),
            fraction_5deg_pairs_at_95=float(np.mean(np.array(p['positive']['5']+p['negative']['5'])>=.95))))
    return max(options,key=lambda x:x['score'])

def candidate_config(row):return replace(BASE,**{k:int(row[k]) for k in PARAMS})

def batch(task):
    batch_id,rows,sch=task
    angles=np.r_[np.arange(-60,-4,5),np.arange(5,61,5)].astype(float)
    out=[];cache={};probe_angles=np.array([-60.,-5.,5.,60.])
    probe={k:v[:2] for k,v in sch.items()};probe_cache={}
    for row in rows:
        c=candidate_config(row)
        small,_=evaluate(c,probe_angles,probe,probe_cache)
        if small[:,:,4:].sum()==0:
            s=dict(score=.5,orientation=1,worse_side_mean_5deg=.5,worst_interval_5deg=.5,worse_side_quintile_5deg=.5,
                worse_side_mean_10deg=.5,positive_mean_5deg=.5,negative_mean_5deg=.5,fraction_5deg_pairs_at_95=0.)
            inactive=True
        else:
            counts,_=evaluate(c,angles,sch,cache);s=score(counts,angles);inactive=False
        out.append({**row,**s,'inactive_probe':inactive})
    return out

def metrics(counts,angles,traffic,orientation):
    result=score(counts,angles,orientation);balance=counts[:,:,5]-counts[:,:,4]
    for side,mask in [('positive',(angles>=5)&(angles<=60)),('negative',(angles>=-60)&(angles<=-5))]:
        x=angles[mask];b=balance[:,mask];mean=b.mean(0)
        slope,intercept=np.polyfit(x,mean,1);res=mean-(slope*x+intercept)
        ss=float(np.sum((mean-mean.mean())**2))
        result[side]=dict(slope_counts_per_degree=float(slope),intercept_counts=float(intercept),
            r2_of_mean=float(1-np.sum(res**2)/ss) if ss else 0.,
            fitted_change_over_55deg=float(55*slope),
            rms_trial_sd_counts=float(np.sqrt(np.mean(b.var(0,ddof=1)))))
    return {**result,**traffic, 'mean_input_hz':float(counts[:,:,:2].mean()/.2),
        'mean_output_hz':float(counts[:,:,4:].mean()/.2)}

def plots(data,angles,results):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    base=data['baseline'];best=data['selected']
    fig,ax=plt.subplots(figsize=(9,4.8),layout='constrained')
    for node,label,color in [(4,'Left','#d45e24'),(5,'Right','#1478ad')]:
        mean=best[:,:,node].mean(0);sd=best[:,:,node].std(0,ddof=1)
        ax.plot(angles,mean,color=color,label=label+' output, selected shared parameters')
        ax.fill_between(angles,mean-sd,mean+sd,color=color,alpha=.13)
        ax.plot(angles,base[:,:,node].mean(0),color=color,ls='--',alpha=.7,label=label+' output, common reference parameters')
    ax.set(xlabel='Source angle (degrees; positive = right leads)',ylabel='Output spikes / 200 ms',
        title='ISCAS bank; all six neurones identical\n64 new trials, 22.5 cm, 6 us readout; shading +/-1 trial SD')
    ax.legend(fontsize=7,ncol=2);fig.savefig(ROOT/'01_output_counts.png',dpi=160,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(2,1,figsize=(9,7),sharex=True,gridspec_kw={'height_ratios':[2,1]},layout='constrained')
    ax=axes[0]
    b=best[:,:,5]-best[:,:,4];mean=b.mean(0);sd=b.std(0,ddof=1)
    ax.plot(angles,mean,color='#1478ad',label='Selected shared parameters')
    ax.fill_between(angles,mean-sd,mean+sd,color='#1478ad',alpha=.15,label='Across-trial +/-1 SD')
    ax.plot(angles,(base[:,:,5]-base[:,:,4]).mean(0),color='#65717a',ls='--',label='Common reference parameters')
    for side,mask in [('positive',(angles>=5)&(angles<=60)),('negative',(angles>=-60)&(angles<=-5))]:
        fit=results['selected'][side]
        ax.plot(angles[mask],fit['slope_counts_per_degree']*angles[mask]+fit['intercept_counts'],color='#d45e24',ls=':',lw=1.5)
    ax.axvspan(-5,5,color='#777777',alpha=.1,label='Excluded from optimisation')
    ax.axhline(0,color='#777777',lw=.8);ax.set_ylabel('Count balance R - L / 200 ms')
    ax.set_title('Bearing objective excludes the left/right transition\nDotted lines fit the two 5-to-60-degree branches separately')
    ax.legend(fontsize=8,ncol=2)
    for key,color,label in [('baseline','#65717a','Common reference'),('selected','#1478ad','Selected shared parameters')]:
        counts=data[key];bb=counts[:,:,5]-counts[:,:,4]
        direction=results[key]['orientation'];p=ordering(bb,angles,direction)
        for side,mask in [('negative',(angles>=-60)&(angles<=-5)),('positive',(angles>=5)&(angles<=60))]:
            x=angles[mask];mids=x[:-5]+2.5
            axes[1].plot(mids,p[side]['5'],color=color,label=label if side=='negative' else None)
    axes[1].axhline(.5,color='#777777',ls=':',lw=.8);axes[1].axhline(.95,color='#777777',ls='--',lw=.8)
    axes[1].set(xlabel='Source angle / midpoint of compared angles (degrees)',
        ylabel='5-degree ordering probability',ylim=(0,1.02))
    axes[1].legend(fontsize=8)
    fig.savefig(ROOT/'02_bearing_balance.png',dpi=160,bbox_inches='tight');plt.close(fig)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=6)
    parser.add_argument('--candidates',type=int,default=0,help='0 = full grid');args=parser.parse_args()
    start=time.perf_counter()
    coarse=schedule(20261028201,12);refine=schedule(20261028202,32,coarse['seeds'])
    used=coarse['seeds']+refine['seeds'];valid=schedule(20261028203,64,used)
    grid=[]
    for threshold,gain in product([2,3,4,5,6,8,10,12,16,24,32,48,64],[1,2,3,4,6,8,12,16,24,32]):
        if gain>threshold:continue
        grid.append(dict(threshold=threshold,synaptic_gain=gain,leak_period_ns=1_000_000,leak_prob=0,leak_step=1))
        for period,prob,step in product([25_000,50_000,100_000,250_000,500_000,1_000_000,2_000_000,5_000_000],
                                      [8192,32768,57344,65535],[1,2,4,8]):
            grid.append(dict(threshold=threshold,synaptic_gain=gain,leak_period_ns=period,leak_prob=prob,leak_step=step))
    rng=np.random.default_rng(20261028204)
    reference={k:asdict(BASE)[k] for k in PARAMS}
    grid=[r for r in grid if r!=reference]
    picks=rng.choice(len(grid),size=min(args.candidates-1,len(grid)) if args.candidates else len(grid),replace=False)
    candidates=[dict(candidate=0,**reference)]+[dict(candidate=i+1,**grid[j]) for i,j in enumerate(picks)]
    protocol=dict(all_neurones_identical=True,shared_parameters=PARAMS,bank=BILATERAL.tolist(),
        fixed_configuration=asdict(BASE),range_grid_size=len(grid)+1,candidate_count=len(candidates),
        selection_seed=20261028204,coarse=coarse,refine=refine,validation=valid,
        objective='For each orientation +/-1: 0.40 worse-hemisphere mean 5deg ordering + 0.35 minimum 5deg ordering across both hemispheres + 0.10 worse-hemisphere lower-quintile 5deg ordering + 0.15 worse-hemisphere mean 10deg ordering. Select orientation using training only; freeze before validation.',
        domain='Only angle pairs wholly inside +5..+60 or -60..-5 degrees. No cross-midline pairs. No side-classification term and no spike-rate reward.',
        gain='One common internal g: deltaV = g*(Exc-Inh); E/I remain bits; 11 cancels.',
        stages=f'{len(candidates)} grid candidates on 12 trials, 5deg grid; 80 diverse finalists plus common baseline on 32 new trials, 1deg grid; local one-coordinate refinement; 64 untouched validation trials.',
        protocol_revision='A preliminary 2048-candidate mean/quintile search produced a within-hemisphere reversal near 30 degrees. Its outputs were discarded; this search adds an explicit worst-interval term and uses fresh schedules in all three stages.',
        inactive_screen='Skip candidates with zero output on all eight probe cases: first two selection schedules, angles -60,-5,+5,+60. Score as chance.',
        limitations='Ideal noiseless 300 Hz binary front end; same LFSR recurrence with distinct states, independence not assumed. Functional event/leak model, not RTL equivalence or physical array qualification.')
    dump('protocol.json',protocol)
    simulate(BASE,0.) # Compile once before numerical workers fork.
    blocks=[candidates[i:i+32] for i in range(0,len(candidates),32)]
    tasks=[(i,block,coarse) for i,block in enumerate(blocks)]
    scored=[]
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        for rows in executor.map(batch,tasks):
            scored.extend(rows)
            print(f'Screened {len(scored)}/{len(candidates)}; best bearing score {max(r["score"] for r in scored):.4f}; {time.perf_counter()-start:.1f}s',flush=True)
    save_csv('search_scores.csv',scored)
    ranked=sorted(scored,key=lambda r:r['score'],reverse=True)
    shortlist=[];per_pair={}
    for row in ranked:
        pair=(row['threshold'],row['synaptic_gain'])
        if per_pair.get(pair,0)>=2:continue
        shortlist.append(row);per_pair[pair]=per_pair.get(pair,0)+1
        if len(shortlist)==80:break
    if not any(r['candidate']==0 for r in shortlist):shortlist.append(scored[0])
    dense=np.r_[np.arange(-60,-4),np.arange(5,61)].astype(float)
    cache={};refined=[]
    for i,row in enumerate(shortlist):
        counts,traffic=evaluate(candidate_config(row),dense,refine,cache)
        result={k:row[k] for k in ['candidate',*PARAMS]};result.update(score(counts,dense))
        refined.append(result)
        print(f'Refined {i+1}/{len(shortlist)}: {result["score"]:.4f}; {time.perf_counter()-start:.1f}s',flush=True)
    best=max(refined,key=lambda r:r['score']);neighbours=[]
    for key,deltas in [('threshold',[-2,-1,1,2]),('synaptic_gain',[-2,-1,1,2]),
        ('leak_period_ns',[-.23,-.11,.11,.23]),('leak_step',[-1,1]),('leak_prob',[-8192,8192])]:
        for delta in deltas:
            r={k:best[k] for k in PARAMS}
            r[key]=int(round(r[key]*(1+delta))) if key=='leak_period_ns' else r[key]+delta
            if not (1<=r['synaptic_gain']<=r['threshold']<=32767 and 0<=r['leak_prob']<=65535 and r['leak_step']>=1 and r['leak_period_ns']>=1000):continue
            if any(all(r[k]==s[k] for k in PARAMS) for s in refined+neighbours):continue
            neighbours.append(dict(candidate=f'local_{len(neighbours)}',**r))
    for i,row in enumerate(neighbours):
        counts,_=evaluate(candidate_config(row),dense,refine,cache)
        result={**row,**score(counts,dense)};refined.append(result)
        print(f'Local {i+1}/{len(neighbours)}: {result["score"]:.4f}; {time.perf_counter()-start:.1f}s',flush=True)
    refined.sort(key=lambda r:r['score'],reverse=True);save_csv('refined_scores.csv',refined)
    selected=refined[0];chosen=candidate_config(selected)
    dump('selected.json',asdict(chosen))
    dump('selection.json',dict(chosen=selected,selection_complete_before_validation=True))
    reference_selection=next(r for r in refined if r['candidate']==0)
    # No changes or reselection based on validation.
    data={};results={};angles=np.arange(-60,61,dtype=float);cache={}
    for key,c,direction in [('baseline',BASE,reference_selection['orientation']),('selected',chosen,selected['orientation'])]:
        counts,traffic=evaluate(c,angles,valid,cache);data[key]=counts
        results[key]=metrics(counts,angles,traffic,direction)
        print(f'Validated {key}: '+json.dumps(results[key]),flush=True)
    plots(data,angles,results)
    rows=[]
    for key,a in data.items():
        b=a[:,:,5]-a[:,:,4]
        for i,angle in enumerate(angles):rows.append(dict(profile=key,angle_deg=angle,
            left_mean=float(a[:,i,4].mean()),right_mean=float(a[:,i,5].mean()),
            balance_mean=float(b[:,i].mean()),balance_sd=float(b[:,i].std(ddof=1))))
    save_csv('angular_summary.csv',rows)
    dump('summary.json',dict(validation=results,selected_parameters={k:asdict(chosen)[k] for k in PARAMS},
        elapsed_s=time.perf_counter()-start,validation_trials=64,
        seed_overlap_with_selection=sorted(set(valid['seeds'])&set(used)),
        all_neurones_identical=True,no_midline_reward=True,
        model_sha256=hashlib.sha256((ROOT/'model.py').read_bytes()).hexdigest(),
        optimiser_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        python=sys.version,platform=platform.platform()))
    print('COMPLETE',flush=True)

if __name__=='__main__':main()
