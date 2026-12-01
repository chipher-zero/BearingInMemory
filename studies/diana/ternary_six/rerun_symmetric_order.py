"""Rerun the selected noise setups with the pictured physical bank ordering.

No training or parameter changes. Logical neurone identities and LFSR seeds
are retained; the controller's physical row order is actually permuted.
Only summaries and figures are saved, never raw trial arrays.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from model import bank_columns
from noise_twin import CASES,measure_noise
from optimise_multifrequency import fit_slope,score
import optimise_stochastic_noise as study

ROOT=Path(__file__).resolve().parent
PRIOR=ROOT/'stochastic_noise'
OUT=PRIOR/'symmetric_order'
ROW_ORDER=np.array([0,2,3,4,7,6,5,1],dtype=np.int64)
DEST_ORDER=np.array([6,0,1,2,5,4,3,7],dtype=np.int64)
ROW_NAMES=['aL','N1','N2','N3','N6','N5','N4','aR']
DEST_NAMES=['OL','N1','N2','N3','N6','N5','N4','OR']
DEST_NODES=DEST_ORDER+2


def save(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')


def task_eval(task):
    p,w,angles,sch,case=task
    a,t=measure_noise(p,bank_columns(w),angles,sch,[case],
                      row_nodes=ROW_ORDER,dest_nodes=DEST_NODES)
    return case,a[0],t


def evaluate(p,w,angles,sch,cases,workers,label):
    jobs=[(p,w,angles,{k:v[i:i+4] for k,v in sch.items()},case)
          for case in cases for i in range(0,len(sch['seeds']),4)]
    data={case:[] for case in cases};traffic=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,(case,a,t) in enumerate(pool.map(task_eval,jobs)):
            data[case].append(a);traffic.append(t)
            if (i+1)%16==0 or i+1==len(jobs):print(f'{label}: {i+1}/{len(jobs)} batches',flush=True)
    return np.array([np.concatenate(data[case]) for case in cases]),dict(
        max_pending=max(t['max_pending'] for t in traffic),max_wait_us=max(t['max_wait_us'] for t in traffic),
        mean_busy=float(np.mean([t['mean_busy'] for t in traffic])),
        source_events=sum(t['source_events'] for t in traffic),all_serviced=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=6)
    args=parser.parse_args();start=time.perf_counter();OUT.mkdir(exist_ok=True)
    frozen={name:(PRIOR/name).read_bytes() for name in
            ['summary.json','protocol.json','selected_setup.json','selection.json','angular_summary.csv']}
    prior=json.loads(frozen['summary.json']);setup=json.loads(frozen['selected_setup.json'])
    protocol=json.loads(frozen['protocol.json']);canonical=np.asarray(setup['weights'],dtype=np.int8)
    w=canonical[np.ix_(ROW_ORDER,DEST_ORDER)]
    assert np.array_equal(w,w[::-1,::-1])
    assert np.array_equal(w[np.ix_(np.argsort(ROW_ORDER),np.argsort(DEST_ORDER))],canonical)
    layout=dict(rows=ROW_NAMES,destinations=DEST_NAMES,row_logical_nodes=ROW_ORDER.tolist(),
        destination_logical_nodes=DEST_NODES.tolist(),weights=w.tolist(),
        binary_columns=bank_columns(w).tolist(),rotation_180_symmetric=True,
        semantics='Physical bank rows and column pairs reordered; connectivity and neurone parameters unchanged. '
                  'LFSR states stay with logical neurones. Oldest-first arbitration retained; exact ties '
                  'use round robin in the new physical row order, starting at row 0.')
    protocol['physical_layout']=layout
    protocol['rerun']='Matched prior calibration/test waveforms, LFSR seeds and leakage phases; no new optimisation.'
    save('protocol.json',protocol);save('selection.json',json.loads(frozen['selection.json']))
    save('selected_setup.json',{**setup,**layout,'source_summary':'summary.json'})
    angles=np.arange(-90,91,dtype=float);grid=np.arange(-90,91,5,dtype=float)
    data={};results={};traffic={};details={}
    for name,p in [('deterministic',prior['archived_deterministic_parameters']),
                   ('stochastic',prior['stochastic_parameters'])]:
        calibration,_=evaluate(p,w,grid,protocol['calibration'],study.CLEAN,args.workers,name+' calibration')
        k=fit_slope(calibration,grid)
        values,t=evaluate(p,w,angles,protocol['test'],[c[0] for c in CASES],args.workers,name+' test')
        m=score(values,angles,k_fixed=k);m5=score(values[:,:,::5],grid,k_fixed=k)
        m['five_degree_mean_reversals']=m5['mean_curve_reversals'];m['five_degree_feasible']=m5['feasible']
        data[name]=values;results[name]=m;traffic[name]=t
        details[name]=study.extra_metrics(values,angles,k)
        print(name+': '+json.dumps(dict(MAE=m['global_mae_deg'],slope=k,traffic=t)),flush=True)
    comparison={}
    with (PRIOR/'angular_summary.csv').open(newline='') as f:old=list(csv.DictReader(f))
    for name,a in data.items():
        rows=[row for row in old if row['configuration']==name]
        largest=0.;changed=0
        for i,(case,_) in enumerate(CASES):
            by_angle={float(row['angle_deg']):row for row in rows if row['case']==case}
            for j,angle in enumerate(angles):
                previous=by_angle[float(angle)]
                delta=a[i,:,j,-2:].mean(0)-np.array([float(previous['left_mean']),float(previous['right_mean'])])
                largest=max(largest,float(np.abs(delta).max()));changed+=int(np.any(delta!=0))
        comparison[name]=dict(prior_mae_deg=prior['results'][name]['global_mae_deg'],
            rerun_mae_deg=results[name]['global_mae_deg'],prior_slope=prior['results'][name]['slope'],
            rerun_slope=results[name]['slope'],max_output_mean_change_counts=largest,
            changed_case_angle_means=changed,case_angle_points=len(CASES)*len(angles),
            prior_traffic=prior['traffic'][name],rerun_traffic=traffic[name])
    study.OUT=OUT;study.plots(data,angles,results,prior['stochastic_parameters'])
    summary={**prior,'results':results,'traffic':traffic,'details':details,'layout':layout,
        'ordering_comparison':comparison,'parameters_reoptimised':False,'test_schedules_reused':True,
        'canonical_routing_sha256':hashlib.sha256(canonical.tobytes()).hexdigest(),
        'routing_sha256':hashlib.sha256(w.tobytes()).hexdigest(),
        'engine_sha256':hashlib.sha256((ROOT/'model.py').read_bytes()).hexdigest(),
        'noise_source_sha256':hashlib.sha256((ROOT/'noise_twin.py').read_bytes()).hexdigest(),
        'rerun_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'prior_optimisation_elapsed_s':prior['elapsed_s'],'elapsed_s':time.perf_counter()-start}
    save('summary.json',summary)
    with (OUT/'angular_summary.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['configuration','case','angle_deg','left_mean','right_mean',
            'left_sd','right_sd','balance_mean','balance_sd'])
        for name,a in data.items():
            for i,(case,_) in enumerate(CASES):
                for j,angle in enumerate(angles):
                    b=a[i,:,j,-1]-a[i,:,j,-2]
                    writer.writerow([name,case,angle,*a[i,:,j,-2:].mean(0),*a[i,:,j,-2:].std(0,ddof=1),b.mean(),b.std(ddof=1)])
    for name,content in frozen.items():
        if (PRIOR/name).read_bytes()!=content:raise RuntimeError('Prior experiment changed: '+name)
    print('COMPLETE '+json.dumps(comparison),flush=True)


if __name__=='__main__':main()
