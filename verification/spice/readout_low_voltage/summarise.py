"""Summarise the exploratory read-only port without promoting it to hardware."""
from pathlib import Path
import hashlib
import json

from compare import OUT,ROOT

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def main():
    arrays={}
    for variant in ['hv33','lv18_cc50']:
        folder=OUT/f'array_{variant}'
        coarse=json.loads((folder/'results_step5.json').read_text())
        fine=json.loads((folder/'results_step2.5.json').read_text())
        assert coarse['passed'] and fine['passed']
        assert all(r['ready_ns'] is not None and r['ready_ns']<2995 for r in fine['rows'])
        arrays[variant]=fine
        fine['refinement_max_row_ready_difference_ns']=max(abs(a['ready_ns']-b['ready_ns']) for a,b in zip(coarse['rows'],fine['rows']))
        fine['refinement_rail_power_difference_percent']=100*(fine['supply_rail_mean_power_mW']/coarse['supply_rail_mean_power_mW']-1)
    a,b=arrays['hv33'],arrays['lv18_cc50']
    iso=json.loads((OUT/'tt/summary_step0.5.json').read_text())
    refined=json.loads((OUT/'tt/summary_step0.25.json').read_text())
    delta=max(abs(x[k]-y[k]) for x,y in zip(iso,refined) for k in ['rise_valid_ns','fall_valid_ns'] if x[k] is not None and y[k] is not None)
    selected=[r for r in iso if r['load_fF']==50 and r['input']=='margin18m' and r['variant'] in ['hv33','lv18','lv18_cc50']]
    result=dict(scope='Exploratory native SPICE read-only comparison. Production schematic, RTL and accepted timing unchanged.',
        isolated_TT_18mV_50fF=selected,isolated_timestep_max_delay_change_ns=delta,
        arrays=arrays,array_readiness_reduction_percent=100*(1-b['worst_ready_ns']/a['worst_ready_ns']),
        array_readiness_speedup=a['worst_ready_ns']/b['worst_ready_ns'],
        array_amplifier_power_reduction_percent=100*(1-b['amp_mean_power_mW']/a['amp_mean_power_mW']),
        array_rail_power_reduction_percent=100*(1-b['supply_rail_mean_power_mW']/a['supply_rail_mean_power_mW']))
    (OUT/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    rows='\n'.join(f'| {r["variant"]} | {r["rise_valid_ns"]:.1f} | {r["fall_valid_ns"]:.1f} | {r["mean_power_uW"]:.2f} |' for r in selected)
    report=f'''# Exploratory 1.8 V continuous readout — 1 December 2026

Changing only the device family and supply does not make this amplifier faster.
Reducing compensation in a long-channel 1.8 V port improves isolated response
and lowers readout power. The native array becomes only
**{result['array_readiness_reduction_percent']:.2f}% earlier** because the unchanged
1 us control-driver filters dominate this tested read path.

## Compared circuits and conditions

The original opamp5v uses SKY130B g5v0d10v5 MOS at 3.3 V, 1 um channel lengths,
500 fF compensation, a 220 kohm bias resistor and multiplicity-10 output devices.
The direct port substitutes nfet_01v8/pfet_01v8 and a 1.8 V supply while retaining
those dimensions, bias resistance and compensation. The selected candidate
retains the same transistor dimensions and multiplicities but reduces
compensation to 50 fF. It is an open-loop continuous comparator, with no latch,
sleep control or production-schematic change. Bias current is not held equal
between supplies; the comparison is of these complete test circuits.

## Isolated amplifier

Reference is 20 mV; input steps between 2 and 38 mV (differential +/-18 mV),
with 1 ns edges, 2 us high/low intervals and 50 fF output load. Delay is measured
from input midpoint to the last output crossing of a valid 90% high or 10% low,
remaining valid until the next input reversal. TT/26.85 C results:

| Variant | Rising-valid delay (ns) | Falling-valid delay (ns) | Mean power (uW) |
| --- | ---: | ---: | ---: |
{rows}

The selected candidate's worst transition is about 1.6 times faster than the
original in this test, while its falling transition is about 2.6 times faster.
For the larger 2–250 mV input step at TT/50 fF, rising-valid delay improves
only from 122.24 to 108.24 ns. Thus the large small-signal/falling-edge gain
does not translate directly into the array's row-ready latency.
The 0.5 to 0.25 ns maximum-step refinement changes any isolated reported delay
by at most {delta:.4f} ns. Additional 5 fF loads, 2–250 mV steps and SS/FF at
26.85 C are retained in the per-corner summaries. Minimum-length all-device
resizings were rejected because their low output does not meet the 10% limit.
The retained long-channel candidate resolves both levels in the tested corners.

## Native eight-row array replay

The selected 38-LRS/90-HRS matrix is directly initialised. All eight rows are
selected sequentially for 4 us with 2 us breaks, consumption at 3 us, held
0.5 V bias, 100 ns source edges and the original 1 us driver filters. Only the
amplifier family, amplifier supply and compensation change. Other devices,
including access/routing MOS, retain their 3.3 V supply/controls. No shortened
RTL schedule was assumed. Readiness is the last transition to simultaneous
validity of all 16 raw outputs through the end of the active row.

| Quantity | Original 3.3 V | Candidate 1.8 V |
| --- | ---: | ---: |
| Worst all-column readiness | {a['worst_ready_ns']:.2f} ns | {b['worst_ready_ns']:.2f} ns |
| Mean all-column readiness | {a['mean_ready_ns']:.2f} ns | {b['mean_ready_ns']:.2f} ns |
| Sixteen-amplifier mean rail power | {a['amp_mean_power_mW']:.4f} mW | {b['amp_mean_power_mW']:.4f} mW |
| Combined analogue supply-rail power | {a['supply_rail_mean_power_mW']:.4f} mW | {b['supply_rail_mean_power_mW']:.4f} mW |
| Correct consume-time decisions | 128/128 | 128/128 |

All three +/-5 ns aperture checks per decision pass; every row remains valid
through deselection. Power averages cover 4–52 us, including the breaks.
Amplifiers remain continuously powered. The amplifier rail reduction is
{result['array_amplifier_power_reduction_percent']:.2f}%; combined analogue rail
reduction is {result['array_rail_power_reduction_percent']:.2f}%.
These are rail-only values, excluding ideal-driver output work and digital
logic, and must not replace the complete operational-energy table in the paper.

Both array cases were refined from 5 to 2.5 ns maximum step. Maximum row-ready
changes are {a['refinement_max_row_ready_difference_ns']:.3f} ns (original) and
{b['refinement_max_row_ready_difference_ns']:.3f} ns (candidate); rail-power changes
are {a['refinement_rail_power_difference_percent']:.4f}% and
{b['refinement_rail_power_difference_percent']:.4f}%, respectively.

## Boundary and reproduction

The nominal array replay validates supply-relative raw SENSE thresholds
(0.33/2.97 V originally, 0.18/1.62 V for the candidate). It does not validate
changed HDL/ADC interfaces or a closed-loop 1.8 V system. No layout extraction,
mismatch/noise yield, programming-voltage isolation or power-gated wake-up is
tested. A physical port needs those checks; these results establish an
exploratory read-only speed/power comparison.

Use the existing isolated EDA launcher to run compare.py with corner and
step-ns arguments, or array_compare.py with variant and step-ns arguments.
summarise.py reads the saved results. source_manifest.json records script,
native-source, PDK and trace hashes. Tool versions and image identity match
the retained operational-energy manifest; all production source bytes remain
unchanged. Large CSV traces and decks remain here under ignored build/.
'''
    (OUT/'README.md').write_text(report)
    paths={p for pattern in ['*.py','README.md','summary.json','*/summary_*.json','array_*/*.json','array_*/*.spice','array_*/*.csv','array_*/*.log','tt/*.spice','tt/*.csv','ss/*.spice','ff/*.spice'] for p in OUT.glob(pattern)}
    paths.update(Path(__file__).resolve().parent.glob('*.py'))
    paths.update([ROOT/'hardware/analog/sky130_8x16/netlist/tb_read.spice',ROOT/'hardware/analog/sky130_8x16/behavioural_models.spice',ROOT/'hardware/analog/sky130_8x16/pdk_models.spice'])
    # Hash the actual PDK dependency graph used by retained decks.
    pending=[]
    for p in list(paths):
        if p.suffix=='.spice':
            import re
            pending += [Path(s) for s in re.findall(r'^\s*\.include\s+(\S+)',p.read_text(),re.M|re.I)]
    while pending:
        p=pending.pop()
        if p in paths:continue
        paths.add(p)
        for s in re.findall(r'^\s*\.include\s+[\"\']?([^\s\"\']+)',p.read_text(),re.M|re.I):
            q=Path(s);pending.append(q if q.is_absolute() else p.parent/q)
    def key(p):
        try:return str(p.relative_to(ROOT))
        except ValueError:return str(p)
    (OUT/'source_manifest.json').write_text(json.dumps({key(p):sha(p) for p in sorted(paths) if p.is_file()},indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['arrays','isolated_TT_18mV_50fF']},indent=2))

if __name__=='__main__':main()
