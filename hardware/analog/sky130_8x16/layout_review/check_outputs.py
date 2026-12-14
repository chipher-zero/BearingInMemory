"""Verify review geometry counts and scoped DRC/LVS results; not signoff."""
import os
from pathlib import Path
from collections import Counter
import hashlib,json,re
import klayout.db as p
out=Path(os.environ.get('EDF_LAYOUT_OUTPUT','/foss/designs/build/layout_review_m1_compact_20261214'))
manifest=json.loads((out/'layout_manifest.json').read_text())
nmos=manifest['comparator_mos_count']
report={}
placement_report={}
def physical_bbox(ly,cell):
 box=p.Box()
 for li in ly.layer_indexes():
  layer=ly.get_info(li)
  if layer.layer==999 or layer.datatype in (5,16):continue
  for sh in cell.begin_shapes_rec(li):
   if not sh.shape().is_text():box=box+sh.shape().bbox().transformed(sh.trans())
 return box
for f,expected_mos,expected_rr in [('comparator_draft.gds',nmos,0),('crossbar_8x16_draft.gds',128,128),('comparator_bank16_draft.gds',16*nmos,0),('analogue_assembly_scoping.gds',1184+16*nmos,128)]:
 ly=p.Layout();ly.read(str(out/f));counts=Counter()
 def visit(c,n=1):
  if c.name in ('p20_l1','p14_l1','p7_l1','n10_l1','n10_l05_hv','p7_l05_hv','RRAM_GEOMETRY_PUBLISHED','r220k','r240k','r10k','c50f','c1p'):
   counts[c.name]+=n;return
  for i in c.each_inst():visit(i.cell,n*i.na*i.nb if i.is_regular_array() else n)
 visit(ly.top_cell())
 if f in ('comparator_bank16_draft.gds','analogue_assembly_scoping.gds'):
  rects=[(i.cell.name,physical_bbox(ly,i.cell).transformed(i.trans)) for i in ly.top_cell().each_inst()]
  for idx,(name,box) in enumerate(rects):
   for other_name,other in rects[:idx]:
    overlap=min(box.right,other.right)>max(box.left,other.left) and min(box.top,other.top)>max(box.bottom,other.bottom)
    assert not overlap,(f,name,other_name,str(box),str(other))
  placement_report[f]={'sibling_components':len(rects),'positive_area_bbox_overlaps':0}
 mos=sum(v for k,v in counts.items() if k.startswith(('p20','p14','p7','n10')))
 assert mos==expected_mos,(f,mos,expected_mos)
 assert counts['RRAM_GEOMETRY_PUBLISHED']==expected_rr,(f,counts)
 if f=='analogue_assembly_scoping.gds':
  assert counts['r220k']+counts['r240k']+counts['r10k']==34,counts
  assert counts['c50f']+counts['c1p']==17,counts
 report[f]={'mos_count':mos,'reram_count':expected_rr,'primitive_counts':dict(counts),'sha256':hashlib.sha256((out/f).read_bytes()).hexdigest()}
log=(out/'drc.log').read_text()
assert 'COMPARATOR_DRC_TOTAL 0' in log
assert 'CROSSBAR_DRC_TOTAL 0' in log
for stem in ('comparator','crossbar'):
 assert 'Final result: Circuits match uniquely.' in (out/(stem+'_lvs.txt')).read_text()
 for fn in (stem+'_drc.txt',):assert not (out/fn).read_text().strip()
manifest['validation']={'magic_drc':{'comparator':0,'array':0},'netgen_lvs':{'comparator':'unique match to physical-passive reference','array':'unique match to source-connected physical reference'},'device_counts':report,'placement_bbox_checks':placement_report,'scope':'Only comparator and bare array DRC/LVS checked. Bank/assembly routing and verification incomplete; no PEX or signoff.'}
(out/'layout_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(out/'checks.json').write_text(json.dumps(manifest['validation'],indent=2)+'\n')
print('PASS: GDS counts; no bank/assembly component envelope overlaps; zero scoped Magic DRC errors; unique comparator/array Netgen matches.')
