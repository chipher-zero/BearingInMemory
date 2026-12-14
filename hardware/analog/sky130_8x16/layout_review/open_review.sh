#!/usr/bin/env bash
set -euo pipefail
edf_review_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec "$edf_review_dir/../run_eda.sh" --gui klayout -e -t \
  -l /foss/designs/build/layout_review_m1_compact_20261214/sky130B_review.lyp \
  /foss/designs/build/layout_review_m1_compact_20261214/comparator_draft.gds \
  /foss/designs/build/layout_review_m1_compact_20261214/crossbar_8x16_draft.gds \
  /foss/designs/build/layout_review_m1_compact_20261214/comparator_bank16_draft.gds \
  /foss/designs/build/layout_review_m1_compact_20261214/analogue_assembly_scoping.gds
