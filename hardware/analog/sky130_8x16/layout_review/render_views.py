import os
import pya
from pathlib import Path
root=Path(os.environ.get('EDF_LAYOUT_OUTPUT','/foss/designs/build/layout_review_m1_compact_20261214'))
for f in ['comparator_draft','crossbar_8x16_draft','comparator_bank16_draft','analogue_assembly_scoping']:
 view=pya.LayoutView()
 view.load_layout(str(root/(f+'.gds')),0)
 view.load_layer_props(str(root/'sky130B_review.lyp'))
 view.max_hier()
 view.set_config('background-color','#141820')
 view.set_config('grid-visible','false')
 view.set_config('text-visible','false')
 view.zoom_fit()
 dims=(1200,1600) if f=='crossbar_8x16_draft' else (2000,650) if f=='comparator_draft' else (2000,1400)
 view.save_image(str(root/(f+'.png')),*dims)
 view.destroy()
pya.Application.instance().exit(0)
