"""Check every saved array net directly from the SLX, without MATLAB."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile


class Netlist:
    def __init__(self, path: Path):
        with ZipFile(path) as archive:
            self.root = ET.fromstring(archive.read("simulink/systems/system_root.xml"))
        self.blocks = {b.attrib["Name"]: b for b in self.root.findall("Block")}
        self.parent: dict[str, str] = {}
        for line in self.root.findall("Line"):
            assert line.get("LineType") == "Connection", "Unexpected signal line"
            ends = [p.text for p in line.iter("P") if p.get("Name") in ("Src", "Dst")]
            assert len(ends) >= 2, f"Dangling wire: {ends}"
            for end in ends[1:]:
                a, b = self.find(ends[0]), self.find(end)
                self.parent[a] = b
        self.nets = defaultdict(set)
        for port in list(self.parent):
            self.nets[self.find(port)].add(port)

    def find(self, port: str) -> str:
        self.parent.setdefault(port, port)
        if self.parent[port] != port:
            self.parent[port] = self.find(self.parent[port])
        return self.parent[port]

    def port(self, name: str, side: str, number: int = 1) -> str:
        return f"{self.blocks[name].get('SID')}#{side}conn:{number}"

    def exact(self, ports: set[str]):
        actual = self.nets[self.find(next(iter(ports)))]
        assert actual == ports, f"Net mismatch: missing {ports-actual}; extra {actual-ports}"

    def ordered(self, prefix: str) -> list[str]:
        def position(name):
            p = self.blocks[name].find("P[@Name='Position']").text
            x1, y1, x2, y2 = map(float, re.findall(r"-?\d+(?:\.\d+)?", p))
            return ((y1+y2)/2, (x1+x2)/2)

        return sorted((n for n in self.blocks if re.fullmatch(prefix + r"\d*", n)), key=position)


def parameters(block):
    """Functional values; omit display properties and cache instrumentation."""
    keys = ("ReferencedSubsystem", "L_init_nm", "T_init_K", "Tamb_K")
    values = {p.get("Name"): p.text for p in block.findall("P") if p.get("Name") in keys}
    inst = block.find("InstanceData")
    if inst is not None:
        for p in inst.findall("P"):
            name = p.get("Name")
            if not name.startswith(("SimscapeInstrumentation", "LogSimulation", "InternalSimscape")):
                values[name] = p.text
    return values


def check(path: Path, original: Path | None = None):
    n = Netlist(path)
    mem = n.ordered("NV_Memristor_SKY")
    fet = n.ordered("N-Channel MOSFET")
    gnd = n.ordered("Electrical Reference")
    assert len(mem) == len(fet) == len(gnd) == 128
    ports = [b for b in n.blocks.values() if b.get("BlockType") == "PMIOPort"]
    assert len(ports) == 32
    for row in range(8):
        n.exact({n.port(f"WL{row}", "r")} | {
            n.port(mem[row*16+col], "l") for col in range(16)})
        n.exact({n.port(f"SL{row}", "r")} | {
            n.port(fet[row*16+col], "l") for col in range(16)})
    for col in range(16):
        n.exact({n.port(f"BL{col}", "r")} | {
            n.port(fet[row*16+col], "r", 3) for row in range(8)})
    for i in range(128):
        n.exact({n.port(mem[i], "r"), n.port(fet[i], "r", 1)})
        body = {n.port(fet[i], "r", 2), n.port(gnd[i], "l")}
        if i == 0:
            body.add(n.port("Array Solver", "r"))
        n.exact(body)
    for group, offset, count in (("WL", 0, 8), ("SL", 8, 8), ("BL", 16, 16)):
        for i in range(count):
            b = n.blocks[f"{group}{i}"]
            number = b.find("P[@Name='Port']")
            assert int(number.text if number is not None else "1") == offset+i+1
    assert len(n.nets) == 288, f"Unexpected nets: {len(n.nets)}"
    for b in n.blocks.values():
        for side in ("l", "r"):
            counts = b.find("PortCounts")
            if counts is not None:
                for i in range(1, int(counts.get(side+"conn", "0"))+1):
                    assert n.port(b.get("Name"), side, i) in n.parent, f"Unconnected port: {b.attrib}"
    if original:
        old = Netlist(original)
        for name, b in old.blocks.items():
            assert name in n.blocks, f"Original block removed: {name}"
            assert b.get("SID") == n.blocks[name].get("SID"), f"Original block replaced: {name}"
            assert parameters(b) == parameters(n.blocks[name]), f"Device parameters changed: {name}"
        assert old.ordered("NV_Memristor_SKY") == mem, "Cell order changed"
        for line in old.root.findall("Line"):
            ends = {p.text for p in line.iter("P") if p.get("Name") in ("Src", "Dst")}
            assert len({n.find(p) for p in ends}) == 1, "Original local connection removed"
        print("All 384 original blocks, device parameters, and 256 local connections preserved.")
    print("PASS: 128 cells; WL=row top electrodes; SL=row gates; BL=column sources; 288 exact nets; 32 ports.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path(__file__).with_name("SKY130_1T1R_Array.slx"))
    parser.add_argument("--original", type=Path)
    args = parser.parse_args()
    check(args.model, args.original)
