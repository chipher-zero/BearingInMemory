"""Compare every mapped active replay clock against independent GHDL reference."""
from pathlib import Path
import argparse,csv,json,hashlib
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--run-dir',type=Path,required=True)
b=parser.parse_args().run_dir.resolve()
reference=list(csv.DictReader((b/'reference.csv').open()))
fields={'rows':'array_row_select','columns':'array_column_enable','bias':'bias_read_enable','row':'active_row','spikes':'spike','event_done':'event_done','accepted':'accepted_events','rejected':'rejected_events','pending':'pending_events','peak':'peak_pending','busy':'busy','leak':'leak_tick','membranes':'membranes','lfsrs':'lfsr_states','valid':'column_valid','exc':'sense_exc','inh':'sense_inh'}
p=b/'power_hd_active_placed/activity.vcd';scope=[];codes={};values={};queries=[]
for i,row in enumerate(reference):
 clock_ps=(int(row['time_ns'])-1)*1000
 queries.extend([(clock_ps-1,i,'pre'),(clock_ps+1000,i,'post')])
queries.sort();qindex=0;checks=0
def check(query):
 global checks
 _,i,phase=query;row=reference[i]
 keys=['valid']+(['exc','inh'] if int(row['valid']) else []) if phase=='pre' else [k for k in fields if k not in ['valid','exc','inh']]
 for key in keys:
  expected=int(row[key],16) if key in ['membranes','lfsrs'] else int(row[key])
  actual=values.get(codes[key]);assert actual==expected,(row['time_ns'],phase,key,actual,expected)
  checks+=1
with p.open() as f:
 for line in f:
  x=line.split()
  if x and x[0]=='$scope':scope.append(x[2])
  elif x and x[0]=='$upscope':scope.pop()
  elif x and x[0]=='$var' and scope==['replay_tb','device','dut']:
   for key,name in fields.items():
    if x[4]==name:codes[key]=x[3]
  elif '$enddefinitions' in line:break
 assert set(codes)==set(fields),(set(fields)-set(codes))
 wanted=set(codes.values())
 for line in f:
  line=line.strip()
  if line.startswith('#'):
   new_time=int(line[1:])
   while qindex<len(queries) and queries[qindex][0]<new_time:check(queries[qindex]);qindex+=1
  elif line.startswith('b'):
   x=line.split()
   if x[1] in wanted:values[x[1]]=int(x[0][1:],2) if not any(c in x[0][1:] for c in 'xz') else None
  elif line and line[0] in '01xz' and line[1:] in wanted:values[line[1:]]=int(line[0]) if line[0] in '01' else None
while qindex<len(queries):check(queries[qindex]);qindex+=1
result=dict(reference_sha256=hashlib.sha256((b/'reference.csv').read_bytes()).hexdigest(),replay_vcd_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),passed=True,clock_edges_compared=len(reference),individual_signal_checks=checks,scope='Mapped 50 MHz active full-pin replay versus independent GHDL at every clock: pre-consume decisions, post-edge outputs, queue, membranes and LFSRs.')
(b/'all_clock_equivalence.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
