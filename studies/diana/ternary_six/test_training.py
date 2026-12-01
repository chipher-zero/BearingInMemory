import unittest
import numpy as np
from train import unpack,pack,mutate,initial_maps,init_worker,worker,ROWS,DEST,RP,CP
from model import bank_columns,original_map


class RoutingTests(unittest.TestCase):
    def test_mirror_encoding_and_every_rail(self):
        rng=np.random.default_rng(7)
        for genes in initial_maps(rng,20):
            w=unpack(genes)
            self.assertEqual(pack(w),genes)
            self.assertTrue(np.array_equal(w,w[RP][:,CP]))
            self.assertTrue(np.isin(bank_columns(w),[0,1]).all())
            self.assertEqual(len(genes),32)
        self.assertEqual(len(ROWS),8);self.assertEqual(len(DEST),8)

    def test_mutations_cannot_produce_nonternary_connections(self):
        rng=np.random.default_rng(2)
        for size in [32,64]:
            g=tuple([0]*size)
            for _ in range(100):g=mutate(g,rng,untied=(size==64))
            self.assertEqual(len(g),size)
            self.assertTrue(set(g)<={-1,0,1})

    def test_training_checks_both_fixed_profiles(self):
        init_worker(dict(seeds=[2,3,4],onsets_ns=[0,100,200],leak_fractions=[0,.2,.7]),
            np.array([-60.,-5.,5.,60.]))
        result=worker(original_map(6))
        self.assertFalse(result['invalid'])
        self.assertAlmostEqual(result['loss'],.5*(result['loss_666']+result['loss_631']))


if __name__=='__main__':unittest.main()
