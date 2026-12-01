#!/usr/bin/env python3
"""Restore retained mixed-signal pilot inputs into an ignored build directory."""
from pathlib import Path
import argparse,gzip,hashlib,json,shutil,subprocess
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
EVIDENCE=ROOT/'results/spice/sky130_8x16/readout_baseline_20261201'
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--name',default='readout_baseline_reproduction',help='New direct child of build/')
 p.add_argument('--energy',action='store_true',help='Run live feedback, full-pin ASIC replay and energy analysis')
 p.add_argument('--fixtures',action='store_true',help='Run the five read fixtures')
 a=p.parse_args();assert a.name and Path(a.name).name==a.name and a.name not in ['.','..']
 out=ROOT/'build'/a.name
 assert not out.exists(),f'Preserve previous outputs: choose a new --name ({out} exists)'
 assert str(ROOT)=='/foss/designs','Use hardware/analog/sky130_8x16/run_eda.sh'
 manifest=json.loads((EVIDENCE/'source_manifest.json').read_text())
 for rel,digest in manifest['source_sha256'].items():
  if rel.startswith('hardware/rtl/'):
   assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==digest,f'Placed design is stale: {rel}'
 out.mkdir(parents=True)
 for src in HERE.iterdir():
  if src.suffix=='.py' and src.name!='setup.py':shutil.copy2(src,out/src.name)
 for name in ['hd_placed.v','hd_placed.odb']:
  with gzip.open(EVIDENCE/(name+'.gz'),'rb') as f:(out/name).write_bytes(f.read())
 for name in ['reference.csv','reference.before.csv','controller.before.vhd','place_hd.log','place_hd.tcl','power_placed_active.tcl','power_placed_idle.tcl']:
  text=(EVIDENCE/name).read_text().replace('/foss/designs/build/energy_1v8_baseline_20261201',str(out))
  (out/name).write_text(text)
 subprocess.run(['python3',str(out/'prepare.py')],check=True)
 if a.energy:subprocess.run(['python3',str(out/'run.py')],check=True)
 if a.fixtures:subprocess.run(['python3',str(out/'run_read_fixtures.py')],check=True)
 print('Prepared',out,flush=True)
if __name__=='__main__':main()
