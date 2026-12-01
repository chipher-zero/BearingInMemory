#!/usr/bin/env bash
set -euo pipefail
# Use the installed EDA image. Only EDF is writable; installed PDK stays read-only.
edf_design=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
edf_repo=$(cd -- "$edf_design/../../.." && pwd)
edf_pdks=${IIC_PDKS:-"${HOME}/eda/pdks/sky130-local"}
edf_image=${IIC_OSIC_IMAGE:-sha256:7371bae55da486f492cc270ea6137c4fcf3b11971de7a4506a74f62be143537a}
mkdir -p -- "$edf_repo/build/sky130_xschem"
edf_gui=0
if [[ ${1:-} == --gui ]]; then edf_gui=1; shift; fi
edf_args=(--rm --network none --user "$(id -u):$(id -g)" --entrypoint /bin/bash
  --mount "type=bind,src=$edf_repo,dst=/foss/designs"
  --mount "type=bind,src=$edf_pdks,dst=/headless/pdk/share/pdk,readonly"
  --workdir /foss/designs/hardware/analog/sky130_8x16
  --env PDK=sky130B --env PDK_ROOT=/headless/pdk/share/pdk
  --env PDKPATH=/headless/pdk/share/pdk/sky130B
  --env SPICE_USERINIT_DIR=/headless/pdk/share/pdk/sky130B/libs.tech/ngspice
  --env IIC_OSIC_TOOLS_QUIET=1)
if ((edf_gui)); then
  edf_auth=${XAUTHORITY:-}
  if [[ -z "$edf_auth" ]]; then
    for edf_candidate in /run/user/"$(id -u)"/.mutter-Xwaylandauth.* "${HOME}/.Xauthority" "/tmp/iic-osic-xorg-$(id -u).xauthority"; do
      if [[ -f "$edf_candidate" ]]; then edf_auth=$edf_candidate; break; fi
    done
  fi
  [[ -f "$edf_auth" ]] || { echo 'Set XAUTHORITY to your current X display authorization file.' >&2; exit 1; }
  # A container has a different hostname. Use a private, temporary wildcard
  # Xauthority record without weakening X-server access control.
  umask 077
  edf_gui_auth=$(mktemp /tmp/edf-xschem-xauth.XXXXXXXX)
  trap 'rm -f -- "$edf_gui_auth"' EXIT
  xauth -f "$edf_auth" nlist | sed 's/^..../ffff/' | xauth -f "$edf_gui_auth" nmerge -
  [[ -s "$edf_gui_auth" ]] || { echo 'No authorization record for the current X display.' >&2; exit 1; }
  edf_args+=(--env "DISPLAY=${DISPLAY:-:0}" --env XAUTHORITY=/tmp/edf.xauthority
    --mount type=bind,src=/tmp/.X11-unix,dst=/tmp/.X11-unix,readonly
    --mount "type=bind,src=$edf_gui_auth,dst=/tmp/edf.xauthority,readonly")
  if (($#==0)); then set -- xschem -r --pipe --rcfile xschemrc SKY130_8x16.sch; fi
fi
if (($#==0)); then
  echo 'Usage: ./run_eda.sh --gui [xschem --rcfile xschemrc opamp1v8.sch]' >&2
  echo '       ./run_eda.sh python3 run_checks.py' >&2
  exit 1
fi
if ((edf_gui)); then
  docker run "${edf_args[@]}" "$edf_image" -lc 'exec "$@"' bash "$@"
else
  exec docker run "${edf_args[@]}" "$edf_image" -lc 'exec "$@"' bash "$@"
fi
