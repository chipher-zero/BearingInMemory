from pathlib import Path
import argparse,json,hashlib,csv
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--run-dir',type=Path,required=True)
b=parser.parse_args().run_dir.resolve();out={}
for mode in ['active','idle']:
 p=b/f'power_hd_{mode}_placed/activity.vcd';stack=[];codes={};clock=[];pulses=[[],[]];starts=[None,None];previous=0;t=0
 with p.open() as f:
  for line in f:
   x=line.split()
   if x and x[0]=='$scope':stack.append(x[2])
   elif x and x[0]=='$upscope':stack.pop()
   elif x and x[0]=='$var':
    path='/'.join(stack+[x[4]])
    if path=='replay_tb/device/dut/clk':codes['clk']=x[3]
    if path=='replay_tb/device/dut/auditory_valid':codes['auditory']=x[3]
   elif '$enddefinitions' in line:break
  assert len(codes)==2
  for line in f:
   line=line.strip()
   if line.startswith('#'):t=int(line[1:])
   elif line.startswith('1') and line[1:]==codes['clk']:clock.append(t)
   elif line.startswith('b'):
    x=line.split()
    if x[1]!=codes['auditory']:continue
    value=int(x[0][1:],2)
    for ear in range(2):
     old=(previous>>ear)&1;new=(value>>ear)&1
     if new and not old:starts[ear]=t
     if old and not new:
      assert starts[ear] is not None;pulses[ear].append((starts[ear],t-starts[ear]));starts[ear]=None
    previous=value
 assert len(clock)==10000 and all(b-a==20000 for a,b in zip(clock,clock[1:])), 'Actual replay clock is not 50 MHz'
 assert [len(v) for v in pulses]==([6,6] if mode=='active' else [0,0])
 assert all(width==20000 for ear in pulses for _,width in ear)
 out[mode]=dict(clock_rising_edges=len(clock),clock_period_ns=20,auditory_pulses_per_ear=list(map(len,pulses)),pulse_width_ns=20 if mode=='active' else None,vcd_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
rows=list(csv.DictReader((b/'active/trace.csv').open()));starts=[];ends=[];consumes=[];previous=0
for row in rows:
 mask=int(row['rows']);ns=int(row['time_ns'])-1
 if mask and mask!=previous:starts.append(ns)
 if previous and not mask:ends.append(ns)
 if int(row['valid']):consumes.append(ns)
 previous=mask
assert len(starts)==len(ends)==len(consumes)==16
assert all(e-s==4000 for s,e in zip(starts,ends))
assert all(c-s==3000 for s,c in zip(starts,consumes))
assert min(b-a for a,b in zip(starts,starts[1:]))==6040
out['physical_read_timing']=dict(row_active_ns=4000,consume_after_select_ns=3000,minimum_selection_spacing_ns=6040,reads=16)
out['passed']=True
(b/'activity_validation.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
