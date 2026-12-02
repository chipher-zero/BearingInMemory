#!/usr/bin/env bash
set -euo pipefail
edf_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
edf_action=${1:-preflight}
case "$edf_action" in preflight|prepare|prepare-hdl|plant|benchmark|smoke|open|underclock-full|validate) ;; *) echo 'Usage: run_cosim.sh [preflight|prepare|prepare-hdl|plant|benchmark|smoke|open|underclock-full|validate]' >&2; exit 2;; esac
edf_matlab=$(command -v "${EDF_MATLAB:-matlab}")
edf_matlab_root=$(dirname -- "$(dirname -- "$(readlink -f -- "$edf_matlab")")")
# This machine's default Java discovery was broken. Use the installed bundled
# JRE for this process only; respect an explicit user runtime selection.
edf_jre="$edf_matlab_root/sys/java/jre/glnxa64/jre"
if [[ -z ${MATLAB_JAVA:-} && -f "$edf_jre/lib/amd64/server/libjvm.so" ]]; then
  export MATLAB_JAVA="$edf_jre"
fi
if [[ -n ${EDF_VIVADO_BIN:-} ]]; then export PATH="$EDF_VIVADO_BIN:$PATH"; fi
# XSI's design library links to Vivado kernel libraries. These must be in the
# loader path before MATLAB starts (setting it inside MATLAB is insufficient).
if command -v vivado >/dev/null 2>&1; then
  edf_vivado_root=$(dirname -- "$(dirname -- "$(readlink -f -- "$(command -v vivado)")")")
  edf_vivado_lib="$edf_vivado_root/lib/lnx64.o"
  if [[ -d $edf_vivado_lib ]]; then
    export LD_LIBRARY_PATH="$edf_vivado_lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  fi
fi
cd -- "$edf_root"
mkdir -p build/verification/cosim
edf_expression="addpath('verification/cosim'); edf_sky130_cosim('$edf_action');"
if [[ $edf_action == open ]]; then
  exec "$edf_matlab" -desktop -r "$edf_expression"
fi
exec "$edf_matlab" -singleCompThread -batch "$edf_expression"
