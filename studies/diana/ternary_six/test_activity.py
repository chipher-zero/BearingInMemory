import unittest
from dataclasses import replace
import numpy as np
from model import Config,stimulus
from activity_sweep import fast_stimulus


class ExcitationEventsTests(unittest.TestCase):
    def test_vectorised_excitation_matches_original_event_order(self):
        for factor in [1,2,4,8,16,32]:
            c=replace(Config(),input_packet_step_ns=100000//factor,initial_phase_ns=1726384)
            for angle in [-60.,0.,5.,60.]:
                expected=stimulus(c,angle);actual=fast_stimulus(c,angle)
                for a,b in zip(actual,expected):self.assertTrue(np.array_equal(a,b))


if __name__=='__main__':unittest.main()
