import os
"""Map source topology to review physical primitives; do not modify accepted sources."""
from pathlib import Path
import re
root=Path('/foss/designs')
src=root/'hardware/analog/sky130_8x16'
out=Path(os.environ.get('EDF_LAYOUT_OUTPUT',str(root/'build/layout_review_m1_compact_20261214')))
s=(src/'opamp1v8.spice').read_text()
s=s.replace('.subckt opamp1v8','.subckt COMPARATOR_PHYSICAL_REFERENCE')
s=s.replace('RBIAS BIAS VSS 220k','XRES BIAS VSS VSS sky130_fd_pr__res_xhigh_po_0p35 l=38.31')
s=s.replace('CC N2 OUT 50f','XCAP N2 OUT sky130_fd_pr__cap_mim_m3_1 l=5 w=5')
(out/'comparator_physical_reference.spice').write_text('* Review-only physical-passive mapping; original schematic unchanged.\n'+s)
lines=['* Review reference: source array connectivity; native two-terminal ReRAM geometry.',
 '.subckt CELL_PHYSICAL_REFERENCE WL SL BL VSS',
 'XSEL D SL BL VSS sky130_fd_pr__nfet_g5v0d10v5 w=10 l=0.5',
 'XMEM WL D sky130_fd_pr_reram__reram_cell area_ox=0.1024',
 '.ends CELL_PHYSICAL_REFERENCE']
for line in (src/'array_8x16.spice').read_text().splitlines():
 if line.startswith('.subckt'):lines.append(line.replace('array_8x16','ARRAY_PHYSICAL_REFERENCE'))
 elif line.startswith('X'):
  fields=line.split();ix=fields.index('cell_1t1r')
  lines.append(' '.join(fields[:ix]+['CELL_PHYSICAL_REFERENCE']))
 elif line.startswith('.ends'):lines.append('.ends ARRAY_PHYSICAL_REFERENCE')
s='\n'.join(lines)+'\n'
s=re.sub(r'\bWL(\d+)\b',r'WORD\1',s)
s=re.sub(r'\bSL(\d+)\b',r'GATE\1',s)
(out/'array_physical_reference.spice').write_text(s)
