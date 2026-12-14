"""Exploratory SKY130B device layout for inspection; not accepted area evidence."""
import os
from pathlib import Path
import hashlib,json,math,re,shutil
import klayout.db as p
ROOT=Path('/foss/designs')
OUT=Path(os.environ.get('EDF_LAYOUT_OUTPUT',str(ROOT/'build/layout_review_m1_compact_20261214')))
SRC=ROOT/'hardware/analog/sky130_8x16'
ly=p.Layout();ly.dbu=.001
for f in sorted((OUT/'primitives').glob('*.gds')):ly.read(str(f))
ly.read(str(OUT/'sky130_fd_pr_reram__reram_cell.gds'))
ly.cell('sky130_fd_pr_reram__reram_cell').name='RRAM_GEOMETRY_PUBLISHED'
D=ly.dbu
L={name:ly.layer(a,b) for name,a,b in [('li',67,20),('mcon',67,44),('m1',68,20),('v1',68,44),('m2',69,20),('v2',69,44),('m3',70,20),('v3',70,44),('m4',71,20),('note',999,0),('outline',999,1),('lrs',999,2),('pending',999,3)]}
def box(c,l,x1,y1,x2,y2):c.shapes(L[l]).insert(p.DBox(x1,y1,x2,y2))
def wire(c,l,points,w=.4):
 c.shapes(L[l]).insert(p.DPath([p.DPoint(x,y) for x,y in points],w))
def text(c,s,x,y,l='note',height=1):
 t=p.DText(s,p.DTrans(float(x),float(y)));t.size=height;c.shapes(L[l]).insert(t)
def inst(c,child,x,y,rot=0):
 ch=ly.cell(child) if isinstance(child,str) else child
 return c.insert(p.DCellInstArray(ch.cell_index(),p.DTrans(rot,False,x,y)))
def pin(c,name,x,y,layer='m3',port=True):
 num={'m1':68,'m2':69,'m3':70,'m4':71}[layer]
 box(c,layer,x-.3,y-.3,x+.3,y+.3)
 c.shapes(ly.layer(num,20)).insert(p.DText(name,p.DTrans(float(x),float(y))))
 if port:
  c.shapes(ly.layer(num,16)).insert(p.DBox(x-.3,y-.3,x+.3,y+.3))
  c.shapes(ly.layer(num,16)).insert(p.DText(name,p.DTrans(float(x),float(y))))
def via(c,n,x,y):
 if n==0:
  box(c,'li',x-.15,y-.15,x+.15,y+.15)
  box(c,'mcon',x-.085,y-.085,x+.085,y+.085)
  box(c,'m1',x-.17,y-.17,x+.17,y+.17)
 else:
  a,b={1:('m1','m2'),2:('m2','m3'),3:('m3','m4')}[n]
  for l in (a,b):
   half=.3 if l=='m3' else .2
   box(c,l,x-half,y-half,x+half,y+half)
  cut={1:.15,2:.2,3:.2}[n]
  box(c,'v'+str(n),x-cut/2,y-cut/2,x+cut/2,y+cut/2)
inv=json.loads((OUT/'primitive_inventory.json').read_text())
def ports(name):return {x['text']:(x['x'],x['y']) for x in inv[name]['texts']}
# Comparator: derive multiplicity and repack the actual devices and passives.
amp=(SRC/"opamp1v8.spice").read_text()
mults={n:int(re.search(rf"^{n} .*?\bm=(\d+)",amp,re.M|re.I)[1]) for n in ("XM6","XM7")}
nmos=6+sum(mults.values())
mos_pitch=4.5
m6_x=4+6*mos_pitch
m7_x=m6_x+mults['XM6']*mos_pitch
last_mos_x=m7_x+(mults['XM7']-1)*mos_pitch
res_x=last_mos_x+28
cap_x=res_x+31.5
rail_right=cap_x+5
bank_pitch_x=rail_right+6
bank_pitch_y=50
comp=ly.create_cell('DIANA_COMPARATOR_DRAFT')
placements=[]
def dev(name,primitive,x,nets,copy=0):
 inst(comp,primitive,x,0)
 placements.append({'instance':name,'copy':copy,'primitive':primitive,'x_um':x,'y_um':0,'nets':nets})
 for terminal,(px,py) in ports(primitive).items():
  net=nets[terminal]; xx=x+px
  if terminal=='B':via(comp,0,xx,py)
  via(comp,1,xx,py)
  rail=rails[net]
  wire(comp,'m2',[(xx,py),(xx,rail)])
  via(comp,2,xx,rail)
rails={s:14+2*i for i,s in enumerate(['INP','INN','N1','N2','TAIL','BIAS','OUT'])}
rails.update(VDD=-14,VSS=-16)
for name,y in rails.items():
 wire(comp,'m3',[(0,y),(rail_right,y)],.6)
 pin(comp,name,0,y,port=name in ('INP','INN','OUT','VDD','VSS'))
# D, G, S, B connections from opamp1v8.spice.
for name,prim,x,nodes in [
 ('XM1','p20_l1',4,('N1','INN','TAIL','VDD')),
 ('XM2','p20_l1',8.5,('N2','INP','TAIL','VDD')),
 ('XM3','n10_l1',13,('N1','N1','VSS','VSS')),
 ('XM4','n10_l1',17.5,('N2','N1','VSS','VSS')),
 ('XM5','p14_l1',22,('TAIL','BIAS','VDD','VDD')),
 ('XM8','p7_l1',26.5,('BIAS','BIAS','VDD','VDD'))]:dev(name,prim,x,dict(zip('DGSB',nodes)))
for i in range(mults['XM6']):
 dev('XM6','n10_l1',m6_x+mos_pitch*i,dict(zip('DGSB',('OUT','N2','VSS','VSS'))),i)
for i in range(mults['XM7']):
 dev('XM7','p7_l1',m7_x+mos_pitch*i,dict(zip('DGSB',('OUT','BIAS','VDD','VDD'))),i)
# RBIAS physical candidate: nominal xhigh-poly, rotated to keep terminal tracks apart.
inst(comp,'r220k',res_x,0,1)
for term,(x,y) in ports('r220k').items():
 xx=res_x-y; yy=x; net={'R1':'BIAS','R2':'VSS','B':'VSS'}[term]
 if term=='B':via(comp,0,xx,yy)
 via(comp,1,xx,yy);wire(comp,'m2',[(xx,yy),(xx,rails[net])]);via(comp,2,xx,rails[net])
# C1/C2 have M3 access pads in the generated MIM primitive.
inst(comp,'c50f',cap_x,0)
for term,(x,y) in ports('c50f').items():
 net={'C1':'N2','C2':'OUT'}[term];xx=cap_x+x
 if term=='C1':
  # Reach the top M4 electrode outside the underlying M3 bottom plate.
  wire(comp,'m4',[(xx,y),(cap_x-5.5,y)])
  xx=cap_x-5.5;via(comp,3,xx,y)
 via(comp,2,xx,y);wire(comp,'m2',[(xx,y),(xx,rails[net])]);via(comp,2,xx,rails[net])
text(comp,'ROUTED DRAFT / NOT DRC-LVS SIGNED OFF',0,40)
text(comp,'XM1 XM2: W20 L1 | XM3 XM4: W10 L1 | XM5: W14 L1 | XM8: W7 L1',0,37)
text(comp,f"XM6: {mults['XM6']} x W10/L1 | XM7: {mults['XM7']} x W7/L1 | RBIAS ~220k | CC ~50fF",0,-24)
# Array: source PCell selector + published ReRAM on its drain landing.
rr='RRAM_GEOMETRY_PUBLISHED'
unit=ly.create_cell('DIANA_1T1R_DRAFT')
inst(unit,'n10_l05_hv',0,0)
inst(unit,rr,-.395,0)
# Enclose the published ReRAM marker with the installed technology's metals.
box(unit,'m1',-.595,-.2,-.195,.2)
box(unit,'m2',-.595,-.2,-.195,.2)
# BE is met1 and TE is met2 in the published cell. Do not add a via1 across it.
wire(unit,'m2',[(-.395,0),(-.395,7)])
via(unit,2,-.395,7)
wire(unit,'m1',[(0,5.275),(0,5.8),(-1,5.8)],.34)
for n in (1,2,3):via(unit,n,-1,5.8)
via(unit,1,.395,0)
via(unit,0,0,-5.965)
wire(unit,'m1',[(0,-5.965),(1.8,-5.965)])
# The array uses M2 bitlines, M3 row bias and M4 selector-gate lines.
arr=ly.create_cell('DIANA_CROSSBAR_8X16_DRAFT')
for r in range(8):
 y=r*16
 wire(arr,'m3',[(-6,y+7),(79,y+7)],.6);pin(arr,f'WORD{r}',-6,y+7)
 wire(arr,'m4',[(-6,y+5.8),(79,y+5.8)],.6);pin(arr,f'GATE{r}',-6,y+5.8,'m4')
 for col in range(16):inst(arr,unit,col*5,y)
for col in range(16):
 x=col*5
 wire(arr,'m2',[(x+.395,-10),(x+.395,123)],.4);pin(arr,f'BL{col}',x+.395,-10,'m2')
 wire(arr,'m1',[(x+1.8,-8),(x+1.8,120)],.5)
wire(arr,'m1',[(1.8,-8),(76.8,-8)],.6);pin(arr,'VSS',1.8,-8,'m1')
text(arr,'8 x 16: 128 SELECTORS + 128 PUBLISHED ReRAM CELLS',-6,130)
text(arr,'ROUTED DRAFT / NOT DRC-LVS SIGNED OFF',-6,127)
# Muxes: PDK geometry and full multiplicities, with routing explicitly outstanding.
def mux(name,m):
 c=ly.create_cell(name)
 for row,prim in enumerate(['n10_l05_hv']*3+['p7_l05_hv']*3):
  for i in range(m):inst(c,prim,i*5,row*16)
 text(c,f'{6*m} MOS: DRIVE={m}; INTERCONNECT NOT ROUTED',-2,89)
 return c
mx1=mux('MUX_DRIVE1_UNROUTED',1); mx16=mux('MUX_DRIVE16_UNROUTED',16)
# Bank view to inspect all 16 readout amplifiers at a reasonable aspect ratio.
bank=ly.create_cell('DIANA_COMPARATOR_BANK16_DRAFT')
for i in range(16):
 x=(i%4)*bank_pitch_x;y=(i//4)*bank_pitch_y
 inst(bank,comp,x,y);text(bank,f'COMPARATOR {i}',x,y+45)
text(bank,'16 x comparator placement; bank distribution wiring pending',0,3*bank_pitch_y+45)
# Entire existing analogue transistor hierarchy: shows peripheral scale, not a closed design.
assembly=ly.create_cell('DIANA_ANALOGUE_ASSEMBLY_UNROUTED')
# Three-by-three drive16 mux group on the left; readout blocks on the right.
# Group/instance boxes have clearances; interconnect remains outstanding.
for idx in range(9):
 x=(idx%3)*84; y=(idx//3)*98
 inst(assembly,mx16,x,y)
 text(assembly,f'ROW MUX {idx}' if idx<8 else 'TOP-ELECTRODE POLARITY MUX',x,y+95)
inst(assembly,bank,270,0)
inst(assembly,arr,270,220)
for col in range(16):
 xx=370+(col%8)*32; yy=220+(col//8)*110
 inst(assembly,mx1,xx,yy);inst(assembly,mx1,xx+12,yy)
 text(assembly,f'COL {col}: 2 MUX + RLOAD',xx,yy+97)
 inst(assembly,'r10k',xx+20,yy+98)
inst(assembly,'r240k',290,390)
inst(assembly,'r10k',300,390)
inst(assembly,'c1p',325,390)
text(assembly,'REFERENCE / BUS CAP physical candidates',270,425)
text(assembly,'SCOPING PLACEMENT: ROUTED ARRAY + COMPARATORS; MUX AND TOP-LEVEL ROUTING PENDING',0,465)
text(assembly,'Behavioural bias/control drivers and logic bridges have NO physical implementation in this view',0,452)
# Export individual hierarchies. Cell.write exports the selected cell and descendants.
files={'comparator_draft.gds':comp,'crossbar_8x16_draft.gds':arr,'comparator_bank16_draft.gds':bank,'analogue_assembly_scoping.gds':assembly}
for fn,c in files.items():c.write(str(OUT/fn))
ly.write(str(OUT/'all_analogue_views.gds'))
# PDK layer properties with review overlays.
pdk=Path('/headless/pdk/share/pdk/sky130B/libs.tech/klayout/tech/sky130B.lyp')
import xml.etree.ElementTree as ET
xt=ET.parse(pdk);rt=xt.getroot()
for layer,num,color in [('REVIEW_NOTES',0,'#ffffff'),('REVIEW_OUTLINE',1,'#ffb347'),('LRS_NOTE',2,'#00ddbb'),('UNROUTED_NOTE',3,'#ff7777')]:
 el=ET.Element('properties')
 for tag,value in [('frame-color',color),('fill-color',color),('frame-brightness','0'),('fill-brightness','0'),('dither-pattern','I0'),('line-style',''),('valid','true'),('visible','true'),('transparent','false'),('width','1'),('marked','false'),('xfill','false'),('animation','0'),('name',layer),('source',f'999/{num}@1')]:ET.SubElement(el,tag).text=value
 rt.insert(len(rt)-1,el)
xt.write(OUT/'sky130B_review.lyp',encoding='utf-8',xml_declaration=True)
# ReRAM marker isn't included in some standard layer-property packages.
if not any('201/20' in (x.text or '') for x in rt.iter('source')):
 el=ET.Element('properties')
 for tag,value in [('frame-color','#ff00ff'),('fill-color','#ff00ff'),('dither-pattern','I0'),('valid','true'),('visible','true'),('name','ReRAM 201/20'),('source','201/20@1')]:ET.SubElement(el,tag).text=value
 rt.insert(len(rt)-1,el);xt.write(OUT/'sky130B_review.lyp',encoding='utf-8',xml_declaration=True)
# Geometric envelopes exclude notes and pin labels; no die-area claim.
def geom_bbox(c):
 b=p.Box()
 for li in ly.layer_indexes():
  info=ly.get_info(li)
  if info.layer==999 or info.datatype in (5,16):continue
  for sh in c.begin_shapes_rec(li):
   if sh.shape().is_text():continue
   b=b+sh.shape().bbox().transformed(sh.trans())
 return b.to_dtype(D)
manifest={'status':'exploratory compact m=1 placement; not area evidence or signoff','placement_revision':'m1_compact_20261214','comparator_placement':{'mos_pitch_um':mos_pitch,'resistor_x_um':res_x,'capacitor_x_um':cap_x,'rail_right_um':rail_right,'bank_pitch_um':[bank_pitch_x,bank_pitch_y]},'technology':'installed SKY130B Magic PCells and layer map',
 'schematic_sources':{f:hashlib.sha256((SRC/f).read_bytes()).hexdigest() for f in ['opamp1v8.spice','cell_1t1r.spice','array_8x16.spice','mux2.spice','column_readout.spice','SKY130_8x16.spice']},
 'reram_source':'https://github.com/google/skywater-pdk-libs-sky130_fd_pr_reram/blob/d6d2a3c6960aac0a0b12fc21221c31777bbf284d/cells/reram_cell/sky130_fd_pr_reram__reram_cell.gds',
 'reram_sha256':hashlib.sha256((OUT/'sky130_fd_pr_reram__reram_cell.gds').read_bytes()).hexdigest(),
 'comparator_mos_placements':placements,'comparator_mos_count':nmos,'array_selectors':128,'array_reram':128,
 'assembly_mos_count':1184+16*nmos,'muxes':{'drive16':9,'drive1':32},
 'physical_passive_candidates':{'resistor_family':'res_xhigh_po_0p35','RBIAS_L_um':38.31,'RREF_L_um':41.81,'RLOAD_L_um':1.56,'capacitor_family':'cap_mim_m3_1','CC_WL_um':[5,5],'bus_cap_WL_um':[22.36,22.36],'note':'Physical candidates only; schematic ideal components unchanged; values not extracted'},
 'limitations':['Mux internal and top-level interconnect not routed','No physical bias/control drivers or logic bridges','No matching optimisation','No full-assembly LVS, PEX or signoff','No digital core or wake/sleep circuitry','Geometric envelopes are not final block or die area'],
 'geometric_envelopes':{fn:{'bbox_um':str(geom_bbox(c)),'area_um2':geom_bbox(c).area()} for fn,c in files.items()}}
(OUT/'layout_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({k:v for k,v in manifest.items() if k in ['geometric_envelopes','comparator_mos_count','assembly_mos_count']},indent=2))
