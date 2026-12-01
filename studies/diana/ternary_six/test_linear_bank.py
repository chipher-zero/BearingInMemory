import unittest
import numpy as np
from linear_bank import metrics, individual, split, mutate_item
from model import bank_columns, original_map
from optimise_activity import BASELINE
from train import RP, CP, pack, unpack


class DirectBalanceTests(unittest.TestCase):
    def setUp(self):
        self.x=np.arange(-60,61,5,dtype=float)

    def counts(self,b):
        return np.tile(np.stack([200-b/2,200+b/2],axis=-1),(4,1,1))

    def test_perfect_line_of_either_sign_is_feasible(self):
        for sign in [-1,1]:
            m=metrics(self.counts(sign*self.x),self.x)
            self.assertTrue(m['feasible'])
            self.assertAlmostEqual(m['loss'],0)
            self.assertEqual(m['dominance_fraction_of_mean_angles'],1)

    def test_unbiased_silence_is_not_a_solution(self):
        m=metrics(self.counts(np.zeros_like(self.x)),self.x)
        self.assertFalse(m['feasible']);self.assertTrue(m['flat'])

    def test_offset_is_not_subtracted_to_hide_a_favoured_output(self):
        m=metrics(self.counts(self.x+20),self.x)
        self.assertFalse(m['feasible'])
        self.assertGreater(m['mirror_rmse_deg'],0)
        self.assertAlmostEqual(m['center_offset_equivalent_deg'],20)

    def test_same_dominant_output_at_all_angles_fails(self):
        m=metrics(self.counts(-100+np.abs(self.x)+self.x/10),self.x)
        self.assertFalse(m['feasible'])
        self.assertGreater(m['reversal_penalty_deg'],0)
        self.assertLess(m['dominance_fraction_of_mean_angles'],1)

    def test_straight_line_beats_sinusoidal_balance(self):
        line=metrics(self.counts(self.x),self.x)
        sinus=metrics(self.counts(60*np.sin(self.x*np.pi/90)),self.x)
        self.assertLess(line['loss'],sinus['loss'])
        self.assertGreater(sinus['mean_curve_reversals'],0)

    def test_mutation_preserves_mirrored_ternary_routes(self):
        rng=np.random.default_rng(763)
        item=individual(pack(original_map(6)),BASELINE)
        for _ in range(100):
            item=mutate_item(item,rng,[BASELINE])
            genes,p=split(item);w=unpack(genes)
            np.testing.assert_array_equal(w,w[RP][:,CP])
            self.assertTrue(np.isin(w,[-1,0,1]).all())
            rails=bank_columns(w)
            self.assertTrue(np.all(rails[:,::2]+rails[:,1::2]<=1))


if __name__=='__main__':unittest.main()
