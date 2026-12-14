from pathlib import Path
import subprocess,concurrent.futures,shutil
root=Path('/foss/designs');out=Path(__file__).resolve().parent/'read_fixtures';out.mkdir(exist_ok=True)
shutil.copyfile(root/'results/spice/sky130_8x16/readout_50mhz_20261202/read_fixtures/array_trace.csv',out/'array_trace.csv')
cases=[('localisation','tt',26.85),('programmed','tt',26.85),('checker','tt',26.85),('programmed','ss',-40),('checker','ff',125)]
def run(case):
 f,c,t=case
 with (out/f'{f}_{c}_{t}.log').open('w') as log:
  subprocess.run(['python3',str(root/'hardware/analog/sky130_8x16/verify_rtl_read.py'),'--trace',str(out/'array_trace.csv'),'--fixture',f,'--corner',c,'--temperature',str(t)],stdout=log,stderr=subprocess.STDOUT,check=True)
 print('Passed read fixture',case,flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(run,cases))
