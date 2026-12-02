#!/usr/bin/env python3
"""Compare GHDL RTL cycle-by-cycle with the actual EDF Python primitives.

Requires Python/NumPy/Numba and GHDL. No generated vectors, simulation
libraries or netlists are written to the repository.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edf", type=Path,
                        default=Path(__file__).resolve().parents[4])
    parser.add_argument("--lfsr-bits", type=int, choices=(0,8,16), default=0,
                        help="0 checks both supported widths")
    args = parser.parse_args()
    if args.lfsr_bits == 0:
        for bits in (16,8):
            subprocess.run([sys.executable,str(Path(__file__).resolve()),
                            '--edf',str(args.edf),'--lfsr-bits',str(bits)],check=True)
        return
    bits = args.lfsr_bits
    period = 2**bits-1
    probability = 7*2**(bits-3)
    root = Path(__file__).resolve().parent.parent
    source = args.edf / "studies/diana/identical_neurones/model.py"
    setup = args.edf / "studies/diana/ternary_six/stochastic_noise/symmetric_order/selected_setup.json"
    # Import only the reference module, not an identically named local model.py.
    spec = importlib.util.spec_from_file_location("edf_neuron_reference", source)
    model = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = model
    spec.loader.exec_module(model)
    consume = getattr(model.consume, "py_func", model.consume)
    decay = getattr(model.decay, "py_func", model.decay)
    advance = getattr(model.advance_lfsr, "py_func", model.advance_lfsr)
    if bits == 8:
        def advance(word):
            feedback = ((word>>7) ^ (word>>5) ^ (word>>4) ^ (word>>3)) & 1
            return ((word<<1)&255) | feedback
    selected = json.loads(setup.read_text())
    assert selected["parameters"] == dict(auditory_threshold=3, hidden_threshold=7,
        output_threshold=2, synaptic_gain=2, leak_period_ns=312000,
        leak_prob=57344, leak_step=1), "Selected software parameters changed"
    assert selected["destination_logical_nodes"] == [8,2,3,4,7,6,5,9]
    print(f"Checking {bits}-bit LFSR; membrane reference SHA256:",
          hashlib.sha256(source.read_bytes()).hexdigest(), flush=True)

    def update(state, valid, exc, inh, tick, reset, config):
        threshold, gain, floor, step, seed = config
        v, word, pipeline = state
        if reset:
            return (0, seed, [(0,0)]*4), (0,seed,0,0,0,0)
        fired = False
        if valid:
            v, fired = consume(v, exc, inh, threshold, floor, gain)
        if tick:
            if word < probability:
                v = decay(v, step)
            word = advance(word)
        pipeline = [(int(valid),int(fired))] + pipeline[:3]
        return (v,word,pipeline), (v,word,*pipeline[0],*pipeline[3])

    with tempfile.TemporaryDirectory(prefix="diana_event_checks_") as temp:
        build = Path(temp)
        configs = [(3,2,-16,1,probability-1), (7,2,-16,1,probability),
                   (2,2,-16,1,period), (31,30,-32,31,1)]
        states = [(0,c[-1],[(0,0)]*4) for c in configs]
        visited = [set() for _ in configs]
        rng = random.Random(20261029)
        directed = [(1,0,0,0,0)]
        directed += [(0,1,1,0,0)]*14  # remainder retention and back-to-back events
        directed += [(0,1,0,1,0)]*40  # inhibition and floor
        directed += [(0,1,1,1,0)]*4  # equal rails cancel
        directed += [(0,0,1,0,0)]*5  # invalid inputs do not integrate
        directed += [(0,0,0,0,1)]*20 # idle negative leak
        directed += [(0,1,1,0,1)]*20 # simultaneous spike and leak
        directed += [(0,1,1,0,0),(1,0,0,0,1),(0,0,0,0,0)] # flush pending spike
        # Full maximal-length recurrence, including all comparator boundaries.
        directed += [(0,0,0,0,1)]*period
        directed += [(int(i in (43,101)),int(rng.random()<.75),
                      rng.randrange(2),rng.randrange(2),int(rng.random()<.3))
                     for i in range(12000)]
        directed += [(0,0,0,0,0)]*4
        with (build/"core.txt").open("w") as out:
            for reset,valid,exc,inh,tick in directed:
                values = [reset,valid,exc,inh,tick]
                for j,c in enumerate(configs):
                    states[j], expected = update(states[j],valid,exc,inh,tick,reset,c)
                    assert -32 <= expected[0] <= 31, "Reference exceeds six-bit membrane"
                    visited[j].add(expected[0])
                    values.extend(expected)
                out.write(" ".join(map(str,values))+"\n")
        for j,c in enumerate(configs[:3]):
            assert visited[j] == set(range(c[2], c[0])), "Selected membrane state not exercised"
        assert {-32,30} <= visited[3], "Six-bit parameter limits not exercised"
        print("Reference coverage: all stored states for thresholds 3/7/2; "
              "six-bit boundary case reaches -32 and +30.", flush=True)

        # Physical column routing and all 10 logical LFSR identities. Default
        # 31200-clock timer, phase zero and a nonzero phase, plus restart/reset.
        bank_configs = [(3 if j<2 else 7 if j<8 else 2,2,-16,1,
                         ((44257+7919*j-1)%period)+1) for j in range(10)]
        bank_states = [[(0,c[-1],[(0,0)]*4) for c in bank_configs] for _ in range(2)]
        elapsed = 0
        with (build/"bank.txt").open("w") as out:
            for cycle in range(66000):
                reset = cycle in (0,77,81)
                av = rng.randrange(4) if cycle<1000 or cycle%1250==0 else 0
                valid = int(cycle<1000 or cycle%605==0)
                exc,inh = rng.randrange(256),rng.randrange(256)
                if reset: elapsed=0
                ticks = [int(not reset and elapsed%15600==phase) for phase in (0,17)]
                values = [int(reset),av,valid,exc,inh,*ticks]
                for b in range(2):
                    for j,c in enumerate(bank_configs):
                        if j<2:
                            accepted,e,i = (av>>j)&1,1,0
                        else:
                            pair = selected["destination_logical_nodes"].index(j)
                            accepted,e,i = valid,(exc>>pair)&1,(inh>>pair)&1
                        bank_states[b][j], result = update(bank_states[b][j],
                            accepted,e,i,ticks[b],reset,c)
                        values.extend((*result[:2],*result[4:6]))
                out.write(" ".join(map(str,values))+"\n")
                if not reset: elapsed += 1

        def run(*cmd):
            subprocess.run(cmd, cwd=build, check=True)

        files = [root/"diana_event_neuron.vhd", root/"diana_leak_timer.vhd",
                 root/"diana_localisation_bank.vhd"]
        run("ghdl","-a","--std=08",*map(str,files),str(root/"tb/diana_event_tb.vhd"),
            str(root/"tb/diana_bank_tb.vhd"))
        for name, vectors in [("diana_event_tb","core.txt"),("diana_bank_tb","bank.txt")]:
            run("ghdl","-e","--std=08",name)
            run("ghdl","-r","--std=08",name,f"-gVECTOR_FILE={vectors}",
                f"-gLFSR_BITS={bits}","--assert-level=error")
        for name in ("diana_event_neuron","diana_leak_timer","diana_localisation_bank"):
            with (build/f"{name}.netlist.vhd").open("w") as out:
                options = [] if name == 'diana_leak_timer' else [f'-gLFSR_BITS={bits}']
                subprocess.run(["ghdl","--synth","--std=08",*options,name],cwd=build,
                               stdout=out,check=True)
        netlist = (build/'diana_event_neuron.netlist.vhd').read_text()
        assert 'signal membrane : std_logic_vector (5 downto 0);' in netlist
        assert f'signal lfsr_reg : std_logic_vector ({bits-1} downto 0);' in netlist
        print(f"PASS: {bits}-bit LFSR, six-bit membrane; core, timer and bank synthesize with GHDL.")


if __name__ == "__main__":
    main()
