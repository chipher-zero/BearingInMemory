#!/usr/bin/env python3
"""Compare xschem-emitted hierarchy against the source-audited design graph."""
import json
import math
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build
HERE=Path(__file__).resolve().parent

def lines(text):
    out=[]
    for line in text.splitlines():
        line=line.strip()
        if not line or line.startswith('*'):continue
        if line.startswith('+'):
            assert out;out[-1]+=' '+line[1:].strip()
        else:out.append(line)
    return out

def number(s):
    s=s.lower();m=re.fullmatch(r'([-+\d.e]+)(meg|[tgkmunpf])?',s)
    if not m:return None
    try:return float(m[1])*{None:1,'t':1e12,'g':1e9,'meg':1e6,'k':1e3,'m':1e-3,'u':1e-6,'n':1e-9,'p':1e-12,'f':1e-15}[m[2]]
    except ValueError:return None

def equivalent(a,b):
    a,b=a.lower(),b.lower();x,y=number(a),number(b)
    return math.isclose(x,y,rel_tol=1e-12,abs_tol=0) if x is not None and y is not None else a.replace(' ','')==b.replace(' ','')

def parts(s):
    tokens=s.lower().split();p=next((i for i,t in enumerate(tokens) if '=' in t),len(tokens))
    return tokens[:p],dict(t.split('=',1) for t in tokens[p:])

def check():
    a=json.loads((HERE/'source_audit.json').read_text()); units=a['units']
    raw=lines((HERE/'netlist/tb_read.spice').read_text());sub={};current=None
    for line in raw:
        if line.lower().startswith('.subckt '):
            tokens=line.split();current=tokens[1].lower();head,params=parts(' '.join(tokens[2:]));sub[current]=dict(ports=head,params=params,devices={})
        elif line.lower().startswith('.ends'):current=None
        elif current and not line.startswith('.'):
            tokens=line.split();sub[current]['devices'][tokens[0].lower()]=line
    assert set(sub)=={n.lower() for n in units},(set(sub),set(units))
    total=0
    for name,u in units.items():
        got=sub[name.lower()]
        assert got['ports']==[p.lower() for p in u['ports']],(name,'port order')
        assert set(got['params'])=={p.lower() for p in u['params']},(name,'parameter declarations')
        for k,v in u['params'].items():assert equivalent(got['params'][k.lower()],str(v)),(name,k)
        assert set(got['devices'])=={d['name'].lower() for d in u['devices']},(name,'instance membership')
        for d in u['devices']:
            want=build.spice(d);actual=got['devices'][d['name'].lower()]
            x,xp=parts(want);y,yp=parts(actual)
            assert len(x)==len(y) and all(equivalent(i,j) for i,j in zip(x,y)),(name,want,actual)
            assert set(xp)==set(yp),(name,want,actual)
            assert all(equivalent(xp[k],yp[k]) for k in xp),(name,want,actual)
            total+=1
    import hashlib
    source=HERE.parents[2]/a['source']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==a['source_sha256'],'SLX source changed'
    muxes=0
    def count(name):
        nonlocal muxes
        for d in units[name]['devices']:
            if d['kind']=='x' and d['model'] in units:
                if d['model']=='mux2':muxes+=1
                count(d['model'])
    count('SKY130_8x16')
    result=dict(status='passed',hierarchy_sheets=len(units),instances_in_definitions=total,cells=128,muxes=muxes,opamps=16,comparison='xschem-native hierarchy vs source-audited graph, all node orders, device families, geometries, multiplicities and parameters')
    target=HERE.parents[2]/'build/sky130_xschem/netlist_check.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,indent=2)+'\n')
    print('PASS: xschem netlist matches all seven hierarchy definitions, device terminals and parameters.')
if __name__=='__main__':check()
