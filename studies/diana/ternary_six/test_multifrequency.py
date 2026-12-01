import unittest
from dataclasses import replace
import numpy as np
from model import bank_columns,original_map
from optimise_activity import measure,FIXED
from optimise_multifrequency import BASE,hz,measure_frequency,score,TRAIN_STEPS,DEV_STEPS


class MultiToneTests(unittest.TestCase):
    def test_tone_range_and_disjoint_frequency_partitions(self):
        self.assertEqual(hz(0),220);self.assertEqual(hz(24),880)
        self.assertFalse(set(TRAIN_STEPS)&set(DEV_STEPS))
        held=set(range(25))-set(TRAIN_STEPS)-set(DEV_STEPS)
        self.assertEqual(len(held),16)

    def test_300hz_extension_matches_original_engine_wrapper(self):
        angles=np.array([-60.,0.,60.]);w=original_map(6)
        old=dict(seeds=[19287],onsets_ns=[1728345],leak_fractions=[.37])
        new=dict(seeds=old['seeds'],tone_fractions=[1728345/(1e9/300)],leak_fractions=old['leak_fractions'])
        a,_=measure(BASE,bank_columns(w),angles,old)
        b,_=measure_frequency(BASE,bank_columns(w),angles,new,300.)
        np.testing.assert_array_equal(a,b)

    def test_one_common_line_cannot_hide_frequency_dependent_slopes(self):
        angles=np.arange(-90,91,5,dtype=float)
        def counts(slopes):
            b=np.array([s*angles for s in slopes])
            return np.tile(np.stack([300-b/2,300+b/2],axis=-1)[:,None,:,:],(1,4,1,1))
        perfect=score(counts([1,1]),angles)
        varying=score(counts([1,2]),angles)
        self.assertAlmostEqual(perfect['loss'],0)
        self.assertGreater(varying['global_rmse_deg'],10)

    def test_flat_outputs_rejected(self):
        angles=np.arange(-90,91,5,dtype=float)
        m=score(np.zeros((2,4,len(angles),2)),angles)
        self.assertTrue(m['flat']);self.assertFalse(m['feasible'])


if __name__=='__main__':unittest.main()
