"""Bearing selection must reject a midline-only answer and expose reversals."""
import unittest
import numpy as np
from optimise import score


class BearingObjectiveTests(unittest.TestCase):
    def setUp(self):
        self.angles=np.r_[np.arange(-60,-4),np.arange(5,61)].astype(float)

    def counts(self,balance):
        a=np.zeros((4,len(self.angles),6),dtype=np.int64)
        a[:,:,4]=200
        a[:,:,5]=200+np.asarray(balance,dtype=np.int64)
        return a

    def test_midline_step_has_no_bearing_information(self):
        result=score(self.counts(np.sign(self.angles)*100),self.angles)
        self.assertEqual(result['score'],.5)
        self.assertEqual(result['worst_interval_5deg'],.5)

    def test_monotone_branches_have_perfect_ordering(self):
        result=score(self.counts(self.angles),self.angles)
        self.assertAlmostEqual(result['score'],1.)
        self.assertEqual(result['orientation'],1)
        self.assertEqual(result['fraction_5deg_pairs_at_95'],1.)

    def test_reversal_is_visible_and_frozen_orientation_is_respected(self):
        balance=self.angles.copy()
        balance[(self.angles>=30)&(self.angles<=60)]-=80
        result=score(self.counts(balance),self.angles,orientation=1)
        self.assertEqual(result['worst_interval_5deg'],0.)
        self.assertLess(result['score'],.65)
        reversed_result=score(self.counts(-self.angles),self.angles,orientation=1)
        self.assertEqual(reversed_result['score'],0.)


if __name__=='__main__':
    unittest.main()
