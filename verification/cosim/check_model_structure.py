#!/usr/bin/env python3
"""Audit the fast read-only SLX without starting MATLAB or loading the PDK."""
import json
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXP = ROOT/'models/simscape'
sys.path.insert(0, str(EXP))
from check_sky130_driver_ready import System
from check_sky130_switch_driver_ready import same_subtree, ordered
from check_sky130_array import parameters


def main():
    source = EXP/'SKY130_1S1R_DriverReady.slx'
    target = EXP/'SKY130_1S1R_InferenceReady.slx'
    matrix = json.loads((EXP/'sky130_localisation_matrix.json').read_text())
    selected = json.loads((ROOT/'studies/diana/ternary_six/stochastic_noise/symmetric_order/selected_setup.json').read_text())
    for key in ('weights', 'binary_columns', 'row_logical_nodes', 'destination_logical_nodes'):
        assert matrix[key] == selected[key], f'Python/SLX mapping differs: {key}'
    with ZipFile(source) as a, ZipFile(target) as b:
        old = System(a, 'simulink/systems/system_root.xml')
        new = System(b, 'simulink/systems/system_root.xml')
        # The cells, all selector nets, bias/routing/filtering and initial
        # states must remain identical. Readout abstraction is explicit.
        for name in ('Array', 'SL Drivers', 'Word Line Bias Driver',
                     'Floating Reference'):
            same_subtree(old.child(name), new.child(name))
        array = new.child('Array')
        cells = ordered(array, r'NV_Memristor_SKY\d*')
        assert len(cells) == 128
        for k, name in enumerate(cells):
            cfg = parameters(array.blocks[name])
            bit = matrix['binary_columns'][k//16][k%16]
            expected = matrix['LRS_initial_filament_nm'] if bit else matrix['HRS_initial_filament_nm']
            assert float(cfg['L_init_nm']) == expected, name
            assert float(cfg['T_init_K']) == matrix['initial_temperature_k'], name
        expected_root = {frozenset(net-{'Word Line Routing#lconn:2'}) for net in old.topology()}
        assert new.topology() == expected_root
        route = new.child('Word Line Routing')
        route.exact('Unselected row ground#lconn:1', *(f'Row{r} Switch#rconn:3' for r in range(8)))
        ref = new.child('Reference Divider')
        assert ref.value('Reference Resistance', 'R') == '240'
        assert ref.value('Reference Resistance', 'R_unit') == 'kOhm'
        assert ref.value('Reference Load', 'R') == '10'
        assert ref.value('Reference Load', 'R_unit') == 'kOhm'
        for col in range(16):
            channel = new.child('Column Readout').child(f'Column{col}')
            assert 'Comparator' not in channel.blocks
            assert channel.value('Comparator allowance', 'DelayTime') == '1e-6'
            assert channel.value('Comparator allowance', 'InitialOutput') in (None, '0')
            assert channel.value('Sense Load', 'R') == old.child('Column Readout').child(f'Column{col}').value('Sense Load', 'R')
            channel.exact('BL#rconn:1', 'BL Switch#lconn:2', 'BL minus REF#lconn:1')
            channel.exact('Reference#rconn:1', 'BL minus REF#rconn:2')
            channel.signal('BL above REF#out:1', 'Enabled Bit#in:1')
            channel.signal('Enabled Bit#out:1', 'Decision double#in:1')
            channel.signal('Delayed decision#out:1', 'Bit#in:1')
    report = {'passed': True, 'source_sha256': sha256(source.read_bytes()).hexdigest(),
              'plant_sha256': sha256(target.read_bytes()).hexdigest(),
              'reram_sha256': sha256((EXP/'NV_Memristor_SKY.slx').read_bytes()).hexdigest(),
              'cells': 128, 'selectors': 'unchanged electrical switches',
              'LRS_cells': sum(map(sum, matrix['binary_columns'])),
              'HRS_cells': 128-sum(map(sum, matrix['binary_columns'])),
              'initial_temperature_K': matrix['initial_temperature_k'],
              'python_selected_weights_match': True,
              'reference_ohm': [240000, 10000], 'decision_allowance_s': 1e-6,
              'scope': 'Static source-preservation/topology audit; not simulation.'}
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
