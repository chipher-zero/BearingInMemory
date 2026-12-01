"""Constrain the two R-L branch fits to positive slopes on signed theta.

Reuse the unchanged neurone/controller model and same shared-parameter grid.
No sign flips or angle-axis reversals; each selected parameter is common to all
six neurones. Store only compact scores, final means and two graphs.
"""
from __future__ import annotations
import argparse,csv,gzip,hashlib,json,time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from itertools import product
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from model import simulate,BILATERAL
from optimise import BASE,PARAMS,candidate_config,evaluate,schedule,score,metrics,ordering

HERE=Path(__file__).resolve().parent
OUT=HERE/'positive_slope'


def dump(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,allow_nan=False,
        default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist())+'\n')


def save_scores(name,rows):
    with gzip.open(OUT/name,'wt',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)


def constrained_score(counts,angles):
    result=score(counts,angles,orientation=1)  # Never learn or flip orientation.
    balance=counts[:,:,5]-counts[:,:,4]
    lower=[];means=[]
    for side,mask in [('negative',(angles>=-60)&(angles<=-5)),('positive',(angles>=5)&(angles<=60))]:
        x=angles[mask];xc=x-x.mean()
        slopes=balance[:,mask]@xc/float(xc@xc)
        mean=float(slopes.mean());se=float(slopes.std(ddof=1)/np.sqrt(len(slopes)))
        result[side+'_slope']=mean
        result[side+'_slope_se']=se
        result[side+'_slope_minus_2se']=mean-2*se
        lower.append(mean-2*se);means.append(mean)
    result['both_fitted_slopes_positive']=bool(min(means)>0)
    # Guard against accepting effectively flat responses on sampling fluctuations.
    # This is a declared two-SE margin, not a claim of independent LFSR streams.
    result['feasible']=bool(min(lower)>0)
    result['constraint_margin']=float(min(lower))
    return result


def rank(row):
    return (int(row['feasible']),row['score'] if row['feasible'] else
            int(row['both_fitted_slopes_positive']),
            row['score'] if row['both_fitted_slopes_positive'] else row['constraint_margin'])


def grid():
    result=[]
    for threshold,gain in product([2,3,4,5,6,8,10,12,16,24,32,48,64],[1,2,3,4,6,8,12,16,24,32]):
        if gain>threshold:continue
        result.append(dict(threshold=threshold,synaptic_gain=gain,leak_period_ns=1_000_000,leak_prob=0,leak_step=1))
        for period,prob,step in product([25_000,50_000,100_000,250_000,500_000,1_000_000,2_000_000,5_000_000],
                                        [8192,32768,57344,65535],[1,2,4,8]):
            result.append(dict(threshold=threshold,synaptic_gain=gain,leak_period_ns=period,leak_prob=prob,leak_step=step))
    reference={k:asdict(BASE)[k] for k in PARAMS}
    others=[r for r in result if r!=reference]
    rng=np.random.default_rng(20261028304)
    return [dict(candidate=0,**reference)]+[dict(candidate=i+1,**others[j]) for i,j in enumerate(rng.permutation(len(others)))]


def batch(task):
    rows,sch=task
    angles=np.r_[np.arange(-60,-4,5),np.arange(5,61,5)].astype(float)
    cache={};out=[];probe={k:v[:2] for k,v in sch.items()};pcache={}
    for row in rows:
        c=candidate_config(row)
        small,_=evaluate(c,np.array([-60.,-5.,5.,60.]),probe,pcache)
        inactive=small[:,:,4:].sum()==0
        if inactive:counts=np.zeros((len(sch['seeds']),len(angles),6),dtype=np.int64)
        else:counts,_=evaluate(c,angles,sch,cache)
        out.append({**row,**constrained_score(counts,angles),'inactive_probe':bool(inactive)})
    return out


def figures(data,angles,results,status):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    label='Constrained selection' if status else 'Best attempt: constraint not met'
    previous=data['previous'];current=data['constrained']
    fig,ax=plt.subplots(figsize=(9,4.8),layout='constrained')
    for node,name,color in [(4,'Left','#d45e24'),(5,'Right','#1478ad')]:
        mean=current[:,:,node].mean(0);sd=current[:,:,node].std(0,ddof=1)
        ax.plot(angles,mean,color=color,label=name+'; '+label.lower())
        ax.fill_between(angles,mean-sd,mean+sd,color=color,alpha=.13)
        ax.plot(angles,previous[:,:,node].mean(0),color=color,ls='--',alpha=.65,label=name+'; previous selection')
    ax.set(xlabel='Source angle (degrees; signed theta)',ylabel='Output spikes / 200 ms',
        title='ISCAS bank; six identical neurones; 6 us readout\nPositive R-L branch-fit slopes required; 64 new validation trials')
    ax.legend(fontsize=7,ncol=2)
    fig.savefig(OUT/'01_output_counts.png',dpi=160,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(2,1,figsize=(9,7),sharex=True,gridspec_kw={'height_ratios':[2,1]},layout='constrained')
    b=current[:,:,5]-current[:,:,4];mean=b.mean(0);sd=b.std(0,ddof=1)
    ax=axes[0];ax.plot(angles,mean,color='#1478ad',label=label)
    ax.fill_between(angles,mean-sd,mean+sd,color='#1478ad',alpha=.15,label='+/-1 trial SD')
    ax.plot(angles,(previous[:,:,5]-previous[:,:,4]).mean(0),color='#65717a',ls='--',label='Previous selection')
    for side,mask in [('negative',(angles>=-60)&(angles<=-5)),('positive',(angles>=5)&(angles<=60))]:
        fit=results['constrained'][side]
        ax.plot(angles[mask],fit['slope_counts_per_degree']*angles[mask]+fit['intercept_counts'],ls=':',color='#d45e24',
            label=f'{side} fit: {fit["slope_counts_per_degree"]:+.4f} counts/degree')
    ax.axvspan(-5,5,color='#777777',alpha=.1);ax.axhline(0,color='#777777',lw=.8)
    ax.set(ylabel='Output count balance R - L / 200 ms',title='Positive means d(R-L)/d(theta) > 0 on BOTH signed-angle branches')
    ax.legend(fontsize=7,ncol=2)
    for key,color,name in [('previous','#65717a','Previous selection'),('constrained','#1478ad',label)]:
        bb=data[key][:,:,5]-data[key][:,:,4];p=ordering(bb,angles,1)
        for side,mask in [('negative',(angles>=-60)&(angles<=-5)),('positive',(angles>=5)&(angles<=60))]:
            x=angles[mask]
            axes[1].plot(x[:-5]+2.5,p[side]['5'],color=color,label=name if side=='negative' else None)
    axes[1].axhline(.5,color='#777777',ls=':',lw=.8);axes[1].axhline(.95,color='#777777',ls='--',lw=.8)
    axes[1].set(xlabel='Signed source angle / comparison midpoint (degrees)',ylabel='5-degree increasing-order probability',ylim=(0,1.02))
    axes[1].legend(fontsize=8)
    fig.savefig(OUT/'02_bearing_balance.png',dpi=160,bbox_inches='tight');plt.close(fig)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=6);args=parser.parse_args()
    start=time.perf_counter();OUT.mkdir(exist_ok=True)
    coarse=schedule(20261028301,12);refine=schedule(20261028302,32,coarse['seeds'])
    used=coarse['seeds']+refine['seeds'];valid=schedule(20261028303,64,used)
    previous=json.loads((HERE/'selected.json').read_text())
    candidates=grid()
    dump('protocol.json',dict(candidate_count=len(candidates),shared_parameters=PARAMS,all_neurones_identical=True,
        fixed_configuration=asdict(BASE),bank=BILATERAL.tolist(),previous_selection=previous,
        axis='Original signed theta. Negative branch -60..-5, positive branch +5..+60. No absolute angle or axis reversal.',
        constraint='On both branches, the least-squares slope of mean R-L versus signed theta must be positive. For selection, also require each mean per-trial slope minus two standard errors > 0. This is a sampling-stability margin, not a claim of independent LFSR streams.',
        scope='This constrains the two fitted lines discussed by the user; it does not assert a positive tangent at every individual 1-degree sample.',
        objective='Same within-hemisphere 5/10-degree ordering score as before, with orientation FIXED at +1. Hard slope feasibility precedes ranking; infeasible candidates cannot be selected.',
        inactive_screen='Zero output in all eight endpoint probes is treated as a flat infeasible response.',
        stages='Full 10836-grid sweep, 12 schedules, 5-degree grid; up to 80 diverse finalists on 32 new schedules, 1-degree grid; local refinement; frozen configuration on 64 new validation schedules.',
        coarse=coarse,refine=refine,validation=valid,selection_seed=20261028304,
        limitations='Ideal 300 Hz binary front end, fixed 22.5 cm spacing and 6 us readout. Functional twin, not RTL or analogue equivalence.'))
    simulate(BASE,0.)
    tasks=[(candidates[i:i+32],coarse) for i in range(0,len(candidates),32)];scored=[]
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        for rows in executor.map(batch,tasks):
            scored.extend(rows)
            print(f'Screened {len(scored)}/{len(candidates)}; feasible {sum(r["feasible"] for r in scored)}; {time.perf_counter()-start:.1f}s',flush=True)
    save_scores('search_scores.csv.gz',scored)
    ranked=sorted(scored,key=rank,reverse=True);shortlist=[];pairs={}
    for row in ranked:
        if row['inactive_probe']:continue
        key=(row['threshold'],row['synaptic_gain'])
        if pairs.get(key,0)>=2:continue
        shortlist.append(row);pairs[key]=pairs.get(key,0)+1
        if len(shortlist)>=80:break
    dense=np.r_[np.arange(-60,-4),np.arange(5,61)].astype(float);cache={};refined=[]
    for i,row in enumerate(shortlist):
        counts,_=evaluate(candidate_config(row),dense,refine,cache)
        result={k:row[k] for k in ['candidate',*PARAMS]};result.update(constrained_score(counts,dense));refined.append(result)
        print(f'Refined {i+1}/{len(shortlist)}; feasible {result["feasible"]}; score {result["score"]:.4f}; slopes {result["negative_slope"]:+.5f}, {result["positive_slope"]:+.5f}; {time.perf_counter()-start:.1f}s',flush=True)
    best=max(refined,key=rank);neighbours=[]
    for key,deltas in [('threshold',[-2,-1,1,2]),('synaptic_gain',[-2,-1,1,2]),
        ('leak_period_ns',[-.23,-.11,.11,.23]),('leak_step',[-1,1]),('leak_prob',[-8192,8192])]:
        for delta in deltas:
            row={k:best[k] for k in PARAMS}
            row[key]=int(round(row[key]*(1+delta))) if key=='leak_period_ns' else row[key]+delta
            if not (1<=row['synaptic_gain']<=row['threshold']<=32767 and 0<=row['leak_prob']<=65535 and row['leak_step']>=1 and row['leak_period_ns']>=1000):continue
            if any(all(row[k]==s[k] for k in PARAMS) for s in refined+neighbours):continue
            neighbours.append(dict(candidate=f'local_{len(neighbours)}',**row))
    for i,row in enumerate(neighbours):
        counts,_=evaluate(candidate_config(row),dense,refine,cache)
        result={**row,**constrained_score(counts,dense)};refined.append(result)
        print(f'Local {i+1}/{len(neighbours)}; feasible {result["feasible"]}; score {result["score"]:.4f}; {time.perf_counter()-start:.1f}s',flush=True)
    refined.sort(key=rank,reverse=True);save_scores('refined_scores.csv.gz',refined)
    selected=refined[0];chosen=candidate_config(selected);feasible=selected['feasible']
    dump('selection.json',dict(chosen=selected,training_constraint_met=feasible,frozen_before_validation=True))
    dump('selected.json' if feasible else 'diagnostic.json',asdict(chosen))
    data={};results={};angles=np.arange(-60,61,dtype=float);cache={}
    from model import Config
    for key,c in [('previous',Config(**previous)),('constrained',chosen)]:
        counts,traffic=evaluate(c,angles,valid,cache);data[key]=counts
        results[key]={**metrics(counts,angles,traffic,orientation=1),**constrained_score(counts,angles)}
        print('Validated '+key+': '+json.dumps(results[key]),flush=True)
    figures(data,angles,results,feasible)
    rows=[]
    for key,a in data.items():
        b=a[:,:,5]-a[:,:,4]
        for i,angle in enumerate(angles):rows.append(dict(profile=key,angle_deg=angle,
            left_mean=float(a[:,i,4].mean()),right_mean=float(a[:,i,5].mean()),
            balance_mean=float(b[:,i].mean()),balance_sd=float(b[:,i].std(ddof=1))))
    with (OUT/'angular_summary.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    dump('summary.json',dict(validation=results,parameters={k:asdict(chosen)[k] for k in PARAMS},
        training_constraint_met=feasible,validation_constraint_met=results['constrained']['feasible'],
        validation_both_fitted_slopes_positive=results['constrained']['both_fitted_slopes_positive'],
        coarse_feasible_count=sum(r['feasible'] for r in scored),refined_feasible_count=sum(r['feasible'] for r in refined),
        elapsed_s=time.perf_counter()-start,validation_trials=64,
        seed_overlap_with_selection=sorted(set(valid['seeds'])&set(used)),
        model_sha256=hashlib.sha256((HERE/'model.py').read_bytes()).hexdigest(),
        optimiser_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    print('COMPLETE',flush=True)


if __name__=='__main__':main()
