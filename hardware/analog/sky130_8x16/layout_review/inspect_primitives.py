import os
import json
from pathlib import Path
import klayout.db as p
out=Path(os.environ.get('EDF_LAYOUT_OUTPUT','/foss/designs/build/layout_review_m1_compact_20261214'))
records={}
for f in sorted((out/'primitives').glob('*.gds')):
    ly=p.Layout();ly.read(str(f));c=ly.top_cell()
    texts=[]
    for li in ly.layer_indexes():
        info=ly.get_info(li)
        for sh in c.shapes(li).each():
            if sh.is_text():
                texts.append({'text':sh.text.string,'layer':[info.layer,info.datatype], 'x':sh.text.x*ly.dbu,'y':sh.text.y*ly.dbu})
    records[f.stem]={'bbox_um':str(c.dbbox()),'texts':texts}
ly=p.Layout();ly.read(str(out/'sky130_fd_pr_reram__reram_cell.gds'))
for c in ly.top_cells():
    rec={'bbox_um':str(c.dbbox()),'layers':[], 'texts':[]}
    for li in ly.layer_indexes():
        info=ly.get_info(li)
        n=sum(1 for _ in c.shapes(li).each())
        if n:rec['layers'].append([info.layer,info.datatype,n])
        for sh in c.shapes(li).each():
            if sh.is_text():rec['texts'].append([sh.text.string,sh.text.x*ly.dbu,sh.text.y*ly.dbu])
    records[c.name]=rec
(out/'primitive_inventory.json').write_text(json.dumps(records,indent=2)+'\n')
print(json.dumps(records,indent=2))
