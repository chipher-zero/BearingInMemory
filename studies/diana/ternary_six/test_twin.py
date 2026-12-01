import unittest
from dataclasses import replace
import numpy as np
from model import Config,bank_columns,original_map,simulate,thresholds
from decoder import cross_validated
from studies.diana.identical_neurones.model import simulate as reference_simulate


class BankTests(unittest.TestCase):
    def test_dimensions_and_exclusive_binary_rails(self):
        w=np.zeros((8,8),dtype=np.int8);w[0,0]=1;w[0,1]=-1
        b=bank_columns(w)
        self.assertEqual(b.shape,(8,16))
        self.assertEqual(b[0,:6].tolist(),[1,0,0,1,0,0])
        self.assertTrue(np.all(b[:,::2]+b[:,1::2]<=1))
        w[0,0]=2
        with self.assertRaises(ValueError):bank_columns(w)

    def test_threshold_profiles_are_explicit(self):
        self.assertEqual(thresholds('6/6/6',6).tolist(),[6]*10)
        self.assertEqual(thresholds('6/3/1',6).tolist(),[6,6]+[3]*6+[1,1])

    def test_two_hidden_control_matches_existing_twin(self):
        c=Config()
        for angle in [-60,0,30,60]:
            a=simulate(c,original_map(2),angle)
            b=reference_simulate(c,angle)
            self.assertEqual(a['counts'].tolist(),[*b['row_source_counts'],b['left'],b['right']])
            self.assertTrue(np.array_equal(a['source_events'],a['serviced_events']))

    def test_eighth_source_reaches_sixteenth_column(self):
        w=np.zeros((8,8),dtype=np.int8);w[7,7]=1
        events=(np.array([0],dtype=np.int64),np.array([0],dtype=np.int64),np.array([7],dtype=np.int64))
        c=Config(profile='6/3/1',measurement_start_ns=0,measurement_end_ns=100000)
        r=simulate(c,w,events=events,trace=True)
        self.assertEqual(r['counts'][-1],1)
        valid=r['trace'][r['trace'][:,1]==2]
        self.assertEqual(valid[0,:3].tolist(),[6000,2,7])

    def test_simultaneous_sources_are_all_serviced(self):
        w=np.zeros((8,8),dtype=np.int8)
        events=(np.zeros(8,dtype=np.int64),np.zeros(8,dtype=np.int64),np.arange(8,dtype=np.int64))
        c=Config(measurement_start_ns=0,measurement_end_ns=100000)
        r=simulate(c,w,events=events)
        self.assertEqual(r['source_events'].tolist(),[1]*8)
        self.assertEqual(r['serviced_events'].tolist(),[1]*8)

    def test_recurrent_runaway_is_rejected(self):
        w=np.zeros((8,8),dtype=np.int8);w[:,:6]=1
        events=(np.arange(6,dtype=np.int64)*10000,np.zeros(6,dtype=np.int64),np.zeros(6,dtype=np.int64))
        c=Config(profile='6/3/1',leak_prob=0,max_row_events=200,
            measurement_start_ns=0,measurement_end_ns=100000)
        with self.assertRaisesRegex(ValueError,'budget|drain|overflow'):
            simulate(c,w,events=events)

    def test_ten_distinct_idle_lfsr_states(self):
        events=(np.array([],dtype=np.int64),)*3
        r=simulate(Config(measurement_start_ns=0,measurement_end_ns=10000000),np.zeros((8,8),dtype=np.int8),events=events)
        self.assertEqual(len(set(r['final_lfsr'].tolist())),10)
        self.assertEqual(r['rows'],0)


class DecoderTests(unittest.TestCase):
    def setUp(self):self.angles=np.r_[np.arange(-60,-4,5),np.arange(5,61,5)]

    def test_constant_outputs_cannot_claim_bearing(self):
        r=cross_validated(np.zeros((4,24,2)),self.angles)
        self.assertAlmostEqual(r['global_mae_deg'],32.5)
        self.assertAlmostEqual(r['within_side_mae_deg'],15.)
        self.assertAlmostEqual(r['loss'],23.75)

    def test_pair_counts_decode_without_assuming_orientation(self):
        x=np.empty((4,24,2));x[:,:,0]=100+self.angles;x[:,:,1]=100-self.angles
        for a in [x,x[:,:,::-1]]:
            self.assertLess(cross_validated(a,self.angles)['global_mae_deg'],1e-7)

    def test_no_information_is_not_a_left_right_success(self):
        x=np.zeros((4,24,2));x[:,:,0]=np.sign(self.angles)+1
        r=cross_validated(x,self.angles)
        self.assertAlmostEqual(r['within_side_mae_deg'],15.)
        self.assertGreater(r['loss'],14)


if __name__=='__main__':unittest.main()
