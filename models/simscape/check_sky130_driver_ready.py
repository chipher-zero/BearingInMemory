"""Read and inspect Simulink XML connection graphs without MATLAB."""
from collections import defaultdict
import xml.etree.ElementTree as ET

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
