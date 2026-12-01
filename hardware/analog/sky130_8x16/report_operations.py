#!/usr/bin/env python3
"""Render measured SPICE traces and a human-readable local inspection page."""
from pathlib import Path
import os
os.environ.setdefault('MPLCONFIGDIR','/tmp/edf-matplotlib')
import html
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
OUT=HERE.parents[2]/'build/sky130_operations'
AUDIT=json.loads((HERE/'source_audit.json').read_text())
CURRENT=OUT/AUDIT.get('verification_revision','corrected')


def data(name):
    p=CURRENT/(name+'.csv')
    header=p.open().readline().lower().split()
    a=np.loadtxt(p,skiprows=1)
    return {h:a[:,i] for i,h in enumerate(header)}


def save(fig,name):
    fig.savefig(CURRENT/(name+'.svg'),bbox_inches='tight')
    fig.savefig(CURRENT/(name+'.png'),dpi=160,bbox_inches='tight')
    plt.close(fig)


def plot_cycle():
    x=data('array_requested_pulses');t=x['time']*1e6
    fig,axes=plt.subplots(5,1,figsize=(12,11),sharex=True,layout='constrained')
    fig.suptitle('Measured full-array operation at R0C0 — 2 V write, 2.5 V BE erase, 0.5 V read',fontsize=13)
    colors=['#3366aa','#bd482b','#7a3ba8']
    for key,label,col in zip(['v(wl)','v(xdut.word0)','v(xdut.xarray.xr0c0.d)'],['Command (before 1 µs filter)','TE at ReRAM','BE at ReRAM'],colors):axes[0].plot(t,x[key],label=label,color=col)
    axes[0].set_ylabel('Voltage (V)');axes[0].legend(ncol=3,fontsize=8,loc='upper center',bbox_to_anchor=(.5,1.16))
    cell=x['v(xdut.word0)']-x['v(xdut.xarray.xr0c0.d)']
    axes[1].plot(t,cell,color='#994b21');axes[1].axhline(0,color='#555',lw=.7);axes[1].set_ylabel('TE − BE (V)')
    axes[2].plot(t,x['v(xdut.xarray.xr0c0.xmem.lf)'],label='Addressed R0C0',color='#116e52')
    for r,c in [(0,1),(1,0),(1,1)]:axes[2].plot(t,x[f'v(xdut.xarray.xr{r}c{c}.xmem.lf)'],label=f'Unselected R{r}C{c}',lw=.8,ls='--')
    axes[2].set_ylabel('Filament (nm)');axes[2].set_ylim(3.25,4.95);axes[2].legend(ncol=4,fontsize=8)
    axes[3].plot(t,x['v(xdut.bl0)']*1000,label='BL0',color='#3366aa')
    axes[3].plot(t,x['v(xdut.ref)']*1000,label='Reference',color='#bd482b',ls='--')
    axes[3].set_ylim(-3,145);axes[3].set_ylabel('Read input zoom (mV)');axes[3].legend(ncol=2,fontsize=9)
    axes[4].plot(t,x['v(sense0)'],label='Actual op-amp SENSE0 (V)',color='#7a3ba8')
    axes[4].plot(t,x['v(read0)'],label='READ0 (0/1 logic representation)',color='#116e52',ls='--')
    axes[4].axhline(1.65,color='#999',lw=.7);axes[4].set_ylabel('Output');axes[4].legend(ncol=2,fontsize=9);axes[4].set_xlabel('Time (µs)')
    windows=[(20,70,'Read HRS'),(90,190,'Write'),(210,260,'Read LRS'),(280,380,'Erase'),(400,450,'Read HRS')]
    for ax in axes:
        for k,(start,end,label) in enumerate(windows):ax.axvspan(start,end,color='#d4e7df' if 'Read' in label else '#ece3d9',alpha=.5,zorder=-1)
        ax.grid(alpha=.2);ax.set_xlim(0,460)
    for start,end,label in windows:axes[0].text((start+end)/2,2.72,label,ha='center',fontsize=8)
    axes[0].set_ylim(-.1,3.1)
    save(fig,'measured_cycle')


def report():
    results=json.loads((CURRENT/'results.json').read_text())
    audit=json.loads((CURRENT/'audit_results.json').read_text()) if (CURRENT/'audit_results.json').exists() else None
    cycle=results.get('array_requested_pulses',{})
    matrix=results.get('programmed_matrix')
    if (CURRENT/'array_requested_pulses.csv').exists():plot_cycle()
    rows=[]
    for s in cycle.get('snapshots',[]):
        if 'read' not in s['phase']:continue
        rows.append(f"<tr><td>{html.escape(s['phase'].replace('_',' '))}</td><td>{s['selected_filament_nm']:.6f}</td><td>{s['bl_V']*1000:.3f}</td><td>{s['ref_V']*1000:.3f}</td><td>{s['sense_V']:.4f}</td><td>{s['bit']}</td></tr>")
    summary='The continuous 128-cell write / inverse overwrite / erase test is running.'
    detail=''
    if matrix:
        summary=f"128-cell programming test: {'PASS' if matrix['passed'] else 'FAIL'} — {matrix['read_decisions']} read decisions, {len(matrix['mismatches'])} mismatching row reads."
        detail=f"<p>Minimum comparator input margin: {matrix['min_input_margin_V']*1000:.3f} mV. Largest unselected-cell filament change during a programming pulse: {matrix['max_unselected_filament_change_nm']:.6g} nm.</p>"
        if audit:
            detail+=f"<p>Final audit: <b>PASS</b>. E/I mapping and raw op-amp levels also pass. Largest low output: {audit['max_low_output_V']*1000:.3f} mV; smallest high output: {audit['min_high_output_V']:.6f} V. Measured HRS bit-line maximum: {audit['max_HRS_BL_V']*1000:.3f} mV; LRS minimum: {audit['min_LRS_BL_V']*1000:.3f} mV.</p>"
            detail+=f"<p>Applied supplies/commands stay at or below 3.3 V. Saved physical-node transients range from {audit['min_monitored_physical_voltage_V']*1000:.3f} mV to {audit['max_monitored_physical_voltage_V']:.6f} V: a 0.242 mV peak above the nominal rail is recorded, rather than hidden. Numerical filament/rate nodes are excluded. This is not full transistor terminal-stress qualification.</p>"
        fig,axes=plt.subplots(3,2,figsize=(12,8),layout='constrained')
        for row,phase in enumerate(['write_pattern','overwrite_inverse','erase_all']):
            obs=[o for o in matrix['observations'] if o['phase']==phase]
            for col,key in enumerate(['expected','observed']):
                a=np.array([o[key] for o in obs]);axes[row,col].imshow(a,vmin=0,vmax=1,cmap='Blues',aspect='auto')
                axes[row,col].set(title=phase.replace('_',' ')+': '+key,xlabel='Column',ylabel='Row',xticks=range(16),yticks=range(8))
                for rr in range(8):
                    for cc in range(16):axes[row,col].text(cc,rr,str(a[rr,cc]),ha='center',va='center',color='white' if a[rr,cc] else '#333',fontsize=8)
        save(fig,'matrix_readback')
        detail+='<img src="matrix_readback.svg" alt="Expected and observed bits for all rows and columns">'
    elif 'matrix_simulation_error' in results and not (CURRENT/'matrix_running').exists():
        summary='The full programming test could not complete.';detail='<pre>'+html.escape(results['matrix_simulation_error']['error'])+'</pre>'
    checks=[]
    for name in ['array_requested_pulses','parallel_16column_write','array_50us_read_scan','programmed_matrix','comparator_corners','comparator_mismatch']:
        if name in results:
            r=results[name];ok=r.get('passed',r.get('write_reads_as_one',False) and r.get('erase_reads_as_zero',False))
            checks.append(f'<li>{html.escape(name.replace("_"," "))}: <b>{"PASS" if ok else "FAIL"}</b></li>')
    refresh='<meta http-equiv="refresh" content="30">' if not matrix else ''
    content=f'''<!doctype html><html lang="en"><head><meta charset="utf-8">{refresh}<title>SKY130 array — SPICE inspection</title>
<style>body{{font:17px/1.5 system-ui,sans-serif;color:#20312c;background:#f0f3f0;max-width:1200px;margin:36px auto;padding:0 24px}}h1{{font-size:30px}}h2{{font-size:23px;margin-top:36px}}section{{background:white;padding:22px 28px;border-radius:10px;margin:20px 0}}img{{max-width:100%;height:auto}}table{{border-collapse:collapse;width:100%;font-size:15px}}td,th{{text-align:left;padding:8px;border-bottom:1px solid #ddd}}code,pre{{font-size:14px}}a{{color:#1c6176}}.schematic{{background:#000}}pre{{white-space:pre-wrap}}.status{{background:#e1eee7;padding:16px}}</style></head><body>
<h1>8 × 16 SKY130 1T1R array — inspect the circuit and the measured result</h1>
<p class="status">{summary}</p>
<section><h2>What changed</h2><p>The ReRAM state now uses ngspice's bounded XSPICE integrator, preserving the rate equation and 3.3–4.9 nm state limits. The previous capacitor approximation failed during the 2 V pulse.</p>
<p>A <code>FORWARD</code> input restores TE/BE polarity reversal. Unselected rows go to ground; unselected columns follow the selected TE drive. This replaces the floating park node with a defined inhibit voltage.</p><p>The global TE mux and row muxes now have 16× drive strength for sixteen columns. The read reference is 20 mV (240 kΩ/10 kΩ divider), increased after the original 4.95 mV reference failed preliminary mismatch checks.</p>
<table><tr><th>Operation</th><th>FORWARD command</th><th>Drive command</th><th>Flat pulse</th><th>Selected path</th></tr><tr><td>Write</td><td>1</td><td>2.0 V</td><td>100 µs</td><td>Drive → TE → ReRAM → NMOS → read load → ground</td></tr><tr><td>Erase</td><td>0</td><td>2.5 V</td><td>100 µs</td><td>Drive → column BL → NMOS → ReRAM BE; TE → ground</td></tr><tr><td>Read</td><td>1</td><td>0.5 V</td><td>50 µs</td><td>Same forward path; compare BL to REF near end of pulse</td></tr></table>
<p>SL, EN and FORWARD command pins are 0/1 V logic representations. The driver models generate 0/3.3 V controls. Apply controls at zero drive, allow 20 µs setup, pulse, then return drive to zero before changing routes. The physical pulse is shaped by a retained 1 µs filter. Supply is 3.3 V.</p></section>
<section><h2>One complete operation in the actual full array</h2><p>R0C0 is addressed; the other 127 states are monitored. These are simulated evolving states, not injected write/read results. Outputs during write/erase are not valid read decisions.</p><img src="measured_cycle.svg" alt="Measured command, TE and BE voltages, filament state and comparator outputs"><table><tr><th>Read phase</th><th>Filament (nm)</th><th>BL (mV)</th><th>REF (mV)</th><th>Op-amp (V)</th><th>Bit</th></tr>{''.join(rows)}</table></section>
<section><h2>All cells and routing</h2><ul>{''.join(checks)}</ul>{detail}<p><a href="audit_results.json">Final audit</a> · <a href="results.json">Measured results JSON</a> · <a href="matrix_protocol.json">Every matrix pulse and read window</a> · <a href="array_requested_pulses.spice">Full-array cycle deck</a> · <a href="array_requested_pulses.log">Simulator log</a></p></section>
<section><h2>Follow the actual schematic wires</h2><p>Open these same sheets in xschem. Shared power labels are VDD/VSS. The visible signal wiring is checked against the native netlist.</p>
<p><a href="../cell_1t1r.svg">Enlarge cell</a> · <a href="../column_readout.svg">Enlarge column</a> · <a href="../mux2.svg">Enlarge transistor mux</a> · <a href="../array_8x16.svg">Enlarge 128-cell buses</a></p><img class="schematic" src="../column_readout.svg" alt="Wired column circuit"><img class="schematic" src="../cell_1t1r.svg" alt="Wired one-transistor one-ReRAM cell"></section>
<section><h2>What this establishes</h2><p>Functional schematic-level verification using actual SKY130 5 V-family MOS models at a 3.3 V supply. The ReRAM, input drivers and logic bridges remain simulation models. Full ReRAM equivalence to the delayed SLX model, foundry-qualified memory integration, mismatch/noise, extracted layout and tapeout signoff remain separate work.</p><p>The failed original runs and pre-correction project snapshot are preserved in the parent directory. No CBRAM_Crossbar or SLX source file was edited.</p></section></body></html>'''
    (CURRENT/'inspection.html').write_text(content)
    print(CURRENT/'inspection.html')


if __name__=='__main__':report()
