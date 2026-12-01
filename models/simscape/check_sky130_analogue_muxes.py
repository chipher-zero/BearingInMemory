"""Prepare exact rewiring and verify the separate transistor-mux array checkpoint."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from check_sky130_driver_ready import System, recorded_path
from check_sky130_array import parameters as device_parameters


def parameters(block):
    values = device_parameters(block)
    fields = {"Port", "Side", "PortDimensions", "OutDataTypeStr", "Gain", "Bias",
              "Value", "Operator", "Inputs", "Outputs", "Unit", "ReferencedSubsystem",
              "FilteringAndDerivatives", "SimscapeFilterOrder", "InputFilterTimeConstant",
              "Commented", "SourceBlock", "SourceType"}
    values.update({p.get("Name"): p.text for p in block.findall("P") if p.get("Name") in fields})
    return values

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1] / 'build/sky130_analogue_muxes'
SOURCE = HERE / 'SKY130_1T1R_DriverReady.slx'
REFERENCE = HERE / 'SKY130_1T1R_ReadOut_Muxes.slx'
OUTPUT = HERE / 'SKY130_8x16_AnalogueMuxes.slx'
PLAN = WORK / 'wiring_plan.json'
INPUTS = [SOURCE, REFERENCE, HERE / 'NV_Memristor_SKY.slx']


def hashes():
    return {str(p): sha256(p.read_bytes()).hexdigest() for p in INPUTS}


def scope_plan(system, path, swaps, controls):
    mapping = {}
    for old, new, template in swaps:
        # SPDT positive control is ground; CMOS CTLR is ground-referenced.
        for old_port, new_port in [('lconn:1', None), ('rconn:1', 'rconn:2'),
                                   ('lconn:2', 'rconn:1'), ('rconn:2', 'lconn:1'),
                                   ('rconn:3', 'lconn:2')]:
            mapping[f'{old}#{old_port}'] = f'{new}#{new_port}' if new_port else None
    nets = []
    for net in system.nets.values():
        mapped = sorted(p for end in net if (p := mapping.get(end, end)) is not None)
        assert len(mapped) >= 2, (path, net)
        nets.append(mapped)
    return dict(path=path, swaps=[dict(old=a, new=b, template=c) for a,b,c in swaps],
                controls=controls, nets=nets,
                signals=[sorted(net) for net in system.signal_nets])


def prepare():
    assert not OUTPUT.exists(), f'Refusing to replace {OUTPUT}'
    WORK.mkdir(parents=True, exist_ok=True)
    with ZipFile(SOURCE) as z:
        root = System(z, 'simulink/systems/system_root.xml')
        scopes = [scope_plan(root.child('Word Line Routing'), 'Word Line Routing',
                  [(f'Row{r} Switch', f'Row{r} Analogue Mux', 'Subsystem') for r in range(8)],
                  ['Switch On Level', 'Switch Off Level'])]
        readout = root.child('Column Readout')
        for col in range(16):
            scopes.append(scope_plan(readout.child(f'Column{col}'), f'Column Readout/Column{col}',
                          [('BL Switch', 'BL Analogue Mux', 'Subsystem1')],
                          ['Control High', 'Control Off']))
    PLAN.write_text(json.dumps(dict(source_hashes=hashes(), scopes=scopes), indent=2)+'\n')
    print(f'Prepared 24 mux replacements in {len(scopes)} scopes: {PLAN}')


def resolve(root, path):
    for part in path.split('/'):
        root = root.child(part)
    return root


def compare_unchanged(actual, expected):
    assert set(actual.blocks) == set(expected.blocks), 'Changed block membership'
    assert actual.topology() == expected.topology(), 'Changed electrical topology'
    assert {frozenset(n) for n in actual.signal_nets} == {frozenset(n) for n in expected.signal_nets}
    for name in expected.blocks:
        assert actual.blocks[name].get('BlockType') == expected.blocks[name].get('BlockType'), name
        assert parameters(actual.blocks[name]) == parameters(expected.blocks[name]), f'Parameters changed: {name}'
        if actual.blocks[name].find('System') is not None:
            compare_unchanged(actual.child(name), expected.child(name))


def check():
    plan = json.loads(PLAN.read_text())
    expected = {str(recorded_path(path)):digest for path,digest in plan['source_hashes'].items()}
    assert hashes() == expected, 'An input changed since preparation'
    with ZipFile(OUTPUT) as z, ZipFile(SOURCE) as sz, ZipFile(REFERENCE) as rz:
        root = System(z, 'simulink/systems/system_root.xml')
        source = System(sz, 'simulink/systems/system_root.xml')
        reference = System(rz, 'simulink/systems/system_root.xml')
        assert set(root.blocks) == set(source.blocks)
        assert root.topology() == source.topology()
        assert {frozenset(n) for n in root.signal_nets} == {frozenset(n) for n in source.signal_nets}
        # Every subtree outside the two changed routing areas must be identical.
        for name in source.blocks:
            assert parameters(root.blocks[name]) == parameters(source.blocks[name]), name
            if root.blocks[name].find('System') is not None and name not in ('Word Line Routing', 'Column Readout'):
                compare_unchanged(root.child(name), source.child(name))
        readout, old_readout = root.child('Column Readout'), source.child('Column Readout')
        assert readout.topology() == old_readout.topology()
        assert {frozenset(n) for n in readout.signal_nets} == {frozenset(n) for n in old_readout.signal_nets}
        assert set(readout.blocks) == set(old_readout.blocks)
        for name in old_readout.blocks:
            assert parameters(readout.blocks[name]) == parameters(old_readout.blocks[name]), name
        count = 0
        for scope in plan['scopes']:
            actual = resolve(root, scope['path'])
            old = resolve(source, scope['path'])
            removed = {s['old'] for s in scope['swaps']}
            added = {s['new'] for s in scope['swaps']}
            assert set(actual.blocks) == set(old.blocks) - removed | added
            assert actual.topology() == {frozenset(n) for n in scope['nets']}, scope['path']
            assert {frozenset(n) for n in actual.signal_nets} == {frozenset(n) for n in scope['signals']}
            for name in set(old.blocks) - removed - set(scope['controls']):
                assert parameters(actual.blocks[name]) == parameters(old.blocks[name]), (scope['path'], name)
                if actual.blocks[name].find('System') is not None:
                    compare_unchanged(actual.child(name), old.child(name))
            gain, offset = scope['controls']
            for name, key, value in [(gain, 'Gain', '3.3'), (offset, 'Bias', '0')]:
                before, after = parameters(old.blocks[name]), parameters(actual.blocks[name])
                got = actual.value(name,key)
                # Simulink omits a Bias value equal to its library default.
                if key == 'Bias' and got is None:
                    got = '0'
                assert got == value, (scope['path'], name, key, got, value)
                # The rest of each control block must remain identical.
                before.pop(key, None); after.pop(key, None)
                assert before == after, (scope['path'], name)
            for swap in scope['swaps']:
                compare_unchanged(actual.child(swap['new']), reference.child(swap['template']))
                count += 1
        assert count == 24
        array = root.child('Array')
        assert sum(n.startswith('N-Channel MOSFET') for n in array.blocks) == 128
        assert sum(n.startswith('NV_Memristor_SKY') for n in array.blocks) == 128
        # No ideal SPDT/SPST component may remain anywhere in the new archive.
        for entry in z.namelist():
            if entry.startswith('simulink/systems/') and entry.endswith('.xml'):
                contents = z.read(entry).decode()
                assert 'ee.switches.spdt' not in contents and 'ee.switches.spst' not in contents, entry
    result = dict(status='structural_checks_passed', muxes=count, rows=8, columns=16,
                  nmos_cell_selectors=128, reram_cells=128, control_volts=[0,3.3],
                  source_hashes=plan['source_hashes'], output_sha256=sha256(OUTPUT.read_bytes()).hexdigest(),
                  transient_qualified=False, spice_qualified=False,
                  inherited_unused_ports=['Column Readout/Column2/In2','Column Readout/Column2/Out3'])
    (WORK/'structural_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS: all 24 CMOS muxes match supplied transistor circuits and exact expected nets.')
    print('PASS: all 128 NMOS/ReRAM cells, states, other peripherals, interface and E/I wiring preserved.')
    print('PASS: 0/3.3 V controls; no ideal SPDT/SPST; input source hashes unchanged.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    prepare() if args.prepare else check()
