import os
"""Fetch only the published, hash-pinned ReRAM geometry used for this review."""
from pathlib import Path
from urllib.request import urlopen
import hashlib
root=Path(__file__).resolve().parents[4]
out=Path(os.environ.get('EDF_LAYOUT_OUTPUT',str(root/'build/layout_review_m1_compact_20261214')))
out.mkdir(parents=True,exist_ok=True)
file=out/'sky130_fd_pr_reram__reram_cell.gds'
url='https://raw.githubusercontent.com/google/skywater-pdk-libs-sky130_fd_pr_reram/d6d2a3c6960aac0a0b12fc21221c31777bbf284d/cells/reram_cell/sky130_fd_pr_reram__reram_cell.gds'
expected='a73bbb527b45a555a7c1f5218fef423abae5e3b31aa5a74d5133676f6fdc6b67'
data=file.read_bytes() if file.exists() else urlopen(url,timeout=30).read()
assert hashlib.sha256(data).hexdigest()==expected,'Published ReRAM GDS hash differs'
file.write_bytes(data)
print(file)
