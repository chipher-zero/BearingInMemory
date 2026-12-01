"""Arithmetic checks for the bit-bounded Python rerun against the old model."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from studies.diana.miniaturised import engine
from studies.diana.identical_neurones import model as reference


class MiniaturisedTests(unittest.TestCase):
    def test_every_selected_membrane_and_binary_input(self):
        for threshold in (3,7,2):
            for v in range(-16,threshold):
                for exc in (0,1):
                    for inh in (0,1):
                        actual=engine.consume(v,exc,inh,threshold,-16,2)
                        expected=reference.consume(v,exc,inh,threshold,-16,2)
                        self.assertEqual(actual,expected)
                        self.assertTrue(-32 <= actual[0] <= 31)

    def test_guard_bit_at_full_supported_parameter_limits(self):
        for gain in range(1,32):
            for v in range(-32,31):
                for exc,inh in ((0,0),(1,0),(0,1),(1,1)):
                    self.assertEqual(engine.consume(v,exc,inh,31,-32,gain),
                                     reference.consume(v,exc,inh,31,-32,gain))

    def test_every_six_bit_value_and_supported_leak_step(self):
        for v in range(-32,32):
            for step in range(1,32):
                self.assertEqual(engine.decay(v,step),reference.decay(v,step))

    def test_storage_preserves_all_signed_six_bit_values(self):
        for v in range(-32,32):
            self.assertEqual(engine.signed6(v),v)
        for v in (-33,32):
            with self.assertRaisesRegex(ValueError,'overflow'):
                engine.signed6(v)

    def test_out_of_range_parameters_fail(self):
        with self.assertRaises(ValueError):
            engine.consume(0,1,0,32,-16,2)
        with self.assertRaises(ValueError):
            engine.decay(0,32)


if __name__=='__main__':
    unittest.main()
