#!/usr/bin/env python3
"""Build the editable SKY130B 8x16 hierarchy and an independent SPICE deck.
Source SLX files and the sibling reference repository are read-only.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'models/simscape'))
from check_sky130_driver_ready import System

SOURCE=ROOT/'models/simscape/SKY130_8x16_AnalogueMuxes.slx'
CELL_SOURCE=ROOT/'models/simscape/NV_Memristor_SKY.slx'
PDK='/headless/pdk/share/pdk/sky130B'
HEADER='v {xschem version=3.4.8 file_version=1.2}\nG {}\nK {}\nV {}\nS {}\nE {}\n'
UNITS={}
SYMBOLS={}


def dev(kind,name,nodes,**kw): return dict(kind=kind,name=name,nodes=nodes,**kw)
def mos(name,nodes,kind,w,l=.5,m=1,family='g5v0d10v5'): return dev(kind,name,nodes,w=w,l=l,m=m,family=family)
def instance(name,nodes,model,**params):
    return dev('x',name,nodes,model=model,params={**UNITS.get(model,{}).get('params',{}),**params})
def unit(name,ports,devices,params=None):
    UNITS[name]=dict(name=name,ports=ports,devices=devices,params=params or {})
    return UNITS[name]
def prop(s): return str(s).replace('\\','\\\\').replace('"','\\"').replace('{','\\{').replace('}','\\}')
def spice(d):
    k,n,p=d['kind'],d['name'],' '.join(d['nodes'])
    if k in ('n','p'):
        w,l,m=d['w'],d['l'],d['m'];f='nfet' if k=='n' else 'pfet'
        return f'{n} {p} sky130_fd_pr__{f}_{d["family"]} w={w:g} l={l:g} m={m} ad={w*.3:g} as={w*.3:g} pd={2*(w+.3):g} ps={2*(w+.3):g} nrd=0 nrs=0'
    if k=='x':return f'{n} {p} {d["model"]}'+''.join(f' {a}={b}' for a,b in d['params'].items())
    if k=='b':return f'{n} {p} V={d["value"]}'
    return f'{n} {p} {d["value"]}'


def symbol(name,ports,params=None,primitive=False,description=None):
    params=params or {}
    # Put half the ordered pins at each side, keeping the SPICE order explicit.
    left=(len(ports)+1)//2
    h=max(left,len(ports)-left)*30+30
    coords=[]
    for i,p in enumerate(ports):
        side=-1 if i<left else 1;j=i if i<left else i-left
        coords.append((p,side*110,-h/2+30+j*30))
    fmt='@name @pinlist '+(name if primitive else '@symname')+''.join(f' {k}=@{k}' for k in params)
    template='name=X1'+''.join(f' {k}={v}' for k,v in params.items())
    text=HEADER.replace('K {}',f'K {{type={"primitive" if primitive else "subcircuit"}\nformat="{fmt}"\ntemplate="{template}"}}')
    text+=f'L 4 -90 {-h/2} 90 {-h/2} {{}}\nL 4 90 {-h/2} 90 {h/2} {{}}\nL 4 90 {h/2} -90 {h/2} {{}}\nL 4 -90 {h/2} -90 {-h/2} {{}}\n'
    for i,(p,x,y) in enumerate(coords):
        inner=-90 if x<0 else 90
        text+=f'L 4 {x} {y} {inner} {y} {{}}\nB 5 {x-2.5} {y-2.5} {x+2.5} {y+2.5} {{name={p} dir=inout pinnumber={i+1}}}\n'
        tx=-83 if x<0 else 83;flip=0 if x<0 else 1
        text+=f'T {{{p}}} {tx} {y-7} 0 {flip} 0.20 0.20 {{}}\n'
    instance_label='@name / @DRIVE x' if name=='mux2' else '@name'
    text+=f'T {{{description or name}}} 0 {-h/2-26} 0 0 0.24 0.24 {{hcenter=true}}\nT {{{instance_label}}} 0 {h/2+10} 0 0 0.24 0.24 {{hcenter=true}}\n'
    if name=='cell_1t1r':text+=f'T {{L0=@Linit nm}} 0 {h/2+35} 0 0 0.20 0.20 {{hcenter=true}}\n'
    (HERE/f'{name}.sym').write_text(text)
    SYMBOLS[name]=[(x,y) for p,x,y in coords]


def primitive_symbols():
    for name,ports,fmt,tmpl in [
        ('bvoltage',['P','N'],'@name @pinlist V=@value','name=B1 value=0'),
        ('ebuffer',['P','N','CP','CN'],'@name @pinlist @value','name=E1 value=1')]:
        symbol(name,ports,primitive=True)
        p=HERE/f'{name}.sym';s=p.read_text()
        start=s.index('K {');end=s.index('\nV {}',start)
        s=s[:start]+f'K {{type=primitive\nformat="{fmt}"\ntemplate="{tmpl}"}}'+s[end:]
        p.write_text(s)


class Sheet:
    def __init__(self,title,subtitle=''):
        self.text=HEADER+f'T {{{title}}} 0 -120 0 0 0.7 0.7 {{}}\n'
        if subtitle:self.text+=f'T {{{subtitle}}} 0 -65 0 0 0.28 0.28 {{}}\n'
        self.n=0
    def label(self,x,y,net):
        self.n+=1
        self.text+=f'C {{devices/lab_pin.sym}} {x:g} {y:g} 0 0 {{name=l{self.n} lab={net}}}\n'
    def component(self,d,x,y,labels=True):
        k=d['kind'];n=d['name'];attrs=''
        if k in ('n','p'):
            f='nfet' if k=='n' else 'pfet';sym=f'sky130_fd_pr/{f}_{d["family"]}.sym';n=n[1:]
            w=d['w']; attrs=f' W={w:g} L={d["l"]:g} nf=1 mult="{prop(d["m"])}" ad={w*.3:g} as={w*.3:g} pd={2*(w+.3):g} ps={2*(w+.3):g} nrd=0 nrs=0 sa=0 sb=0 sd=0 model={f}_{d["family"]} spiceprefix=X'
            attrs+=' format="@spiceprefix@name @pinlist sky130_fd_pr__@model L=@L W=@W m=@mult ad=@ad as=@as pd=@pd ps=@ps nrd=@nrd nrs=@nrs"'
            coords=[(20,-30),(-20,0),(20,30),(20,0)] if k=='n' else [(20,30),(-20,0),(20,-30),(20,0)]
        elif k=='x':
            sym=d['model']+'.sym';coords=SYMBOLS[d['model']]
            attrs=''.join(f' {a}="{prop(b)}"' for a,b in d['params'].items())
        else:
            sym={'r':'devices/res.sym','c':'devices/capa.sym','v':'devices/vsource.sym','b':'bvoltage.sym','e':'ebuffer.sym'}[k]
            coords=SYMBOLS['bvoltage' if k=='b' else 'ebuffer'] if k in ('b','e') else [(0,-30),(0,30)]
            attrs=f' value="{prop(d["value"])}"'+(' m=1' if k=='r' else '')
        self.text+=f'C {{{sym}}} {x:g} {y:g} 0 0 {{name={n}{attrs}}}\n'
        assert len(coords)==len(d['nodes']),(d,len(coords))
        for (dx,dy),net in (zip(coords,d['nodes']) if labels else []):
            px,py=x+dx,y+dy;ox=-55 if dx<0 or (dx==0 and dy<0) else 65
            self.text+=f'N {px:g} {py:g} {px+ox:g} {py:g} {{lab={net}}}\n'
            self.label(px+ox,py,net)
    def ports(self,ports,y):
        for i,p in enumerate(ports):
            x=(i%8)*220;yy=y+(i//8)*45
            self.text+=f'C {{devices/iopin.sym}} {x} {yy} 0 0 {{name=p{i+1} lab={p}}}\n'
    def write(self,name): (HERE/f'{name}.sch').write_text(self.text)


def from_mux(system):
    aliases={}
    def alias(endpoint,name):aliases[system.find(endpoint)]=name
    for p in ['IN0','IN1','OUT','CTLR']:alias(p+'#rconn:1',p)
    for b in system.blocks:
        source=system.value(b,'SourceFile') or ''
        if source=='foundation.electrical.elements.reference':alias(b+'#lconn:1','VSS')
        if source=='ee.sources.rail_positive':
            assert system.value(b,'v0')=='3.3';alias(b+'#rconn:1','VDD')
    def node(end):
        group=system.find(end)
        if group not in aliases:aliases[group]=f'N{len(aliases)}'
        return aliases[group]
    devices=[]
    for name in system.blocks:
        source=system.value(name,'SourceFile') or ''
        if source not in ('ee.semiconductors.sp_nmos','ee.semiconductors.sp_pmos'):continue
        p=source.endswith('sp_pmos');four=system.value(name,'paramTerminal').endswith('.four')
        dr=(3 if four else 2) if p else 1;ss=1 if p else (3 if four else 2);bb=2 if four else ss
        nodes=[node(f'{name}#rconn:{dr}'),node(f'{name}#lconn:1'),node(f'{name}#rconn:{ss}'),node(f'{name}#rconn:{bb}')]
        fam='pfet' if p else 'nfet'
        assert f'sky130_fd_pr__{fam}_g5v0d10v5' in system.value(name,'Description')
        devices.append(mos('XM'+str(len(devices)+1),nodes,'p' if p else 'n',7 if p else 10))
    assert len(devices)==6
    return devices


def units_from_source():
    with ZipFile(SOURCE) as z:
        root=System(z,'simulink/systems/system_root.xml');arr=root.child('Array')
        mux=root.child('Word Line Routing').child('Row0 Analogue Mux')
        muxdev=from_mux(mux)
        # Compare the normalized body/terminal topology for every copied mux.
        expected=[(d['kind'],d['nodes']) for d in muxdev]
        for r in range(8):assert [(d['kind'],d['nodes']) for d in from_mux(root.child('Word Line Routing').child(f'Row{r} Analogue Mux'))]==expected
        for c in range(16):assert [(d['kind'],d['nodes']) for d in from_mux(root.child('Column Readout').child(f'Column{c}').child('BL Analogue Mux'))]==expected
        for d in muxdev:d['m']='{DRIVE}'
        unit('mux2',['IN0','IN1','OUT','CTLR','VDD','VSS'],muxdev,dict(DRIVE=1))
        unit('cell_1t1r',['WL','SL','BL','VSS'],[
            instance('XMEM',['WL','D','VSS'],'reram_slx_continuous',Linit='{Linit}',Tinit='{Tinit}',Tamb='{Tamb}'),
            mos('XSEL',['D','SL','BL','VSS'],'n',10)],dict(Linit=3.3,Tinit=300,Tamb=300))
        cells=[];cell_audit=[]
        for row in range(8):
            for col in range(16):
                # Derive pairing from physical nets, never block suffixes.
                matches=[n for n in arr.blocks if n.startswith('N-Channel MOSFET')
                         and arr.find(n+'#lconn:1')==arr.find(f'SL{row}#rconn:1')
                         and arr.find(n+'#rconn:3')==arr.find(f'BL{col}#rconn:1')]
                assert len(matches)==1,(row,col,matches)
                fn=matches[0]
                memories=[n for n in arr.blocks if n.startswith('NV_Memristor_SKY')
                          and arr.find(n+'#rconn:1')==arr.find(fn+'#rconn:1')]
                assert len(memories)==1;name=memories[0]
                assert arr.find(name+'#lconn:1')==arr.find(f'WL{row}#rconn:1')
                vals={k:float(arr.value(name,f)) for k,f in [('Linit','L_init_nm'),('Tinit','T_init_K'),('Tamb','Tamb_K')]}
                cells.append(instance(f'XR{row}C{col}',[f'WL{row}',f'SL{row}',f'BL{col}','VSS'],'cell_1t1r',**vals))
                cell_audit.append(dict(row=row,column=col,slx_name=name,**vals))
        unit('array_8x16',[f'WL{i}' for i in range(8)]+[f'SL{i}' for i in range(8)]+[f'BL{i}' for i in range(16)]+['VSS'],cells)
    # Eight-device PMOS-input two-stage op-amp, not an ideal/bipolar amplifier.
    unit('opamp1v8',['INP','INN','OUT','VDD','VSS'],[
        mos('XM1',['N1','INN','TAIL','VDD'],'p',20,1,family='01v8'),
        mos('XM2',['N2','INP','TAIL','VDD'],'p',20,1,family='01v8'),
        mos('XM3',['N1','N1','VSS','VSS'],'n',10,1,family='01v8'),
        mos('XM4',['N2','N1','VSS','VSS'],'n',10,1,family='01v8'),
        mos('XM5',['TAIL','BIAS','VDD','VDD'],'p',14,1,family='01v8'),
        mos('XM6',['OUT','N2','VSS','VSS'],'n',10,1,1,family='01v8'),
        mos('XM7',['OUT','BIAS','VDD','VDD'],'p',7,1,1,family='01v8'),
        mos('XM8',['BIAS','BIAS','VDD','VDD'],'p',7,1,family='01v8'),
        dev('r','RBIAS',['BIAS','VSS'],value='220k'),dev('c','CC',['N2','OUT'],value='50f')])
    unit('column_readout',['BL','REF','INHIBIT','BIAS','POL','CTRL','ENABLE','SENSE','BIT','VDD','VREAD','VSS'],[
        instance('XPOLARITY',['LOAD','BIAS','ROUTE','POL','VDD','VSS'],'mux2'),
        instance('XMUX',['ROUTE','INHIBIT','BL','CTRL','VDD','VSS'],'mux2'),
        dev('r','RLOAD',['LOAD','VSS'],value='10k'),
        instance('XAMP',['BL','REF','SENSE','VREAD','VSS'],'opamp1v8'),
        instance('XBIT',['SENSE','ENABLE','BIT','VREAD','VSS'],'logic_bridge')])
    # Keep the 33 independent converter filters and ideal output drive behavior.
    unit('driver_filter',['IN','OUT','VSS'],[
        dev('b','BCMD',['CMD','VSS'],value='{GAIN*V(IN,VSS)}'),
        dev('r','RF',['CMD','FILT'],value='1k'),
        dev('c','CF',['FILT','VSS'],value='{TAU/1k}'),
        dev('e','EBUF',['OUT','VSS','FILT','VSS'],value='1')],dict(GAIN=1,TAU='1u'))
    d=[instance('XWLDRIVE',['WL','BIAS','VSS'],'driver_filter',GAIN=1,TAU='1u'),
       instance('XPOLDRIVE',['FORWARD','POL','VSS'],'driver_filter',GAIN=3.3,TAU='1u'),
       instance('XTEPOL',['BIAS','VSS','TEBUS','POL','VDD','VSS'],'mux2',DRIVE=16)]
    for r in range(8):
        d+=[instance(f'XGATE{r}',[f'SL{r}',f'GATE{r}','VSS'],'driver_filter',GAIN=3.3,TAU='1u'),
            instance(f'XROWCTRL{r}',[f'SL{r}',f'ROWCTRL{r}','VSS'],'driver_filter',GAIN=3.3,TAU='1u'),
            instance(f'XROW{r}',['TEBUS','VSS',f'WORD{r}',f'ROWCTRL{r}','VDD','VSS'],'mux2',DRIVE=16)]
    d.append(instance('XARRAY',[f'WORD{r}' for r in range(8)]+[f'GATE{r}' for r in range(8)]+[f'BL{c}' for c in range(16)]+['VSS'],'array_8x16'))
    for c in range(16):
        d+=[instance(f'XCOLCTRL{c}',[f'EN{c}',f'COLCTRL{c}','VSS'],'driver_filter',GAIN=3.3,TAU='1u'),
            instance(f'XCOL{c}',[f'BL{c}','REF','TEBUS','BIAS','POL',f'COLCTRL{c}',f'EN{c}',f'SENSE{c}',f'READ{c}','VDD','VREAD','VSS'],'column_readout')]
    d+=[dev('r','RREF',['BIAS','REF'],value='240k'),dev('r','RREFLOAD',['REF','VSS'],value='10k'),dev('c','CINHIBIT',['TEBUS','VSS'],value='1p')]
    for c in range(16):
        dest=('EXC' if c%2==0 else 'INH')+str(c//2)
        d.append(dev('e',f'E{dest}',[dest,'VSS',f'READ{c}','VSS'],value='1'))
    ports=['WL','FORWARD']+[f'SL{r}' for r in range(8)]+[f'EN{c}' for c in range(16)]+['VDD','VREAD','VSS']+[f'SENSE{c}' for c in range(16)]+[f'READ{c}' for c in range(16)]+[f'EXC{i}' for i in range(8)]+[f'INH{i}' for i in range(8)]
    unit('SKY130_8x16',ports,d)
    return cell_audit


def wired_opamp():
    u=UNITS['opamp1v8']
    sh=Sheet('SKY130 PMOS-input op-amp / open-loop comparator',
             'SKY130 01v8 devices. VDD = 1.8 V, CC = 50 fF. Continuous open-loop readout; no output latch.')
    sh.text+='L 4 -100 -160 1250 -160 {}\nL 4 1250 -160 1250 850 {}\nL 4 1250 850 -100 850 {}\nL 4 -100 850 -100 -160 {}\n'
    positions=[(300,400),(600,400),(300,600),(600,600),(450,180),(950,600),(950,180),(100,180),(120,500),(800,350)]
    for d,(x,y) in zip(u['devices'],positions):sh.component(d,x,y,labels=False)
    def wire(points,net):
        for (x,y),(xx,yy) in zip(points,points[1:]):sh.text+=f'N {x} {y} {xx} {yy} {{lab={net}}}\n'
    # Supply rails, tail current source, PMOS differential pair and NMOS mirror.
    wire([(120,100),(970,100)],'VDD')
    for x in [120,470,970]:wire([(x,100),(x,150)],'VDD')
    wire([(120,700),(970,700)],'VSS')
    wire([(120,530),(120,700)],'VSS')
    for x in [320,620,970]:wire([(x,630),(x,700)],'VSS')
    wire([(470,210),(470,300)],'TAIL');wire([(320,300),(620,300)],'TAIL')
    wire([(320,300),(320,370)],'TAIL');wire([(620,300),(620,370)],'TAIL')
    wire([(320,430),(320,570)],'N1');wire([(620,430),(620,570)],'N2')
    wire([(320,500),(250,500),(250,600),(280,600)],'N1')
    wire([(250,550),(550,550),(550,600),(580,600)],'N1')
    wire([(620,500),(800,500),(800,600),(930,600)],'N2')
    # Bias diode and resistor drive both PMOS current sources.
    wire([(120,210),(120,470)],'BIAS')
    wire([(80,180),(60,180),(60,240),(120,240)],'BIAS')
    wire([(120,240),(400,240)],'BIAS');wire([(830,180),(930,180)],'BIAS');sh.label(830,180,'BIAS')
    wire([(400,240),(400,180),(430,180)],'BIAS')
    wire([(970,210),(970,570)],'OUT');wire([(970,400),(1120,400)],'OUT')
    # Miller capacitor connects the first-stage output to the final output.
    wire([(620,500),(730,500),(730,280),(800,280),(800,320)],'N2')
    wire([(800,380),(800,400),(970,400)],'OUT')
    # Body terminals and input/output labels are deliberately explicit.
    for x,y,net in [(120,180,'VDD'),(470,180,'VDD'),(970,180,'VDD'),(320,400,'VDD'),(620,400,'VDD'),(320,600,'VSS'),(620,600,'VSS'),(970,600,'VSS')]:
        wire([(x,y),(x+100,y)],net);sh.label(x+100,y,net)
    wire([(180,400),(280,400)],'INN');sh.label(180,400,'INN')
    wire([(480,400),(580,400)],'INP');sh.label(480,400,'INP')
    sh.label(1120,400,'OUT');sh.label(120,100,'VDD');sh.label(120,700,'VSS')
    for x,y,n in [(320,500,'N1'),(620,500,'N2'),(470,300,'TAIL'),(120,240,'BIAS')]:sh.label(x,y,n)
    for i,port in enumerate(u['ports']):sh.text+=f'C {{devices/iopin.sym}} {50+i*220} 790 0 0 {{name=p{i+1} lab={port}}}\n'
    sh.write('opamp1v8')


def schematic_units():
    primitive_symbols()
    symbol('reram_slx_continuous',['TE','BE','VSS'],dict(Linit=3.3,Tinit=300,Tamb=300),True,'ReRAM: SLX equations')
    symbol('logic_bridge',['SENSE','ENABLE','BIT','VDD','VSS'],primitive=True,description='Behavioural logic bridge')
    for name,u in UNITS.items():symbol(name,u['ports'],u['params'])
    for name,u in UNITS.items():
        sub='5 V SKY130 MOS families; supply and control high 3.3 V.'
        if name=='array_8x16':sub='Physical 8 x 16 1T1R cells. WL top electrode; SL NMOS gate; BL NMOS source.'
        if name=='opamp1v8':sub='PMOS input pair, NMOS mirror load, second gain stage. Open-loop comparator candidate.'
        if name=='SKY130_8x16':sub='One transistor-level op-amp per column. Inputs SL/EN: 0/1 V logic representations. Sense: physical volts.'
        sh=Sheet(name,sub)
        for i,d in enumerate(u['devices']):
            if name=='array_8x16':
                row=i//16;col=i%16;x=100+col*400;y=150+row*240
                if row==0:sh.text+=f'T {{BL{col}: {"EI"[col%2]} / {["OL","N1","N2","N3","N6","N5","N4","OR"][col//2]}}} {x-65} 15 0 0 0.32 0.32 {{}}\n'
                if col==0:sh.text+=f'T {{Row {row}: {["aL","N1","N2","N3","N6","N5","N4","aR"][row]}}} -150 {y-60} 0 0 0.32 0.32 {{}}\n'
            elif name=='SKY130_8x16':
                # Functional groups, with the large array symbol in its own area.
                if d['name']=='XARRAY':x,y=4000,650
                elif d['name'].startswith('XROW') and not d['name'].startswith('XROWCTRL'):
                    r=int(d['name'][4:]);x=200+(r%4)*600;y=200+(r//4)*320
                elif d['name'].startswith('XCOL') and not d['name'].startswith('XCOLCTRL'):
                    c=int(d['name'][4:]);x=200+(c%4)*600;y=1900+(c//4)*430
                elif d['name'].startswith('XGATE') or d['name'].startswith('XROWCTRL') or d['name'] in ('XWLDRIVE','XPOLDRIVE') or d['name'].startswith('XCOLCTRL'):
                    filters=[x for x in u['devices'] if x['kind']=='x' and x['model']=='driver_filter'];j=filters.index(d)
                    x=200+(j%6)*600;y=900+(j//6)*150
                elif d['name']=='XTEPOL':x,y=3100,300
                else:
                    rest=[x for x in u['devices'] if x['kind']!='x'];j=rest.index(d)
                    x=3100+(j%3)*500;y=1900+(j//3)*180
            else:
                width=600;cols=3 if name in ('mux2','opamp1v8') else 2
                x=150+(i%cols)*width;y=180+(i//cols)*280
            sh.component(d,x,y)
        bottom=2200 if name=='array_8x16' else 3800 if name=='SKY130_8x16' else 1600 if name=='opamp1v8' else 600 if name=='cell_1t1r' else 850
        sh.ports(u['ports'],bottom)
        right=6600 if name=='array_8x16' else 5000 if name=='SKY130_8x16' else 1200 if name in ('cell_1t1r','driver_filter') else 1900
        low=bottom+250 if name!='SKY130_8x16' else 4300
        sh.text+=f'L 4 -220 -170 {right} -170 {{}}\nL 4 {right} -170 {right} {low} {{}}\nL 4 {right} {low} -220 {low} {{}}\nL 4 -220 {low} -220 -170 {{}}\n'
        sh.write(name)
    wired_opamp()


def write_models():
    text='* Actual installed SKY130B TT, 300 K. Monte Carlo switches disabled.\n.param mc_mm_switch=0 mc_pr_switch=0\n'
    for f in ['nfet_g5v0d10v5','pfet_g5v0d10v5','nfet_01v8','pfet_01v8']:text+=f'.param sky130_fd_pr__{f}__dlc_rotweak=0\n'
    text+=f'.include {PDK}/libs.tech/ngspice/parameters/lod.spice\n'
    for f in ['nfet_g5v0d10v5','pfet_g5v0d10v5','nfet_01v8','pfet_01v8']:
        for suffix in ['tt','mismatch']:text+=f'.include {PDK}/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__{f}__{suffix}.corner.spice\n'
    text+='.option scale=1e-6 reltol=1e-5 abstol=1e-13 vntol=1e-7 method=gear\n.temp 26.85\n'
    (HERE/'pdk_models.spice').write_text(text)
    # Read model and state equations ported from NV_Memristor_SKY.slx.
    # Units: lf is nm, th is K; no cell current or voltage stand-in resistors.
    model='''* Copyright 2020 The SkyWater PDK Authors (underlying equations), Apache-2.0.
* Continuous ngspice adaptation of EDF NV_Memristor_SKY.slx.
* DELIBERATE boundary: terminal voltage is continuous; Simulink Delay blocks omitted.
* 10 kohm effective resistance floor retained. Saved L/T/Tamb passed per cell.
.func slx_a(ll) {6.140e-5*exp(-(5e-9-ll*1e-9)/(5e-9-4.7249e-9))}
.func slx_ratio(z) {abs(z)<1e-4 ? 1-z*z/6+7*z*z*z*z/360 : z/sinh(z+1e-30)}
.func slx_r(vv,ll) {(0.430/slx_a(ll))*slx_ratio(vv/0.430)}
.func slx_win(y) {(2/(1+exp(-y/.01))-1)*(y/.01)*(y/.01)/(1+(y/.01)*(y/.01))}
.func slx_field(vv,ll) {(16.5-1.25*pow(5-ll,3))*.05*vv}
.func slx_dl(vv,ll,tt) {150e9*(slx_win(4.9-ll)*exp((-1.501+slx_field(vv,ll))/(1.380649e-23*tt/1.602176634e-19))-slx_win(ll-3.3)*exp((-1.500-slx_field(vv,ll))/(1.380649e-23*tt/1.602176634e-19)))}
.subckt reram_slx_continuous TE BE VSS Linit=3.3 Tinit=300 Tamb=300
BCELL TE BE I=V(TE,BE)/max(1e4,slx_r(V(TE,BE),V(lf,VSS)))
* Numerical state only: nm/s rate represented as voltage, not a physical net.
* XSPICE int enforces state bounds with anti-windup and truncation checking.
BLRATE VSS lrate I=1e-9*(time>0 ? (slx_dl(V(TE,BE),V(lf,VSS),max(1,V(th,VSS)))) : 0)
RLRATE lrate VSS 1g
ALSTATE %vd(lrate VSS) %vd(lf VSS) lint
.model lint int(gain=1 out_ic={Linit} out_lower_limit=3.3 out_upper_limit=4.9 limit_range=1e-9)
VAMB ambient VSS {Tamb}
CTH th VSS 3.1825e-16 IC={Tinit}
RTH th ambient 722702.278083
* SLX state heating uses unfloored equation current, as does its MATLAB function.
BHEAT VSS th I=abs(V(TE,BE)*V(TE,BE)/slx_r(V(TE,BE),V(lf,VSS)))
.ends reram_slx_continuous

* Simulation interface only: 0/1 V represents boolean, not an on-chip digital gate.
* Decision uses mid-supply threshold because the new op-amp is unipolar.
.subckt logic_bridge SENSE ENABLE BIT VDD VSS
BBIT BIT VSS V=(V(ENABLE,VSS)>.5 && V(SENSE,VSS)>.5*V(VDD,VSS) ? 1 : 0)
.ends logic_bridge
'''
    (HERE/'behavioural_models.spice').write_text(model)
    for name,u in UNITS.items():
        text=f'.subckt {name} '+ ' '.join(u['ports'])+''.join(f' {k}={v}' for k,v in u['params'].items())+'\n'
        text+='\n'.join(spice(d) for d in u['devices'])+f'\n.ends {name}\n'
        (HERE/f'{name}.spice').write_text(text)
    # Child definitions precede parents; no behavioral ideal amplifier is used.
    library='* Generated design hierarchy. Op-amps are actual SKY130 transistors.\n.include behavioural_models.spice\n'
    library+=''.join(f'.include {n}.spice\n' for n in UNITS)
    (HERE/'design.spice').write_text(library)


def testbench():
    sh=Sheet('SKY130 8x16 - review / read testbench','SKY130B: routing/selectors 3.3 V; 01v8 comparators 1.8 V, CC 50 fF. WL read command 0.5 V.')
    top=UNITS['SKY130_8x16'];nets=[]
    for p in top['ports']:nets.append('0' if p=='VSS' else p)
    sh.component(instance('XDUT',nets,'SKY130_8x16'),850,1050)
    sources=[dev('v','VDD',['VDD','0'],value='3.3'),dev('v','VREAD',['VREAD','0'],value='1.8'),dev('v','VWL',['WL','0'],value='PULSE(0 .5 20u 100n 100n 50u 100u)'),dev('v','VFORWARD',['FORWARD','0'],value='1')]
    sources += [dev('v',f'VSL{r}',[f'SL{r}','0'],value='1' if r==0 else '0') for r in range(8)]
    sources += [dev('v',f'VEN{c}',[f'EN{c}','0'],value='1') for c in range(16)]
    for i,d in enumerate(sources):sh.component(d,100+(i%4)*350,2200+(i//4)*180)
    design='/foss/designs/hardware/analog/sky130_8x16'
    code=f'.include {design}/pdk_models.spice\n.include {design}/behavioural_models.spice\n.control\nsave v(WL) v(SENSE0) v(READ0) v(EXC0)\ntran 100n 80u 0 100n\nwrite /foss/designs/build/sky130_xschem/review.raw\n.endc'
    sh.text+=f'C {{devices/code_shown.sym}} 0 3700 0 0 {{name=SIMULATION only_toplevel=true value="{prop(code)}"}}\n'
    sh.write('tb_read')
    # Standalone deck is checked against xschem output, not used as a hidden schematic substitute.
    deck='* Read testbench: 128 actual 1T1R cells; saved states, row0 selected.\n.include pdk_models.spice\n.include design.spice\n'
    deck+='\n'.join(spice(d) for d in sources)+'\n'+spice(instance('XDUT',nets,'SKY130_8x16'))+'\n'
    deck+='''.control
save v(WL) v(XDUT.BIAS) v(XDUT.REF) v(XDUT.PARK) v(SENSE0) v(READ0) v(EXC0) v(XDUT.BL0)
tran 100n 80u 0 100n
set wr_singlescale
set wr_vecnames
wrdata /foss/designs/build/sky130_xschem/read_all_hrs.csv v(XDUT.BIAS) v(XDUT.REF) v(XDUT.BL0) v(SENSE0) v(READ0)
quit
.endc
.end
'''
    (HERE/'tb_read.spice').write_text(deck)


def build():
    HERE.mkdir(exist_ok=True);(HERE/'netlist').mkdir(exist_ok=True)
    cell_audit=units_from_source();schematic_units();write_models();testbench()
    # Draw visible signal buses and device paths after creating the symbols.
    # The independent native-netlist check verifies that presentation changes
    # preserve every connection and geometry.
    import draw_wired
    draw_wired.b=sys.modules[__name__]
    draw_wired.draw()
    (HERE/'xschemrc').write_text(f'''source {PDK}/libs.tech/xschem/xschemrc
append XSCHEM_LIBRARY_PATH :[file dirname [file normalize [info script]]]
set netlist_dir [file join [file dirname [file normalize [info script]]] netlist]
set simulator ngspice
''')
    audit=dict(source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),reram_source_sha256=hashlib.sha256(CELL_SOURCE.read_bytes()).hexdigest(),cells=cell_audit,units=UNITS,devices=dict(nmos='sky130_fd_pr__nfet_g5v0d10v5',pmos='sky130_fd_pr__pfet_g5v0d10v5'),intentional_changes=['one actual 8-device PMOS-input opamp per column instead of three behavioral instrumentation amplifiers','mid-supply threshold for 0/1.8 V opamp output; VREAD is the dedicated 1.8 V readout supply','separate ideal 3.3 V mux rails exposed as shared VDD/VSS pins','continuous ReRAM voltage evaluation omits Simulink numerical delay blocks','SLX 10kohm floor, filament/thermal equations and all initial states retained','XSPICE bounded integrator replaces capacitor/conditional-source approximation for the filament state','FORWARD input and seventeen additional PDK muxes provide TE/BE polarity reversal','unselected rows clamped to VSS; unselected columns driven to TEBUS for deterministic inhibit','boolean outputs represented by explicit behavioral 0/1 V bridge; E/I copies are ideal test-interface buffers'])
    audit['verification_revision']='readout1v8_cc50_m1_drive16_ref20mV'
    audit['readout']=dict(supply_V=1.8,rail='VREAD',nfet='sky130_fd_pr__nfet_01v8',pfet='sky130_fd_pr__pfet_01v8',compensation_fF=50,output_multiplicity=1,bias_resistor_ohm=220000,routing_supply_V=3.3)
    audit['intentional_changes']+=['M6/M7 output multiplicity reduced from 10 to 1 after separate loaded sizing validation; no other comparator dimensions or bias components changed','global TE polarity mux and eight row muxes use DRIVE=16 to supply sixteen columns','reference divider 240kohm/10kohm yields 20mV at 0.5V read drive; changed after preliminary mismatch failures with the original 4.95mV reference']
    (HERE/'source_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print('Built 8x16 xschem hierarchy: 128 NMOS/ReRAM cells, 41 CMOS muxes, 16 transistor opamps.')

if __name__=='__main__':build()
