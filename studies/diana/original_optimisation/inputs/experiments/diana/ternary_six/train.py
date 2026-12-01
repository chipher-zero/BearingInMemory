"""Train a fixed ternary 8x8 connection map, then compare fixed neuron profiles.

Array rows: aL,aR,IL1,IL2,IL3,IR1,IR2,IR3. Destinations: six hidden + OL,OR.
Evolution first ties mirrored connections; an untied local stage can change any
of the 64 routes. No neuronal parameter is trained. Angular-error evaluation
uses only the two output spike counts and held-schedule Gaussian templates.
"""
from __future__ import annotations
import argparse,csv,gzip,hashlib,json,os,tempfile,time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict,replace
from pathlib import Path
import numpy as np
_mpl=tempfile.TemporaryDirectory(prefix='edf-ternary-mpl-')
os.environ.setdefault('MPLCONFIGDIR',_mpl.name)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import Config,simulate,stimulus,original_map,bank_columns
from decoder import cross_validated,decode,errors

ROOT=Path(__file__).resolve().parent
BASE=Config()
RP=np.array([1,0,5,6,7,2,3,4]);CP=np.array([3,4,5,0,1,2,7,6])
ROWS=['aL','aR','N1','N2','N3','N4','N5','N6']
DEST=['N1','N2','N3','N4','N5','N6','OL','OR']
ORBITS=[];seen=set()
for r in range(8):
    for c in range(8):
        if (r,c) in seen:continue
        pair=((r,c),(int(RP[r]),int(CP[c])))
        ORBITS.append(pair);seen.update(pair)


def unpack(genes):
    w=np.zeros((8,8),dtype=np.int8)
    for value,pair in zip(genes,ORBITS):
        for r,c in pair:w[r,c]=value
    return w


def pack(w):
    if not np.array_equal(w,w[RP][:,CP]):raise ValueError('Map is not mirror tied')
    return tuple(int(w[pair[0]]) for pair in ORBITS)


def dump(name,value):
    (ROOT/name).write_text(json.dumps(value,indent=2,allow_nan=False,
        default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist())+'\n')


def csv_save(name,rows,compressed=False):
    opener=gzip.open if compressed else open
    with opener(ROOT/name,'wt',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def schedules(seed,n,excluded=()):
    rng=np.random.default_rng(seed)
    possible=np.array(sorted(set(range(1,65536))-set(excluded)))
    return dict(seeds=rng.choice(possible,n,replace=False).tolist(),
        onsets_ns=rng.integers(0,3_333_333,n).tolist(),leak_fractions=rng.random(n).tolist())


def measurements(w,angles,sch,profile='6/6/6',cache=None):
    if cache is None:cache={}
    counts=np.zeros((len(sch['seeds']),len(angles),2),dtype=np.int64)
    activity=np.zeros(w.shape[0]+2,dtype=np.int64)
    pending=0;wait=0.;busy=0.;sources=0
    for i,seed in enumerate(sch['seeds']):
        c=replace(BASE,profile=profile,seed=seed,initial_phase_ns=sch['onsets_ns'][i],
            leak_phase_ns=int(sch['leak_fractions'][i]*BASE.leak_period_ns))
        for j,angle in enumerate(angles):
            key=(i,float(angle))
            if key not in cache:cache[key]=stimulus(c,float(angle))
            r=simulate(c,w,float(angle),events=cache[key])
            counts[i,j]=r['counts'][-2:];activity+=r['counts']
            pending=max(pending,r['max_pending']);wait=max(wait,r['max_wait_us'])
            busy+=r['utilisation'];sources+=int(r['source_events'].sum())
    return counts,dict(max_pending=pending,max_wait_us=wait,mean_busy=busy/(counts.shape[0]*counts.shape[1]),
        source_events=sources,all_serviced=True,mean_node_hz=(activity/(counts.shape[0]*counts.shape[1]*.2)).tolist())


_SCH=None;_ANGLES=None;_CACHE=None

def init_worker(sch,angles):
    global _SCH,_ANGLES,_CACHE
    _SCH=sch;_ANGLES=np.asarray(angles);_CACHE={}


def worker(w):
    try:
        profiles=[];extra={};traffic=[]
        for profile,short in [('6/6/6','666'),('6/3/1','631')]:
            counts,t=measurements(np.asarray(w,dtype=np.int8),_ANGLES,_SCH,profile=profile,cache=_CACHE)
            r=cross_validated(counts,_ANGLES);profiles.append(r);traffic.append(t)
            extra.update({'loss_'+short:r['loss'],'mae_'+short:r['global_mae_deg'],
                'within_'+short:r['within_side_mae_deg']})
        result={k:float(np.mean([r[k] for r in profiles])) for k in profiles[0]}
        return {**result,'invalid':False,'connections':int(np.count_nonzero(w)),
            'max_pending':max(t['max_pending'] for t in traffic),
            'mean_busy':float(np.mean([t['mean_busy'] for t in traffic])),**extra}
    except ValueError:
        return dict(loss=1000.,global_mae_deg=1000.,within_side_mae_deg=1000.,
            p90_absolute_error_deg=1000.,within_5deg_fraction=0.,correct_side_fraction=0.,
            negative_global_mae_deg=1000.,negative_within_side_mae_deg=1000.,
            positive_global_mae_deg=1000.,positive_within_side_mae_deg=1000.,
            invalid=True,connections=int(np.count_nonzero(w)),max_pending=-1,mean_busy=1.,
            loss_666=1000.,loss_631=1000.,mae_666=1000.,mae_631=1000.,within_666=1000.,within_631=1000.)


def initial_maps(rng,population):
    out=[original_map(6)]
    w=np.zeros((8,8),dtype=np.int8);w[:2,-2:]=1;out.append(w)
    for direct in [False,True]:
        for mode in ['contra','both','own']:
            w=np.zeros((8,8),dtype=np.int8)
            w[0,:3]=1;w[1,3:6]=1
            if direct:w[:2,-2:]=1
            for k in range(3):
                w[2+k,7]=-1;w[5+k,6]=-1
                if mode=='both':w[2+k,6]=1;w[5+k,7]=1
                if mode=='own':w[2+k,7]=0;w[5+k,6]=0;w[2+k,6]=1;w[5+k,7]=1
            out.append(w)
    for direct in [False,True]:
        w=np.zeros((8,8),dtype=np.int8);w[0,0]=1;w[1,3]=1
        w[2,1]=1;w[3,2]=1;w[5,4]=1;w[6,5]=1
        w[4,6]=1;w[7,7]=1
        if direct:w[:2,-2:]=1
        out.append(w)
    # Seed active recurrent circuits: sparse random T=6 networks often leave
    # most hidden neurones silent and provide little signal for edge mutation.
    for cross in [0,1,2,3]:
        for internal in ['no_self','no_partner','block','ring','balanced']:
            for output in ['opponent','inhibit','excite']:
                w=np.zeros((8,8),dtype=np.int8)
                w[0,:3]=1;w[0,3:3+cross]=1
                w[1]=w[0,CP]
                for j in range(6):
                    if internal=='no_self':
                        w[j+2,:6]=1;w[j+2,j]=0
                    elif internal=='no_partner':
                        w[j+2,:6]=1;w[j+2,CP[j]]=0
                    elif internal=='block':w[j+2,(j//3)*3:(j//3)*3+3]=1
                    elif internal=='balanced':
                        w[j+2,:6]=1;w[j+2,j]=0
                        w[j+2,CP[j]]=-1
                        w[j+2,(j//3)*3+(j+1)%3]=-1
                    else:
                        w[j+2,j]=1;w[j+2,CP[j]]=1
                        w[j+2,(j//3)*3+(j+1)%3]=1
                    own=6 if j<3 else 7;opposite=13-own
                    if output!='inhibit':w[j+2,own]=1
                    if output!='excite':w[j+2,opposite]=-1
                if output=='inhibit':w[:2,-2:]=1
                else:w[0,6]=1;w[1,7]=1
                out.append(w)
    result=[pack(w) for w in out]
    while len(result)<population:
        p=float(rng.uniform(.15,.5))
        gene=tuple(rng.choice([-1,0,1],len(ORBITS),p=[.2,1-p-.2,p]).tolist())
        if gene not in result:result.append(gene)
    return result[:population]


def mutate(parent,rng,untied=False):
    a=np.array(parent,dtype=np.int8).copy()
    count=min(len(a),1+int(rng.geometric(.42))-1)
    if rng.random()<.08:count=min(len(a),int(rng.integers(8,17)))
    for k in rng.choice(len(a),count,replace=False):
        choices=[v for v in [-1,0,1] if v!=a[k]];a[k]=rng.choice(choices)
    return tuple(int(x) for x in a)


def unique_diverse(records,limit,distance=3):
    chosen=[]
    for key,record in sorted(records.items(),key=lambda item:(item[1]['loss'],item[1]['connections'])):
        if record['invalid']:continue
        if all(sum(a!=b for a,b in zip(key,k))>=distance for k in chosen):chosen.append(key)
        if len(chosen)>=limit:break
    return chosen


def plots(cases,angles):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    fig,axes=plt.subplots(1,2,figsize=(12,4.7),sharex=True,layout='constrained')
    for ax,profile in zip(axes,['6/3/1','6/6/6']):
        if cases['trained_'+profile].get('unstable'):
            ax.text(.5,.5,'Frozen map did not drain\nunder '+profile,ha='center',va='center',transform=ax.transAxes)
            ax.set(title='Thresholds '+profile,xlabel='Signed source angle (degrees)',ylabel='Output spikes / 200 ms')
            continue
        learned=cases['trained_'+profile]['test_counts'];control=cases['control_'+profile]['test_counts']
        for node,name,color in [(0,'Left','#d45e24'),(1,'Right','#1478ad')]:
            mean=learned[:,:,node].mean(0);sd=learned[:,:,node].std(0,ddof=1)
            ax.plot(angles,mean,color=color,label=name+', trained six interneurones')
            ax.fill_between(angles,mean-sd,mean+sd,color=color,alpha=.12)
            ax.plot(angles,control[:,:,node].mean(0),color=color,ls='--',alpha=.6,label=name+', original two interneurones')
        ax.set(title='Thresholds '+profile,xlabel='Signed source angle (degrees)',ylabel='Output spikes / 200 ms')
        ax.legend(fontsize=7)
    fig.suptitle('One frozen ternary map; six interneurones, two output neurones\n6 us serial readout; 64 fresh schedules; shading +/-1 trial SD')
    fig.savefig(ROOT/'01_output_counts.png',dpi=150,bbox_inches='tight');plt.close(fig)
    fig,axes=plt.subplots(2,1,figsize=(9,7),sharex=True,layout='constrained')
    valid=np.abs(angles)>=5;x=angles[valid]
    for profile,color in [('6/3/1','#d45e24'),('6/6/6','#1478ad')]:
        for source,ls in [('trained','-'),('control','--')]:
            case=cases[source+'_'+profile]
            if case.get('unstable'):continue
            pred=case['predictions']
            label=('Trained six' if source=='trained' else 'Original two')+'; '+profile
            for mask in [x<0,x>0]:
                axes[0].plot(x[mask],pred[:,mask].mean(0),color=color,ls=ls,label=label if np.all(x[mask]<0) else None)
                axes[1].plot(x[mask],np.abs(pred[:,mask]-x[mask]).mean(0),color=color,ls=ls)
    axes[0].plot([-60,60],[-60,60],color='#555',ls=':',lw=1,label='Ideal estimate')
    axes[0].set(ylabel='Mean decoded bearing (degrees)',title='Bearing decoded from the two spike counts only\nDecoder calibrated separately for each case, before testing')
    axes[0].legend(fontsize=8,ncol=2)
    axes[1].set(ylabel='Mean absolute bearing error (degrees)',xlabel='True source angle (degrees)')
    for ax in axes:ax.axvspan(-5,5,color='#777',alpha=.1)
    fig.savefig(ROOT/'02_bearing_estimation.png',dpi=150,bbox_inches='tight');plt.close(fig)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=6)
    parser.add_argument('--generations',type=int,default=150);parser.add_argument('--population',type=int,default=192)
    args=parser.parse_args();start=time.perf_counter();rng=np.random.default_rng(20261028600)
    train=schedules(20261028601,8);dev=schedules(20261028602,24,train['seeds'])
    used=train['seeds']+dev['seeds'];cal=schedules(20261028603,32,used)
    test=schedules(20261028604,64,used+cal['seeds'])
    coarse=np.array([-60,-50,-40,-30,-20,-10,-5,5,10,20,30,40,50,60],dtype=float)
    dense=np.r_[np.arange(-60,-4,5),np.arange(5,61,5)].astype(float)
    dump('protocol.json',dict(fixed_config=asdict(BASE),threshold_profiles=['6/3/1','6/6/6'],
        training_profiles=['6/6/6','6/3/1'],profile_weighting='equal',train=train,development=dev,calibration=cal,test=test,
        train_angles=coarse.tolist(),selection_angles=dense.tolist(),test_angles='-60..60 by 1 degree; metrics exclude |theta|<5',
        loss='Average over both fixed profiles of (0.5 global signed-bearing MAE + 0.5 within-hemisphere MAE), in degrees. Any profile that overflows or fails to drain rejects the map. Decoder uses two output counts with held-schedule template calibration. No slope constraint or orientation assumption.',
        decoder='Gaussian-template posterior mean with pooled residual covariance + 0.25 count^2 diagonal regularisation. Conditional MAE is an oracle-side diagnostic/training term; global prediction never receives side.',
        routing='All 64 source-destination connections can be -1,0,+1. Start with 32 mirrored genes, then allow untied mutations of all 64 routes. Hidden recurrence/self routes allowed; outputs do not feed the array.',
        bank_shape=[8,16],rows=ROWS,destinations=DEST,rail_order=['Exc','Inh'],
        evolution=dict(seed=20261028600,generations=args.generations,population=args.population),
        pilot='Two preliminary searches targeted only 6/6/6: the sparse-seeded pilot left hidden nodes inactive; an active-feedback search made a map that overflowed at 6/3/1. Their generated outputs were deleted. Final training evaluates both fixed profiles, with fresh schedules and no fixed excitatory/inhibitory neurone types.',
        stability='Queue overflow, non-draining activity or >50000 row services in a trial reject a map. Every captured spike must be delivered. Leakage continues during drain.',
        comparison='Freeze one learned map before test. Reuse it for both profiles. Test original ISCAS two-hidden map and its six-hidden embedding (four unused) under both profiles; the embedding matches learned-map node IDs/LFSR states. Every case gets its own decoder fitted on the same 32 calibration schedules.',
        limits='Fixed ideal 300 Hz encoding, 22.5 cm spacing, 200 ms count windows, 6 us readout. Different LFSR states share a recurrence. Not microphone capture, physical crossbar or RTL validation. Bounded stochastic search, not proof of global optimum.'))
    simulate(BASE,original_map(6),0.)
    records={};history=[];population=initial_maps(rng,args.population)
    with ProcessPoolExecutor(max_workers=args.workers,initializer=init_worker,initargs=(train,coarse)) as pool:
        for generation in range(args.generations):
            missing=list(dict.fromkeys(k for k in population if k not in records))
            for key,result in zip(missing,pool.map(worker,[unpack(k) for k in missing])):records[key]=result
            elite=unique_diverse(records,24,2)
            best=min(records,key=lambda k:(records[k]['loss'],records[k]['connections']))
            result=records[best]
            history.append(dict(generation=generation,evaluated=len(records),best_loss=result['loss'],
                best_global_mae=result['global_mae_deg'],best_within_mae=result['within_side_mae_deg'],
                invalid=sum(r['invalid'] for r in records.values()),elapsed_s=time.perf_counter()-start))
            print('GEN '+json.dumps(history[-1]),flush=True)
            next_population=elite[:8]
            while len(next_population)<args.population:
                if rng.random()<.10:
                    key=tuple(rng.choice([-1,0,1],32,p=[.2,.5,.3]).tolist())
                else:
                    parent=elite[int(rng.integers(len(elite)))]
                    if rng.random()<.25:
                        other=elite[int(rng.integers(len(elite)))];mask=rng.random(32)<.5
                        parent=tuple(a if flag else b for a,b,flag in zip(parent,other,mask))
                    key=mutate(parent,rng)
                if key not in next_population:next_population.append(key)
            population=next_population
    csv_save('training_history.csv',history)
    csv_save('training_scores.csv.gz',[dict(genes=''.join('+' if x==1 else '-' if x==-1 else '0' for x in key),**r) for key,r in records.items()],True)
    finalists=unique_diverse(records,48,3)
    original=pack(original_map(6))
    if original not in finalists:finalists.append(original)
    dev_records={}
    with ProcessPoolExecutor(max_workers=args.workers,initializer=init_worker,initargs=(dev,dense)) as pool:
        for key,result in zip(finalists,pool.map(worker,[unpack(k) for k in finalists])):
            full=tuple(int(x) for x in unpack(key).ravel());dev_records[full]=result
    print('DEV best '+json.dumps(min(dev_records.values(),key=lambda r:r['loss'])),flush=True)
    # Untie the mirror constraints for a bounded full-matrix local search.
    for generation in range(6):
        parents=unique_diverse(dev_records,8,3);candidates=[]
        while len(candidates)<64:
            parent=parents[int(rng.integers(len(parents)))];key=mutate(parent,rng,untied=True)
            if key not in dev_records and key not in candidates:candidates.append(key)
        with ProcessPoolExecutor(max_workers=args.workers,initializer=init_worker,initargs=(dev,dense)) as pool:
            for key,result in zip(candidates,pool.map(worker,[np.asarray(k,dtype=np.int8).reshape(8,8) for k in candidates])):
                dev_records[key]=result
        print(f'UNTIED {generation+1}/6; best loss '+str(min(r['loss'] for r in dev_records.values())),flush=True)
    best=min(dev_records,key=lambda k:(dev_records[k]['loss'],dev_records[k]['connections']))
    w=np.asarray(best,dtype=np.int8).reshape(8,8);bank=bank_columns(w)
    dump('selected_map.json',dict(weights=w.tolist(),binary_columns=bank.tolist(),rows=ROWS,destinations=DEST,
        selected_on_development=dev_records[best],frozen_before_test=True,mirror_symmetric=bool(np.array_equal(w,w[RP][:,CP]))))
    csv_save('development_scores.csv.gz',[dict(weights=''.join('+' if x==1 else '-' if x==-1 else '0' for x in key),**r) for key,r in dev_records.items()],True)
    np.savetxt(ROOT/'memory_columns.csv',bank,fmt='%d',delimiter=',',header=','.join(d+'_'+rail for d in DEST for rail in ['E','I']),comments='')
    text='Rows: '+', '.join(ROWS)+'\nDestinations: '+', '.join(DEST)+'\nEach pair is Exc,Inh: 10 excitation; 01 inhibition; 00 disconnected.\n\n'
    for name,row in zip(ROWS,bank):text+=f'{name:4s}  '+' '.join(f'{row[2*j]}{row[2*j+1]}' for j in range(8))+'\n'
    (ROOT/'memory_map.txt').write_text(text)
    test_angles=np.arange(-60,61,dtype=float);valid=np.abs(test_angles)>=5
    cases={};summary={};angular=[];trials=[];trial_error={};cachecal={};cachetest={}
    for label,weight in [('control',original_map(2)),('padded',original_map(6)),('trained',w)]:
        for profile in ['6/3/1','6/6/6']:
            name=label+'_'+profile
            try:
                calibration,_=measurements(weight,dense,cal,profile,cachecal)
                observations,traffic=measurements(weight,test_angles,test,profile,cachetest)
            except ValueError as error:
                summary[name]=dict(status='unstable',reason=str(error),profile=profile,
                    interneurones=int(weight.shape[0]-2),map_sha256=hashlib.sha256(weight.tobytes()).hexdigest())
                cases[name]=dict(unstable=True)
                print('TEST '+name+' '+json.dumps(summary[name]),flush=True)
                continue
            predicted,conditional=decode(calibration,dense,observations[:,valid],test_angles[valid])
            result={**errors(predicted,conditional,test_angles[valid]),**traffic,'status':'completed',
                'interneurones':int(weight.shape[0]-2),'profile':profile,
                'map_sha256':hashlib.sha256(weight.tobytes()).hexdigest()}
            summary[name]=result;cases[name]=dict(test_counts=observations,predictions=predicted)
            per_trial=np.abs(predicted-test_angles[valid]).mean(axis=1)
            trial_error[name]=per_trial
            for i,error in enumerate(per_trial):
                trials.append(dict(case=name,trial=i,seed=test['seeds'][i],global_mae_deg=float(error),
                    within_side_mae_deg=float(np.abs(conditional[i]-test_angles[valid]).mean())))
            print('TEST '+name+' '+json.dumps(result),flush=True)
            for j,angle in enumerate(test_angles):
                angular.append(dict(case=name,angle_deg=angle,left_mean=float(observations[:,j,0].mean()),
                    right_mean=float(observations[:,j,1].mean()),left_sd=float(observations[:,j,0].std(ddof=1)),right_sd=float(observations[:,j,1].std(ddof=1))))
    plots(cases,test_angles)
    csv_save('angular_summary.csv',angular)
    csv_save('trial_errors.csv',trials)
    comparisons={};bootstrap=np.random.default_rng(20261028605)
    for profile in ['6/3/1','6/6/6']:
        if 'trained_'+profile not in trial_error:continue
        for reference in ['control','padded']:
            delta=trial_error['trained_'+profile]-trial_error[reference+'_'+profile]
            samples=delta[bootstrap.integers(0,len(delta),size=(5000,len(delta)))].mean(axis=1)
            comparisons[reference+'_'+profile]=dict(mean_trained_minus_reference_mae_deg=float(delta.mean()),
                schedule_bootstrap_95_interval=np.quantile(samples,[.025,.975]).tolist())
    dump('summary.json',dict(cases=summary,selected_connections=int(np.count_nonzero(w)),
        symmetric_candidates=len(records),development_candidates=len(dev_records),
        elapsed_s=time.perf_counter()-start,frozen_before_test=True,paired_comparisons=comparisons,
        calibration_seed_overlap_with_test=sorted(set(cal['seeds'])&set(test['seeds'])),
        selection_seed_overlap_with_test=sorted(set(used)&set(test['seeds'])),
        source_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['model.py','decoder.py','train.py']}))
    print('COMPLETE',flush=True)


if __name__=='__main__':main()
