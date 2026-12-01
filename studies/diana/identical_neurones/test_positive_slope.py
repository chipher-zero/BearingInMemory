"""Guard the signed-angle slope constraint against axis and orientation flips."""
import unittest
import numpy as np
from positive_slope import constrained_score


class PositiveSlopeTests(unittest.TestCase):
    def setUp(self):
        self.angles=np.r_[np.arange(-60,-4),np.arange(5,61)].astype(float)

    def counts(self,balance):
        a=np.zeros((8,len(self.angles),6),dtype=np.int64)
        a[:,:,4]=500;a[:,:,5]=500+np.asarray(balance,dtype=np.int64)
        return a

    def test_positive_on_both_signed_branches_is_feasible(self):
        result=constrained_score(self.counts(self.angles),self.angles)
        self.assertTrue(result['feasible'])
        self.assertEqual(result['orientation'],1)
        self.assertAlmostEqual(result['negative_slope'],1.)
        self.assertAlmostEqual(result['positive_slope'],1.)

    def test_previous_negative_slopes_cannot_flip_sign_to_pass(self):
        result=constrained_score(self.counts(-self.angles),self.angles)
        self.assertFalse(result['feasible']);self.assertEqual(result['orientation'],1)
        self.assertAlmostEqual(result['negative_slope'],-1.)
        self.assertAlmostEqual(result['positive_slope'],-1.)

    def test_absolute_angle_is_not_positive_on_both_signed_branches(self):
        result=constrained_score(self.counts(np.abs(self.angles)),self.angles)
        self.assertFalse(result['feasible'])
        self.assertLess(result['negative_slope'],0)
        self.assertGreater(result['positive_slope'],0)

    def test_midline_step_and_flat_response_are_infeasible(self):
        for b in [np.sign(self.angles)*50,np.zeros_like(self.angles)]:
            self.assertFalse(constrained_score(self.counts(b),self.angles)['feasible'])

    def test_sampling_margin_rejects_unstable_positive_average(self):
        a=self.counts(self.angles)
        factors=np.array([-3,-2,-1,0,1,2,3,4])
        a[:,:,5]=500+factors[:,None]*self.angles.astype(int)
        result=constrained_score(a,self.angles)
        self.assertTrue(result['both_fitted_slopes_positive'])
        self.assertFalse(result['feasible'])


if __name__=='__main__':unittest.main()
