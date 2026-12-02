from pathlib import Path
import subprocess,sys
out=Path(__file__).resolve().parent
for mode in ['active','idle']:
 with (out/(mode+'-build.log')).open('w') as log:
  subprocess.run(['python3',str(out/'build_bridge.py'),mode],check=True,stdout=log,stderr=subprocess.STDOUT)
 case=out/mode
 with (case/'console.log').open('w') as log:
  subprocess.run(['ngspice','-b','-o',str(case/'cosim.log'),str(case/'cosim.spice')],cwd=case,check=True,stdout=log,stderr=subprocess.STDOUT)
 print('Live pilot finished',mode,flush=True)
 subprocess.run(['python3',str(out/'replay_power.py'),'hd',mode,'placed'],check=True)
 with (out/('power_placed_'+mode+'.log')).open('w') as log:
  subprocess.run(['openroad','-exit',str(out/('power_placed_'+mode+'.tcl'))],check=True,stdout=log,stderr=subprocess.STDOUT)
subprocess.run(['python3',str(out/'analyse.py')],check=True)
