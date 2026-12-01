"""Exploratory continuous readout comparison; never alters production sources."""
from pathlib import Path
import csv
import hashlib
import json
import re
import sys
import os
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(os.environ.get("EDF_READOUT_OUTPUT",str(ROOT/"build/readout_low_voltage")))
if not OUT.is_absolute():OUT=ROOT/OUT
OUT.mkdir(parents=True,exist_ok=True)
HW=ROOT/'hardware/analog/sky130_8x16'
sys.path.insert(0,str(HW))
import verify_operations as ops
HIST=Path(__file__).with_name("historical_3v3")
ops.NATIVE=(HIST/"tb_read.spice").read_text()
ops.AUDIT=json.loads((HIST/"source_audit.json").read_text())
ops.BLOCKS=re.findall(r"^\.subckt\b.*?^\.ends[^\n]*",ops.NATIVE,re.M|re.S|re.I)
ops.MODEL=HIST/"behavioural_models.spice"

VARIANTS=[('hv33',3.3,1.,500e-15),('lv18',1.8,1.,500e-15),
          ('lv18_cc100',1.8,1.,100e-15),('lv18_cc50',1.8,1.,50e-15),
          ('lv18_scaled',1.8,.15,500e-15),('lv18_scaled_cc100',1.8,.15,100e-15)]

def pdk(corner='tt',temp=26.85):
    text=(HIST/'pdk_models.spice').read_text().replace('__tt.corner',f'__{corner}.corner').replace('.temp 26.85',f'.temp {temp}')
    base=Path('/headless/pdk/share/pdk/sky130B/libs.ref/sky130_fd_pr/spice')
    for polarity in ['nfet','pfet']:
        name=f'sky130_fd_pr__{polarity}_01v8'
        text+=f'.param {name}__dlc_rotweak=0\n'
        for suffix in [f'{corner}.corner','mismatch.corner']:
            path=base/f'{name}__{suffix}.spice'
            assert path.exists(),path
            text+=f'.include {path}\n'
    return text

def amplifier(name,scale,cc):
    amp=re.search(r'^\.subckt opamp5v\b.*?^\.ends[^\n]*',ops.NATIVE,re.M|re.S|re.I)[0]
    amp=amp.replace('opamp5v',name)
    if name!='hv33':
        amp=amp.replace('nfet_g5v0d10v5','nfet_01v8').replace('pfet_g5v0d10v5','pfet_01v8')
    if scale!=1:
        def resize(m):return m[1]+f'{float(m[2])*scale:.12g}'
        amp=re.sub(r'\b(L=|W=)([\d.]+)',resize,amp)
        lines=[]
        for line in amp.splitlines():
            if line.startswith('XM'):
                width=float(re.search(r'\bW=([\d.]+)',line)[1])
                line=re.sub(r'\b(ad=|as=)([\d.]+)',lambda m:m[1]+f'{width*.3:.12g}',line)
                line=re.sub(r'\b(pd=|ps=)([\d.]+)',lambda m:m[1]+f'{2*(width+.3):.12g}',line)
            lines.append(line)
        amp='\n'.join(lines)
    return re.sub(r'^CC .*$',f'CC N2 OUT {cc:.12g}',amp,flags=re.M)+'\n'

def crossing(t,v,at,end,level,rising):
    a=(t>=at)&(t<=end)
    tt=t[a];vv=v[a]
    good=vv>=level if rising else vv<=level
    # First crossing that remains valid until next reversal: reject chatter.
    if not good[-1]:return None
    bad=np.flatnonzero(~good)
    if len(bad)==0:return float(tt[0]-at)
    i=int(bad[-1])+1
    if i>=len(tt):return None
    when=tt[i-1]+(level-vv[i-1])*(tt[i]-tt[i-1])/(vv[i]-vv[i-1])
    return float(when-at)

def main():
    corner=sys.argv[1] if len(sys.argv)>1 else 'tt'
    step=float(sys.argv[2]) if len(sys.argv)>2 else .5
    ops.OUT=OUT/corner;ops.OUT.mkdir(exist_ok=True)
    body=pdk(corner)
    for name,vdd,scale,cc in VARIANTS:body+=amplifier(name,scale,cc)
    vectors=[];cases=[]
    for input_name,high in [('margin18m',.038),('cell250m',.250)]:
        # Ground-referenced comparator: reference 20 mV, HRS-like low 2 mV.
        body+=f'VREF_{input_name} REF_{input_name} 0 .020\n'
        body+=f'VIN_{input_name} IN_{input_name} 0 PULSE(.002 {high} 2u 1n 1n 2u 4u)\n'
        for load_fF in [5,50]:
            for name,vdd,scale,cc in VARIANTS:
                ident=f'{input_name}_{load_fF}_{name}'
                body+=f'VDD_{ident} VDD_{ident} 0 {vdd}\n'
                body+=f'X{ident} IN_{input_name} REF_{input_name} OUT_{ident} VDD_{ident} 0 {name}\n'
                body+=f'CL_{ident} OUT_{ident} 0 {load_fF}f\n'
                v=f'v(OUT_{ident})';i=f'i(VDD_{ident})';vectors += [v,i]
                cases.append((ident,input_name,load_fF,name,vdd,v,i))
    x=ops.execute(f'comparison_step{step:g}',body,vectors,9e-6,step*1e-9)
    t=x['time'];rows=[]
    for ident,input_name,load,name,vdd,v,i in cases:
        rise=crossing(t,x[v],2e-6+.5e-9,3.9e-6,.9*vdd,True)
        fall=crossing(t,x[v],4e-6+1.5e-9,5.9e-6,.1*vdd,False)
        mask=(t>=2e-6)&(t<=6e-6)
        energy=float(np.trapezoid(-vdd*x[i][mask],t[mask]))
        rows.append(dict(corner=corner,input=input_name,load_fF=load,variant=name,
                         supply_V=vdd,rise_valid_ns=None if rise is None else rise*1e9,
                         fall_valid_ns=None if fall is None else fall*1e9,
                         cycle4us_energy_pJ=energy*1e12,mean_power_uW=energy/4e-6*1e6,
                         output_min_V=float(x[v].min()),output_max_V=float(x[v].max())))
    dest=ops.OUT/f'summary_step{step:g}.json'
    dest.write_text(json.dumps(rows,indent=2)+'\n')
    print(json.dumps(rows,indent=2),flush=True)
    sources=[Path(__file__),HIST/'tb_read.spice',HIST/'pdk_models.spice',ops.MODEL]
    manifest={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    (ops.OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')

if __name__=='__main__':main()
