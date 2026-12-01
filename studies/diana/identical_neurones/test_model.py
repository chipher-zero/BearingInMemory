"""Contracts for identical neurones, binary rails and serial event delivery."""
import unittest
from dataclasses import replace,fields
import numpy as np
from model import Config,consume,decay,simulate,BILATERAL

def events(times,sources,kinds=None):
    return (np.array(times,dtype=np.int64),np.array(kinds if kinds is not None else [0]*len(times),dtype=np.int64),np.array(sources,dtype=np.int64))

class ModelTests(unittest.TestCase):
    def test_one_common_threshold_and_gain(self):
        names={f.name for f in fields(Config)}
        self.assertIn('threshold',names);self.assertIn('synaptic_gain',names)
        self.assertFalse({'input_threshold','interneuron_threshold','output_threshold'}&names)
        with self.assertRaises(TypeError):Config(output_threshold=1)
        self.assertEqual(Config().threshold,6)
    def test_binary_gain_and_cancellation(self):
        self.assertEqual(consume(2,1,0,6,-16,3),(5,False))
        self.assertEqual(consume(3,1,0,6,-16,3),(0,True))
        self.assertEqual(consume(2,1,1,6,-16,3),(2,False))
        self.assertEqual(consume(0,0,1,6,-16,3),(-3,False))
        with self.assertRaises(ValueError):consume(0,2,0,6,-16,3)
    def test_same_integrator_for_input_hidden_and_output(self):
        c=Config(threshold=6,synaptic_gain=2,leak_prob=0,measurement_start_ns=0,measurement_end_ns=1_000_000)
        r=simulate(c,events=events(np.arange(9)*100_000,[0]*9,[1]*9))
        self.assertEqual(r['input_left'],3)
        self.assertEqual(r['row_source_counts'][2:], [1,0])
        self.assertEqual((r['left'],r['right']),(1,1))
    def test_neither_input_nor_output_fires_after_one_unit_event(self):
        c=Config(leak_prob=0,measurement_start_ns=0,measurement_end_ns=100_000)
        r=simulate(c,events=events([0],[0],[1]))
        self.assertEqual(r['emitted'],[0]*6)
        r=simulate(c,events=events([0],[0]))
        self.assertEqual((r['left'],r['right']),(0,0))
        self.assertEqual(r['final_membrane'][2:],[1,0,1,1])
    def test_iscas_bank(self):
        self.assertEqual(BILATERAL.tolist(),[[1,0,0,0,1,0,1,0],[0,0,1,0,1,0,1,0],
            [0,0,0,0,0,0,0,1],[0,0,0,0,0,1,0,0]])
    def test_six_us_valid_and_serial_hold(self):
        c=Config(leak_prob=0,measurement_start_ns=0,measurement_end_ns=100_000)
        r=simulate(c,events=events([0,0],[0,1]),trace=True)
        t=r['trace'];start=t[t[:,1]==1,0];valid=t[t[:,1]==2,0]
        self.assertTrue(np.all(valid-start==6000));self.assertTrue(np.all(np.diff(start)>=6050))
        self.assertEqual(r['source_events'],r['serviced_events'])
    def test_pending_multiplicity_and_explicit_overflow(self):
        r=simulate(Config(leak_prob=0),events=events([0]*7,[0]*7))
        self.assertEqual(r['source_events'][0],7);self.assertEqual(r['source_events'],r['serviced_events'])
        with self.assertRaises(ValueError):simulate(Config(queue_capacity=1),events=events([0,0],[0,1]))
    def test_idle_leak_and_event_independent_lfsr(self):
        c=Config(leak_period_ns=1000,leak_prob=65535,measurement_start_ns=0,measurement_end_ns=10_000)
        a=simulate(c,events=events([],[]));b=simulate(c,events=events([100],[0],[1]))
        self.assertEqual(a['final_lfsr'],b['final_lfsr'])
        self.assertEqual(b['final_membrane'][0],0)
        self.assertEqual(len(set(b['final_lfsr'])),6)
    def test_threshold_crossing_precedes_coincident_leak(self):
        c=Config(leak_period_ns=36250,leak_prob=65535,measurement_start_ns=0,measurement_end_ns=100_000)
        r=simulate(c,events=events([0]*6,[0]*6))
        self.assertEqual((r['left'],r['right']),(1,1))
    def test_gain_cannot_leave_unconsumed_threshold_crossings(self):
        with self.assertRaises(ValueError):Config(threshold=3,synaptic_gain=4).validate()
        with self.assertRaises(ValueError):Config(independent_seeds=False).validate()
    def test_leak_has_common_magnitude_towards_zero(self):
        self.assertEqual([decay(x,3) for x in [-5,-2,0,2,5]],[-2,0,0,0,2])
    def test_late_events_drain_without_being_counted(self):
        c=Config(threshold=2,synaptic_gain=2,leak_prob=0,measurement_start_ns=0,measurement_end_ns=100_000)
        r=simulate(c,events=events([99_999],[0]))
        self.assertEqual((r['left'],r['right']),(0,0))
        self.assertEqual(r['source_events'],r['serviced_events'])

if __name__=='__main__':unittest.main(verbosity=2)
