"""Verify the saved driver-ready model against the array and CBRAM reference."""
from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from check_sky130_array import parameters

HERE = Path(__file__).resolve().parent


def recorded_path(value):
    """Resolve an original checkpoint path after the documented directory move."""
    path = Path(value)
    if path.exists():
        return path
    root = HERE.parents[1]
    if path.is_absolute():
        try:
            relative = str(path.relative_to(root))
        except ValueError:
            return path  # External historical sources remain explicit dependencies.
    else:
        relative = str(path)
    mappings = json.loads((root/'docs/path_migration_2026-11-02.json').read_text())
    for old, new in mappings:
        if relative == old or relative.startswith(old+'/'):
            return root/(new+relative[len(old):])
    return root/relative


class System:
    def __init__(self, package, name):
        self.package = package
        self.xml = ET.fromstring(package.read(name))
        self.blocks = {b.get("Name"): b for b in self.xml.findall("Block")}
        by_sid = {b.get("SID"): b.get("Name") for b in self.blocks.values()}
        self.parent = {}
        self.signal_nets = []
        for line in self.xml.findall("Line"):
            ends = [p.text for p in line.iter("P") if p.get("Name") in ("Src", "Dst")]
            ends = [by_sid[p.split("#")[0]] + "#" + p.split("#")[1] for p in ends]
            assert len(ends) >= 2, f"Dangling line: {name}: {ends}"
            if line.get("LineType") != "Connection":
                self.signal_nets.append(set(ends))
                continue
            for port in ends:
                self.parent.setdefault(port, port)
            for port in ends[1:]:
                self.parent[self.find(port)] = self.find(ends[0])
        self.nets = defaultdict(set)
        for port in self.parent:
            self.nets[self.find(port)].add(port)

    def find(self, port):
        if self.parent[port] != port:
            self.parent[port] = self.find(self.parent[port])
        return self.parent[port]

    def child(self, name):
        node = self.blocks[name].find("System")
        assert node is not None and node.get("Ref"), f"No child system for {name}"
        return System(self.package, f"simulink/systems/{node.get('Ref')}.xml")

    def exact(self, *ports):
        expected = set(ports)
        actual = self.nets[self.find(ports[0])]
        assert actual == expected, f"Net mismatch: expected {expected}, got {actual}"

    def signal(self, source, dest):
        assert any(source in net and dest in net for net in self.signal_nets), (source, dest)

    def value(self, block, key):
        b = self.blocks[block]
        p = b.find(f"P[@Name='{key}']")
        if p is None:
            p = b.find(f"InstanceData/P[@Name='{key}']")
        return p.text if p is not None else None

    def topology(self):
        return {frozenset(net) for net in self.nets.values()}


def check():
    model = HERE / "SKY130_1T1R_DriverReady.slx"
    reference = HERE.parents[2] / "CBRAM_Crossbar/CBRAM_Crossbar_Digital_DriverReady.slx"
    with ZipFile(model) as z, ZipFile(HERE / "SKY130_1T1R_Array.slx") as az, ZipFile(reference) as rz:
        root = System(z, "simulink/systems/system_root.xml")
        array = root.child("Array")
        original = System(az, "simulink/systems/system_root.xml")
        ref = System(rz, "simulink/systems/system_root.xml")
        # Derive control-terminal polarity from the actual reference wiring.
        ref.exact("SPDT Switch32#rconn:1", "Controlled Voltage\nSource8#lconn:1")
        ref.exact("SPDT Switch32#lconn:1", "Electrical Reference49#lconn:1")
        assert array.topology() == original.topology(), "Embedded array wiring differs from the source"
        assert set(array.blocks) == set(original.blocks)
        for name in original.blocks:
            assert parameters(array.blocks[name]) == parameters(original.blocks[name]), f"Changed array device: {name}"
        assert root.value("WL", "PortDimensions") == "1"
        assert root.value("SL", "PortDimensions") == "8"
        assert root.value("BL", "PortDimensions") == "16"
        assert root.value("SL", "OutDataTypeStr") == root.value("BL", "OutDataTypeStr") == "boolean"
        for row in range(8):
            root.exact(f"Array#lconn:{row+1}", f"Word Line Routing#rconn:{row+1}")
            root.exact(f"Array#lconn:{row+9}", f"SL Drivers#rconn:{row+1}")
        for col in range(16):
            root.exact(f"Array#rconn:{col+1}", f"Column Readout#lconn:{col+1}")
        root.exact("Word Line Bias Driver#rconn:1", "Word Line Routing#lconn:1", "Reference Divider#lconn:1")
        root.exact("Floating Reference#rconn:1", "Word Line Routing#lconn:2", "Column Readout#lconn:18")
        root.exact("Reference Divider#rconn:1", "Column Readout#lconn:17")
        route = root.child("Word Line Routing")
        for row in range(8):
            route.exact(f"WL{row}#rconn:1", f"Row{row} Switch#lconn:2")
            route.exact(f"Control{row} Source#lconn:1", f"Row{row} Switch#rconn:1")
        assert route.value("Switch On Level", "Gain") == ref.value("SL On Level", "Gain")
        assert route.value("Switch Off Level", "Bias") == ref.value("SL Off Level", "Bias")
        route.exact("Bias#rconn:1", *(f"Row{r} Switch#rconn:2" for r in range(8)))
        route.exact("Floating#rconn:1", *(f"Row{r} Switch#rconn:3" for r in range(8)))
        assert root.child("SL Drivers").value("SKY130 Gate High", "Gain") == "3.3"
        readout = root.child("Column Readout")
        readout.exact("Reference#rconn:1", *(f"Column{c}#lconn:2" for c in range(16)))
        readout.exact("Floating#rconn:1", *(f"Column{c}#lconn:3" for c in range(16)))
        for col in range(16):
            readout.exact(f"BL{col}#rconn:1", f"Column{col}#lconn:1")
            readout.signal(f"Columns#out:{col+1}", f"Column{col}#in:1")
            readout.signal(f"Column{col}#out:1", f"Voltages#in:{col+1}")
            readout.signal(f"Column{col}#out:2", f"Bits#in:{col+1}")
            ch = readout.child(f"Column{col}")
            ch.exact("BL#rconn:1", "BL Switch#lconn:2", "Comparator#lconn:2")
            ch.exact("Reference#rconn:1", "Comparator#lconn:1")
            ch.exact("Floating#rconn:1", "BL Switch#rconn:3")
            ch.exact("BL Switch#rconn:2", "Sense Load#lconn:1")
            ch.exact("Control Source#lconn:1", "BL Switch#rconn:1")
            ch.exact("Ground#lconn:1", "Control Source#rconn:2", "BL Switch#lconn:1", "Sense Load#rconn:1", "Output Sensor#rconn:2")
            ch.exact("Comparator#rconn:1", "Output Sensor#lconn:1")
            assert parameters(ch.blocks["Sense Load"]) == parameters(ref.blocks["Resistor1"])
            comp = ch.child("Comparator")
            suffix = str(col % 8) if col % 8 else ""
            baseline = ref.child("Subsystem" + suffix)
            assert comp.topology() == baseline.topology(), f"Comparator wiring changed on BL{col}"
            assert set(comp.blocks) == set(baseline.blocks)
            for name in comp.blocks:
                for field in ["A", "Rin", "Rout", "Vmin", "Vmax", "noise_mode", "v_noise", "i_noise", "sample_time", "repeatability", "R", "R_unit", "user_seed_v", "user_seed_ip", "user_seed_in"]:
                    want, got = baseline.value(name, field), comp.value(name, field)
                    if field.startswith("user_seed_") and want is not None and col >= 8:
                        want = str(int(want) + 1000000)
                    assert got == want, (col, name, field, want, got)
            ch.signal("To Simulink#out:1", "Positive Output#in:1")
            ch.signal("Zero#out:1", "Positive Output#in:2")
            ch.signal("Positive Output#out:1", "Enabled Bit#in:1")
            ch.signal("Enable#out:1", "Enabled Bit#in:2")
            assert ch.value("Positive Output", "Operator") == ">"
            assert ch.value("Zero", "Value") in (None, "0")
            assert ch.value("Control High", "Gain") == ref.value("BL On Level", "Gain")
            assert ch.value("Control Off", "Bias") == ref.value("BL Off Level", "Bias")
        for k in range(8):
            root.signal(f"Split Bits#out:{2*k+1}", f"Exc Bits#in:{k+1}")
            root.signal(f"Split Bits#out:{2*k+2}", f"Inh Bits#in:{k+1}")
        divider = root.child("Reference Divider")
        assert parameters(divider.blocks["Reference Resistance"]) == parameters(ref.blocks["Resistor9"])
        assert parameters(divider.blocks["Reference Load"]) == parameters(ref.blocks["Resistor8"])
        deps = set()
        filters = []
        for name in z.namelist():
            if name.startswith("simulink/systems/") and name.endswith(".xml"):
                tree = ET.fromstring(z.read(name))
                deps |= {p.text for p in tree.iter("P") if p.get("Name") == "ReferencedSubsystem"}
                for block in tree.findall("Block"):
                    values = {p.get("Name"): p.text for p in block.iter("P")}
                    if "Simulink-PS" in values.get("SourceBlock", ""):
                        filters.append(values.get("FilteringAndDerivatives"))
                        assert values.get("FilteringAndDerivatives") == "filter", block.get("Name")
                        assert values.get("SimscapeFilterOrder") == "1", block.get("Name")
                        assert float(values["InputFilterTimeConstant"]) == 1e-6, block.get("Name")
        assert deps == {"NV_Memristor_SKY"}, deps
        assert len(filters) == 33, f"Expected 33 filtered driver converters, got {len(filters)}"
    snapshots = HERE.parents[1] / "build/sky130_driver_ready/source_hashes.json"
    if snapshots.exists():
        for filename, digest in json.loads(snapshots.read_text()).items():
            assert sha256(recorded_path(filename).read_bytes()).hexdigest() == digest, f"Source changed: {filename}"
        print("PASS: all original EDF and reference model hashes unchanged.")
    print("PASS: embedded array identical; WL/SL/BL routing verified.")
    print("PASS: all 16 load/comparator channels match the digital reference; E/I ordering and output masks verified.")
    print("PASS: all 33 external driver converters use first-order input filtering, tau=1 us.")


if __name__ == "__main__":
    check()
