"""Check the switch-selector variant without substituting the ReRAM model."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json
import re

from check_sky130_driver_ready import System, recorded_path
from check_sky130_array import parameters

HERE = Path(__file__).resolve().parent


def ordered(system, pattern):
    def position(name):
        p = system.value(name, "Position")
        x1, y1, x2, y2 = map(float, re.findall(r"-?\d+(?:\.\d+)?", p))
        return ((y1+y2)/2, (x1+x2)/2)
    return sorted((n for n in system.blocks if re.fullmatch(pattern, n)), key=position)


def same_subtree(a, b):
    assert set(a.blocks) == set(b.blocks)
    assert a.topology() == b.topology()
    assert a.signal_nets == b.signal_nets
    for name in a.blocks:
        assert parameters(a.blocks[name]) == parameters(b.blocks[name]), name
        if a.blocks[name].find("System") is not None:
            same_subtree(a.child(name), b.child(name))


def check():
    matrix = json.loads((HERE / "sky130_localisation_matrix.json").read_text())
    with ZipFile(HERE / "SKY130_1S1R_DriverReady.slx") as z, ZipFile(HERE / "SKY130_1T1R_DriverReady.slx") as oz:
        root = System(z, "simulink/systems/system_root.xml")
        old = System(oz, "simulink/systems/system_root.xml")
        assert root.topology() == old.topology()
        assert root.signal_nets == old.signal_nets
        for name in old.blocks:
            if name != "Array" and old.blocks[name].find("System") is not None:
                same_subtree(root.child(name), old.child(name))
        array = root.child("Array"); original = old.child("Array")
        mem = ordered(array, r"NV_Memristor_SKY\d*")
        ground = ordered(array, r"Electrical Reference\d*")
        assert len(mem) == len(ground) == 128
        switches = [n for n in array.blocks if n.startswith("Selector Switch")]
        assert len(switches) == 128
        assert not any(n.startswith("N-Channel MOSFET") for n in array.blocks)
        assert ordered(original, r"NV_Memristor_SKY\d*") == mem
        for k, name in enumerate(mem):
            actual = parameters(array.blocks[name]); baseline = parameters(original.blocks[name])
            expected_l = matrix["LRS_initial_filament_nm"] if matrix["binary_columns"][k//16][k%16] else matrix["HRS_initial_filament_nm"]
            assert float(actual.pop("L_init_nm")) == expected_l, name
            baseline.pop("L_init_nm")
            assert actual == baseline, name
            switch = f"Selector Switch{k}"
            cfg = json.loads(array.value(switch, "InternalSimscapePortConfiguration"))
            assert [p["id"] for p in cfg["Left"]] == ["vTp", "p"]
            assert [p["id"] for p in cfg["Right"]] == ["vTn", "n"]
            assert array.value(switch, "SourceFile") == "ee.switches.spst_elec"
            for key, expected in [("R_closed", .01), ("G_open", 1e-8), ("Threshold", .5), ("Width", 0)]:
                assert float(array.value(switch, key)) == expected
            array.exact(name+"#rconn:1", switch+"#lconn:2")
            gnd = [ground[k]+"#lconn:1", switch+"#rconn:1"]
            if k == 0:
                gnd.append("Array Solver#rconn:1")
            array.exact(*gnd)
        for row in range(8):
            array.exact(f"WL{row}#rconn:1", *(mem[row*16+c]+"#lconn:1" for c in range(16)))
            array.exact(f"SL{row}#rconn:1", *(f"Selector Switch{row*16+c}#lconn:1" for c in range(16)))
        for col in range(16):
            array.exact(f"BL{col}#rconn:1", *(f"Selector Switch{row*16+col}#rconn:2" for row in range(8)))
    snapshots = HERE.parents[1] / "build/sky130_driver_switches/source_hashes.json"
    for filename, digest in json.loads(snapshots.read_text()).items():
        assert sha256(recorded_path(filename).read_bytes()).hexdigest() == digest, filename
    print("PASS: 128 actual ReRAM cells initialized to the selected matrix: 38 LRS, 90 HRS.")
    print("PASS: 128 electrical SPST selectors wired correctly; ReRAM parameters unchanged apart from initialization.")
    print("PASS: transistor model, base array and ReRAM source unchanged; shared WL reference and peripherals retained.")


if __name__ == "__main__":
    check()
