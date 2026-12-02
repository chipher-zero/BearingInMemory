"""Helpers for ordered cell lookup and recursive topology comparison."""
import re
from check_sky130_array import parameters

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
