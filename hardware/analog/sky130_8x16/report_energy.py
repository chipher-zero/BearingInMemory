#!/usr/bin/env python3
"""Integrate physical electrical ports; produce reproducible paper metrics.

Host Python with numpy/matplotlib. No EDA sources are changed.
"""
from pathlib import Path
import csv
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
EVIDENCE=HERE.parents[2]/'build/sky130_operations/drive16_ref20mV'
OUT=EVIDENCE/'energy'


def load(path):
    with path.open() as f:keys=f.readline().lower().split()
    a=np.loadtxt(path,skiprows=1)
    assert len(keys)==a.shape[1] and np.isfinite(a).all()
    return {k:a[:,i] for i,k in enumerate(keys)}


def integral(t,p,start,end):
    assert t[0]<=start<end<=t[-1]+1e-14
    m=(t>start)&(t<end)
    tt=np.r_[start,t[m],end]
    pp=np.r_[np.interp(start,t,p),p[m],np.interp(end,t,p)]
    return float(np.trapezoid(pp,tt)),float(pp.max())


def cells(x):
    # Exactly the electrical BCELL equation, including its 10 kohm floor.
    # Thermal BHEAT uses an unfloored equation and is not an electrical port.
    answer=[]
    for r in range(8):
        for c in range(16):
            v=x[f'v(xdut.word{r})']-x[f'v(xdut.xarray.xr{r}c{c}.d)']
            length=x[f'v(xdut.xarray.xr{r}c{c}.xmem.lf)']
            z=v/.430
            ratio=np.ones_like(z)
            small=abs(z)<1e-4
            ratio[small]=1-z[small]**2/6+7*z[small]**4/360
            ratio[~small]=z[~small]/np.sinh(z[~small]+1e-30)
            a=6.140e-5*np.exp(-(5-length)/.2751)
            resistance=np.maximum(1e4,.430/a*ratio)
            answer.append(v*v/resistance)
    return np.array(answer).T


def powers(x,meta):
    rail=-3.3*x['i(vdd)']
    analog=np.zeros_like(rail);control=np.zeros_like(rail)
    positive=np.maximum(rail,0);returned=np.maximum(-rail,0)
    for d in meta['drivers']:
        p=-x[d['voltage'].lower()]*x[d['current'].lower()]
        if d['instance'].lower()=='xwldrive':analog+=p
        else:control+=p
        positive+=np.maximum(p,0);returned+=np.maximum(-p,0)
    amp=3.3*sum(x[k.lower()] for k in meta['amp_probes'])
    cell=cells(x)
    load=sum(x[f'v(xdut.xcol{c}.load)']**2/1e4 for c in range(16))
    reference=x['v(xdut.bias)']**2/250e3
    return dict(rail=rail,analog=analog,control=control,net=rail+analog+control,
                supplied=positive,returned=returned,amp=amp,cell=cell.sum(axis=1),
                load=load,reference=reference),cell


def window(x,p,cell,label,start,end,count,selected=None):
    record=dict(operation=label,start_s=start,end_s=end,duration_s=end-start,
                addressed_cells=count)
    for key,trace in p.items():
        energy,peak=integral(x['time'],trace,start,end)
        record[key+'_energy_J']=energy
        record[key+'_average_W']=energy/(end-start)
        record[key+'_peak_W']=peak
    if selected is not None:
        record['selected_reram_energy_J']=integral(x['time'],cell[:,selected].sum(axis=1),start,end)[0]
    record['net_energy_per_addressed_cell_J']=record['net_energy_J']/count if count else None
    assert abs(record['supplied_energy_J']-record['returned_energy_J']-record['net_energy_J'])<1e-15
    return record


def matrix_metrics():
    x=load(EVIDENCE/'programmed_matrix.csv');cp=cells(x).sum(axis=1)
    t=x['time'];rail=-3.3*x['i(vdd)']
    protocol=json.loads((EVIDENCE/'matrix_protocol.json').read_text())
    rows=[]
    for pulse in protocol['pulses']:
        # Protocol: 20 us setup, 100.1 us rising+flat, 20 us recovery.
        start=pulse['start_s']-20e-6;end=pulse['end_s']+20e-6
        rows.append(dict(operation='write' if pulse['forward'] else 'erase',row=pulse['row'],
            addressed_cells=len(pulse['columns']),start_s=start,end_s=end,
            rail_energy_J=integral(t,rail,start,end)[0],reram_energy_J=integral(t,cp,start,end)[0]))
    for read in protocol['reads']:
        start=read['read_start_s']-20e-6;end=read['read_start_s']+80.1e-6
        rows.append(dict(operation='read',phase=read['phase'],row=read['row'],addressed_cells=16,
            start_s=start,end_s=end,rail_energy_J=integral(t,rail,start,end)[0],
            reram_energy_J=integral(t,cp,start,end)[0]))
    total=integral(t,rail,0,protocol['stop_s'])[0]
    assert abs(sum(r['rail_energy_J'] for r in rows)-total)<1e-12
    result=dict(duration_s=protocol['stop_s'],rail_energy_J=total,
        rail_average_W=total/protocol['stop_s'],rail_peak_W=float(rail.max()),
        reram_energy_J=integral(t,cp,0,protocol['stop_s'])[0],
        correct_read_decisions=384,operations=rows,
        boundary='3.3 V rail only: original matrix evidence has no ideal-driver current probes.')
    return result


def plot(x,p,records):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none'})
    fig,axes=plt.subplots(4,1,figsize=(10.6,10),sharex=True,constrained_layout=True)
    t=x['time']*1e6
    axes[0].plot(t,x['v(xdut.bias)'],color='#09677a',label='Filtered analogue drive')
    axes[0].set_ylabel('Filtered drive (V)')
    for key,label,color in [('rail','3.3 V rail','#09677a'),('analog','Ideal analogue output','#b45a21'),
                            ('control','Ideal control outputs','#7d4b92')]:
        axes[1].plot(t,p[key]*1e3,label=label,color=color,lw=1.15)
    axes[1].set_ylabel('Power (mW)');axes[1].legend(ncol=3,fontsize=8)
    # Full-height peak visible above; expanded scale below reveals sustained draw.
    axes[2].plot(t,p['net']*1e3,color='#20332d',label='Net electrical boundary')
    axes[2].plot(t,p['cell']*1e3,color='#b45a21',label='All 128 ReRAM elements')
    axes[2].set_ylim(-.1,9);axes[2].set_ylabel('Power (mW)\nexpanded scale')
    axes[2].legend(ncol=2,fontsize=9)
    for key,label,color in [('rail','Rail','#09677a'),('analog','Analogue port','#b45a21'),('net','Net total','#20332d')]:
        accumulated=np.r_[0,np.cumsum((p[key][1:]+p[key][:-1])/2*np.diff(x['time']))]
        axes[3].plot(t,accumulated*1e6,label=label,color=color)
    axes[3].set_ylabel('Energy (µJ)');axes[3].set_xlabel('Time (µs)');axes[3].legend(ncol=3,fontsize=9)
    for ax in axes:
        ax.grid(alpha=.18);ax.spines[['top','right']].set_visible(False)
    for start,end,label in [(20,70.2,'HRS read'),(90,190.2,'Write'),(210,260.2,'LRS read'),
                             (280,380.2,'Erase'),(400,450.2,'HRS read')]:
        for ax in axes:ax.axvspan(start,end,color='#09677a',alpha=.06)
        axes[0].text((start+end)/2,2.8,label,ha='center',fontsize=9)
    axes[0].set_ylim(-.1,3.1);axes[-1].set_xlim(0,460)
    fig.savefig(OUT/'power_energy_cycle.svg');fig.savefig(OUT/'power_energy_cycle.png',dpi=150)
    plt.close(fig)


def main():
    records=[];fixtures={};checks={}
    cycle=None
    specs=[('array_requested_pulses',[
        ('Read HRS (before write)',20,80,1,[0]),('Write one cell',90,200,1,[0]),
        ('Read LRS',210,270,1,[0]),('Erase one cell',280,390,1,[0]),
        ('Read HRS (after erase)',400,460,1,[0]),('Full single-address sequence',0,460,1,[0])]),
        ('parallel_16column_write',[
        ('Write 16 cells',20,130,16,list(range(16))),('Read 16 LRS cells',140,200,16,list(range(16)))]),
        ('array_50us_read_scan',[
        (f'Read checkerboard row {r}',r*80,(r+1)*80,16,list(range(r*16,r*16+16))) for r in range(8)])]
    for case,windows in specs:
        name=case+'_100ns';meta=json.loads((OUT/(name+'.meta.json')).read_text())
        x=load(OUT/(name+'.csv'));p,cell=powers(x,meta)
        fixtures[case]=meta
        for label,a,b,count,selected in windows:
            record=window(x,p,cell,label,a*1e-6,b*1e-6,count,selected)
            record['fixture']=case;records.append(record)
        if case=='array_requested_pulses':
            cycle=(x,p)
            idle=window(x,p,cell,'Idle: WL=0, R0/C0 selected, FORWARD=1',5e-6,15e-6,0)
            # End-of-read decisions must still match the accepted 0 -> 1 -> 0.
            got=[round(float(np.interp(t,x['time'],x['v(read0)']))) for t in [69e-6,259e-6,449e-6]]
            checks['single_address_readback']=got==[0,1,0]
        elif case=='parallel_16column_write':
            checks['parallel_readback']=all(np.interp(189e-6,x['time'],x[f'v(read{c})'])>.5 for c in range(16))
        else:
            checks['checkerboard_readback']=all(round(float(np.interp(r*80e-6+69e-6,x['time'],x[f'v(read{c})'])))==int((r+c)%2==0) for r in range(8) for c in range(16))
    # Integration/step-size sensitivity on the same full-array single-cell cycle.
    name='array_requested_pulses_50ns'
    meta=json.loads((OUT/(name+'.meta.json')).read_text());fine=load(OUT/(name+'.csv'))
    pp,cc=powers(fine,meta);sensitivity=[]
    for record in records[:6]:
        refined=window(fine,pp,cc,record['operation'],record['start_s'],record['end_s'],record['addressed_cells'])
        sensitivity.append(dict(operation=record['operation'],
            net_energy_relative_change=abs(refined['net_energy_J']/record['net_energy_J']-1),
            reram_energy_relative_change=abs(refined['cell_energy_J']/record['cell_energy_J']-1),
            peak_power_relative_change=abs(refined['net_peak_W']/record['net_peak_W']-1)))
    checks['energy_timestep_change_under_one_percent']=max(s['net_energy_relative_change'] for s in sensitivity)<.01
    assert all(checks.values()),checks
    result=dict(revision='drive16_ref20mV',supply_V=3.3,temperature_K=300,corner='TT',
        simulator='ngspice 46',units='SI: W, J, s',passed=True,checks=checks,
        boundary='Net work from 3.3 V VDD and all 34 ideal EBUF electrical output ports. Excludes numerical filter/state/thermal power, ideal logic with no physical loads, physical driver losses and digital controller.',
        idle=idle,operations=records,step_sensitivity=sensitivity,fixtures=fixtures,
        matrix_rail_only=matrix_metrics())
    (OUT/'energy_results.json').write_text(json.dumps(result,indent=2)+'\n')
    with (OUT/'operation_energy.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    plot(*cycle,records)
    paths=[*OUT.glob('*.spice'),*OUT.glob('*.log'),*OUT.glob('*.csv'),*OUT.glob('*.meta.json'),
           OUT/'energy_results.json',OUT/'power_energy_cycle.svg',OUT/'power_energy_cycle.png',
           Path(__file__),HERE/'measure_energy.py',HERE/'make_pdf_report.py',HERE/'pdk_models.spice',
           EVIDENCE/'model_2cd0341aadddd2e2.spice',EVIDENCE/'programmed_matrix.csv',EVIDENCE/'matrix_protocol.json']
    manifest={str(p.relative_to(HERE.parents[2])):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    (OUT/'energy_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'checks':checks,'idle_mW':idle['net_average_W']*1e3,
        'operation_net_nJ':{r['operation']:r['net_energy_J']*1e9 for r in records[:8]},
        'step_sensitivity':sensitivity},indent=2))


if __name__=='__main__':main()
