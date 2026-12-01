import unittest
from dataclasses import replace

import numpy as np

from activity_sweep import fast_stimulus
from decoder import cross_validated
from model import bank_columns, original_map, _simulate
from optimise_activity import BASELINE, FIXED, candidates, key, run_one, threshold_vector
from profile_run import vector


class ActivityOptimisationTests(unittest.TestCase):
    def test_role_ties_and_no_multi_spike_per_event_parameters(self):
        self.assertEqual(threshold_vector(BASELINE).tolist(), [12, 12] + [6]*6 + [3, 3])
        with self.assertRaises(ValueError):
            threshold_vector({**BASELINE, 'synaptic_gain': 4})

    def test_reference_matches_previous_8x_engine_call(self):
        c = replace(FIXED, seed=34873, initial_phase_ns=123456)
        events = fast_stimulus(c, 25.)
        bank = bank_columns(original_map(6))
        actual = run_one(BASELINE, bank, events, c.seed, .25)
        expected = _simulate(*events, bank, vector('12/6/3', 6), 1,
            c.settle_ns, c.hold_ns, c.spike_latency_ns, c.leak_period_ns,
            250000, c.leak_prob, c.leak_step, c.floor, c.seed,
            c.independent_seeds, 0, c.measurement_start_ns, c.measurement_end_ns,
            c.queue_capacity, c.raw_pulse_width_ns, False, c.max_row_events)
        for a, b in zip(actual, expected):
            np.testing.assert_array_equal(a, b)

    def test_search_always_includes_exact_reference(self):
        params = candidates(80, np.random.default_rng(143))
        self.assertIn(key(BASELINE), [key(p) for p in params])
        for p in params:
            self.assertEqual(len(threshold_vector(p)), 10)

    def test_decoder_objective_accepts_negative_tuning_slopes(self):
        angles = np.array([-60., -30., -5., 5., 30., 60.])
        rising = np.stack([angles+60, angles+70], axis=-1)
        counts = np.tile(rising, (4, 1, 1))
        positive = cross_validated(counts, angles)['loss']
        negative = cross_validated(150-counts, angles)['loss']
        self.assertLess(positive, .001)
        self.assertAlmostEqual(positive, negative)


if __name__ == '__main__':
    unittest.main()
