#!/usr/bin/env python3
"""Audit completed operation evidence without rerunning the simulator."""
from pathlib import Path
import hashlib
import json
import re
import sys
import numpy as np
import check_netlist

HERE=Path(__file__).resolve().parent
SOURCE=json.loads((HERE/'source_audit.json').read_text())
OUT=HERE.parents[2]/'build/sky130_operations'/SOURCE['verification_revision']


def graph(text):
    blocks=re.findall(r'^\.subckt\b.*?^\.ends[^\n]*',text,re.M|re.S|re.I)
    return '\n'.join(check_netlist.lines('\n'.join(blocks)))


def main():
    check_netlist.check()
    cases=['array_requested_pulses','parallel_16column_write','array_50us_read_scan',
           'selectors','programmed_matrix','comparator_corners','comparator_mismatch']
    combined={}
    for p in sorted(OUT.glob('*.results.json')):combined.update(json.loads(p.read_text()))
    # Older interrupted fixture is retained in fixture_before_pwl_fix, and is
    # superseded only if the current matrix test actually completed.
    assert 'programmed_matrix' in combined,'The current full matrix run has not completed.'
    for case in cases:
        r=combined[case]
        assert r.get('passed',r.get('write_reads_as_one',False) and r.get('erase_reads_as_zero',False)),case
    names=['array_requested_pulses','parallel_16column_write','array_50us_read_scan',
           'selectors_forward','selectors_reverse','programmed_matrix']
    native=graph((HERE/'netlist/tb_read.spice').read_text())
    for name in names:
        text=graph((OUT/(name+'.spice')).read_text())
        if name=='array_50us_read_scan':
            for r in range(8):
                for c in range(16):
                    m=re.search(rf'^XR{r}C{c} .*?Linit=(\S+)',text,re.M|re.I)
                    assert m and float(m[1])==(4.9 if (r+c)%2==0 else 3.3)
            text=re.sub(r'(^XR\d+C\d+ .*?Linit=)[^\s]+',lambda m:m[1]+'3.3',text,flags=re.M|re.I)
        assert text==native,(name,'hierarchy differs')
    for p in list(OUT.glob('*.log')):
        if p.stem.startswith('comparator_') or p.stem in names:
            assert not re.search(r'Warning|Error|failed|Timestep too small|aborted',p.read_text(),re.I),p.name
    p=OUT/'programmed_matrix.csv'
    headers=p.open().readline().lower().split();a=np.loadtxt(p,skiprows=1)
    x={name:a[:,i] for i,name in enumerate(headers)}
    def sample(key,t):return float(np.interp(t,x['time'],x[key.lower()]))
    m=combined['programmed_matrix'];low_outputs=[];high_outputs=[];hrs=[];lrs=[]
    physical=[values for key,values in x.items() if key.startswith('v(') and '.xmem.' not in key]
    # Numerical filament voltages represent nm, not physical circuit volts.
    m['max_observed_physical_voltage_V']=max(float(v.max()) for v in physical)
    m['min_observed_physical_voltage_V']=min(float(v.min()) for v in physical)
    for o in m['observations']:
        t=o['time_s'];expect=o['expected']
        for c,bit in enumerate(expect):
            sense=sample(f'v(SENSE{c})',t);bl=sample(f'v(XDUT.BL{c})',t)
            (high_outputs if bit else low_outputs).append(sense)
            (lrs if bit else hrs).append(bl)
        exc=[round(sample(f'v(EXC{c})',t)) for c in range(8)]
        inh=[round(sample(f'v(INH{c})',t)) for c in range(8)]
        assert exc==expect[::2] and inh==expect[1::2],('E/I mapping',o['phase'],o['row'])
    assert max(low_outputs)<.33 and min(high_outputs)>2.97,'Raw comparator levels'
    assert max(hrs)<.003 and min(lrs)>.05,'Comparator variation screen does not bracket measured array levels'
    assert m['max_unselected_filament_change_nm']<1e-4,'Unselected-cell disturbance'
    assert m['min_selected_program_voltage_magnitude_V']>.1,'Programming polarity/voltage'
    assert m['max_observed_physical_voltage_V']<=3.301,'Observed monitored node exceeds ceiling tolerance'
    for c in range(16):
        for r in range(8):
            values=x[f'v(xdut.xarray.xr{r}c{c}.xmem.lf)']
            assert values.min()>=3.3-1e-6 and values.max()<=4.9+1e-6
    result=dict(passed=True,revision=SOURCE['verification_revision'],
      native_hierarchy_sha256=hashlib.sha256(native.encode()).hexdigest(),
      behavioural_model_sha256=hashlib.sha256((HERE/'behavioural_models.spice').read_bytes()).hexdigest(),
      required_cases=cases,read_decisions=m['read_decisions'],e_i_mapping_passed=True,
      raw_comparator_levels_passed=True,max_low_output_V=max(low_outputs),min_high_output_V=min(high_outputs),
      max_HRS_BL_V=max(hrs),min_LRS_BL_V=min(lrs),
      min_read_input_margin_V=m['min_input_margin_V'],
      max_unselected_filament_change_nm=m['max_unselected_filament_change_nm'],
      max_monitored_physical_voltage_V=m['max_observed_physical_voltage_V'],
      min_monitored_physical_voltage_V=m['min_observed_physical_voltage_V'],
      physical_voltage_scope='Saved physical voltages, excluding numerical ReRAM state/rate nodes; not complete transistor terminal stress qualification.',
      limits='Functional schematic tests; comparator-only PVT screen and 32-seed preliminary TT mismatch screen. No full-array PVT/yield/layout qualification.')
    combined['provenance']['native_hierarchy_sha256']=result['native_hierarchy_sha256']
    combined['provenance']['current_native_netlist_sha256']=hashlib.sha256((HERE/'netlist/tb_read.spice').read_bytes()).hexdigest()
    (OUT/'audit_results.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUT/'programmed_matrix.results.json').write_text(json.dumps({'programmed_matrix':m},indent=2)+'\n')
    combined.pop('matrix_simulation_error',None)
    (OUT/'results.json').write_text(json.dumps(combined,indent=2)+'\n')
    for name in ['matrix_running','matrix_simulation_error.results.json']:
        path=OUT/name
        if path.exists():path.unlink()
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()
              if p.is_file() and p.suffix in ['.spice','.log','.csv','.json'] and p.name!='evidence_manifest.json'}
    (OUT/'evidence_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
