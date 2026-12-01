"""Wire the repeated signal paths visibly, preserving the audited device graph."""
import build as b


def wire(sh,points,net):
    for (x,y),(xx,yy) in zip(points,points[1:]):
        sh.text+=f'N {x:g} {y:g} {xx:g} {yy:g} {{lab={net}}}\n'


def port(sh,x,y,net):
    sh.n+=1
    sh.text+=f'C {{devices/iopin.sym}} {x:g} {y:g} 0 0 {{name=port{sh.n} lab={net}}}\n'


def note(sh,x,y,text):sh.text+=f'T {{{text}}} {x} {y} 0 0 0.26 0.26 {{}}\n'


def finish(sh,name,right,bottom):
    sh.text+=f'L 4 -100 -180 {right} -180 {{}}\nL 4 {right} -180 {right} {bottom} {{}}\nL 4 {right} {bottom} -100 {bottom} {{}}\nL 4 -100 {bottom} -100 -180 {{}}\n'
    sh.write(name)


def component(sh,d,x,y,rot=0):
    start=len(sh.text);sh.component(d,x,y,labels=False)
    if rot:sh.text=sh.text[:start]+sh.text[start:].replace(f' {x:g} {y:g} 0 0 ',f' {x:g} {y:g} {rot} 0 ',1)


def cell():
    sh=b.Sheet('One 1T1R cell: follow the wires','TE = WL; ReRAM BE = internal D; NMOS source = column BL. Body is tied to VSS.')
    u=b.UNITS['cell_1t1r']
    component(sh,u['devices'][0],300,180);component(sh,u['devices'][1],300,420)
    wire(sh,[(70,165),(190,165)],'WL');port(sh,70,165,'WL')
    wire(sh,[(190,195),(160,195),(160,320),(320,320),(320,390)],'D');sh.label(320,340,'D')
    wire(sh,[(70,420),(280,420)],'SL');port(sh,70,420,'SL')
    wire(sh,[(320,450),(320,540),(620,540)],'BL');port(sh,620,540,'BL')
    wire(sh,[(410,165),(500,165)],'VSS');sh.label(500,165,'VSS')
    wire(sh,[(320,420),(500,420)],'VSS');sh.label(500,420,'VSS');port(sh,70,620,'VSS')
    note(sh,70,690,'Forward write/read: TE > BE. Erase: BE > TE. SL is only the selector gate.')
    finish(sh,'cell_1t1r',1500,780)


def mux():
    sh=b.Sheet('Analogue 2:1 mux / demux: two transmission gates','CTLR = 3.3 V selects IN0. CTLR = 0 V selects IN1. Both signal directions are supported.')
    note(sh,30,0,'NMOS W/L = 10/0.5 um; PMOS = 7/0.5 um. All multiplicities = DRIVE: 1 per column, 16 on shared TE/rows.')
    ds={d['name']:d for d in b.UNITS['mux2']['devices']}
    for n,x,y,r in [('XM1',450,520,3),('XM4',450,180,1),('XM2',450,1220,3),('XM5',450,880,1),('XM3',1100,900,0),('XM6',1100,500,0)]:
        start=len(sh.text);component(sh,ds[n],x,y,r)
        sh.text=sh.text[:-2]+' hide_texts=true}\n'
        note(sh,x+45,y-40,n+' ('+('NMOS' if ds[n]['kind']=='n' else 'PMOS')+')')
    for row,net in [(0,'IN0'),(1,'IN1')]:
        top=200+row*700;bottom=500+row*700
        wire(sh,[(150,(top+bottom)/2),(350,(top+bottom)/2),(350,top),(420,top)],net)
        wire(sh,[(350,(top+bottom)/2),(350,bottom),(420,bottom)],net);port(sh,150,(top+bottom)/2,net)
        wire(sh,[(480,top),(550,top),(550,bottom),(480,bottom)],'OUT')
        wire(sh,[(550,(top+bottom)/2),(800,(top+bottom)/2)],'OUT')
    wire(sh,[(800,350),(800,1050)],'OUT');wire(sh,[(800,700),(900,700)],'OUT');port(sh,900,700,'OUT')
    for x,y,n in [(450,160,'N7'),(450,540,'CTLR'),(450,860,'CTLR'),(450,1240,'N7')]:
        dy=-50 if y in [160,860] else 50;wire(sh,[(x,y),(x,y+dy)],n);sh.label(x,y+dy,n)
    for x,y,n in [(450,200,'VDD'),(450,500,'VSS'),(450,900,'VDD'),(450,1200,'VSS')]:
        dy=40 if n=='VDD' else -40
        wire(sh,[(x,y),(x,y+dy),(x-80,y+dy)],n);sh.label(x-80,y+dy,n)
    wire(sh,[(1120,530),(1120,870)],'N7');sh.label(1120,700,'N7')
    wire(sh,[(1080,500),(1000,500),(1000,900),(1080,900)],'CTLR');wire(sh,[(1000,700),(940,700),(940,800)],'CTLR');port(sh,940,800,'CTLR')
    wire(sh,[(1120,470),(1120,400)],'VDD');port(sh,1120,400,'VDD')
    wire(sh,[(1120,930),(1120,1000)],'VSS');port(sh,1120,1000,'VSS')
    for x,y,n in [(1120,500,'VDD'),(1120,900,'VSS')]:wire(sh,[(x,y),(x+80,y)],n);sh.label(x+80,y,n)
    note(sh,920,1150,'The inverter produces N7 = NOT CTLR.\nPower/body labels are shared rails.')
    finish(sh,'mux2',1550,1400)


def column():
    sh=b.Sheet('Column path: select, inhibit, read and erase','Forward: BL goes to the 10k read load. Reverse: BL goes to BIAS. Disabled: BL follows INHIBIT = selected TE voltage.')
    ds={d['name']:d for d in b.UNITS['column_readout']['devices']}
    for n,x,y in [('XPOLARITY',300,250),('XMUX',600,380),('RLOAD',100,600),('XAMP',1050,480),('XBIT',1500,600)]:component(sh,ds[n],x,y)
    wire(sh,[(190,220),(50,220),(50,540),(100,540),(100,570)],'LOAD')
    sh.label(100,540,'LOAD')
    wire(sh,[(100,630),(100,700)],'VSS');port(sh,100,700,'VSS')
    wire(sh,[(190,250),(70,250)],'BIAS');port(sh,70,250,'BIAS')
    wire(sh,[(190,280),(150,280),(150,320),(450,320),(450,350),(490,350)],'ROUTE')
    sh.label(450,320,'ROUTE')
    wire(sh,[(490,380),(350,380)],'INHIBIT');port(sh,350,380,'INHIBIT')
    wire(sh,[(490,410),(470,410),(470,510),(800,510),(800,450),(940,450)],'BL');port(sh,800,510,'BL')
    wire(sh,[(940,480),(850,480)],'REF');port(sh,850,480,'REF')
    wire(sh,[(940,510),(920,510),(920,600),(1250,600),(1250,570),(1390,570)],'SENSE');port(sh,1100,600,'SENSE')
    wire(sh,[(1390,600),(1350,600),(1350,660),(1250,660)],'ENABLE');port(sh,1250,660,'ENABLE')
    wire(sh,[(1390,630),(1390,750),(1700,750)],'BIT');port(sh,1700,750,'BIT')
    for x,y,n in [(410,220,'POL'),(710,350,'CTRL')]:wire(sh,[(x,y),(x+60,y)],n);port(sh,x+60,y,n)
    # Power rails are the only repeated labels around the signal chain.
    for x,y,n in [(410,250,'VDD'),(410,280,'VSS'),(710,380,'VDD'),(710,410,'VSS'),(1160,450,'VREAD'),(1160,480,'VSS'),(1610,570,'VREAD'),(1610,600,'VSS')]:
        wire(sh,[(x,y),(x+45,y)],n);sh.label(x+45,y,n)
    port(sh,70,800,'VDD')
    port(sh,350,800,'VREAD')
    note(sh,70,880,'SENSE is the transistor op-amp output. BIT is a simulation-only logic decision. Sample only during forward READ.')
    finish(sh,'column_readout',2100,1000)


def array():
    sh=b.Sheet('8 x 16 array: visible word, selector and bit-line buses','Horizontal WL = cell TE; horizontal SL = selector gates; vertical BL = selector sources. Crossings without a dot are not junctions.')
    for r in range(8):
        y=300+r*280
        wire(sh,[(30,y-100),(6500,y-100)],f'WL{r}');port(sh,30,y-100,f'WL{r}')
        wire(sh,[(30,y+120),(6500,y+120)],f'SL{r}');port(sh,30,y+120,f'SL{r}')
        for c in range(16):
            x=300+c*400;d=b.UNITS['array_8x16']['devices'][r*16+c]
            component(sh,d,x,y)
            wire(sh,[(x-110,y-15),(x-150,y-15),(x-150,y-100)],f'WL{r}')
            wire(sh,[(x-110,y+15),(x-130,y+15),(x-130,y+120)],f'SL{r}')
            wire(sh,[(x+110,y-15),(x+160,y-15)],f'BL{c}')
            wire(sh,[(x+110,y+15),(x+135,y+15)],'VSS');sh.label(x+135,y+15,'VSS')
    for c in range(16):
        x=460+c*400;wire(sh,[(x,100),(x,2450)],f'BL{c}');port(sh,x,100,f'BL{c}')
    port(sh,30,2500,'VSS');finish(sh,'array_8x16',6800,2600)


def draw():
    cell();mux();column();array()
