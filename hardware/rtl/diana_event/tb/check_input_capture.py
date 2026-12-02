"""Check every input phase of a synchronous-width 50 MHz capture pulse."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'build/verification/input_capture';OUT.mkdir(parents=True,exist_ok=True)
sources=[ROOT/'hardware/rtl/diana_event/diana_event_neuron.vhd',Path(__file__).with_name('input_capture_50_tb.vhd')]
for cmd in [['ghdl','-a','--std=08',*map(str,sources)],['ghdl','-e','--std=08','input_capture_50_tb'],['ghdl','-r','--std=08','input_capture_50_tb','--assert-level=error']]:
    subprocess.run(cmd,cwd=OUT,check=True)
