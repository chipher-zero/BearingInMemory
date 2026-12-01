import unittest
import numpy as np
from model import bank_columns
from optimise_activity import run_one
from rerun_symmetric_order import ROW_ORDER,DEST_ORDER,DEST_NODES


class PhysicalOrderingTests(unittest.TestCase):
    def setUp(self):
        self.p=dict(auditory_threshold=1,hidden_threshold=1,output_threshold=1,
                    synaptic_gain=1,leak_period_ns=312000,leak_prob=0,leak_step=1)
        self.events=(np.array([60000000,60000000],dtype=np.int64),
                     np.ones(2,dtype=np.int64),np.array([0,1],dtype=np.int64))

    def test_edge_inputs_reach_their_mapped_output_columns(self):
        w=np.zeros((8,8),dtype=np.int8);w[0,6]=1;w[1,7]=1
        old=run_one(self.p,bank_columns(w),self.events,1234,.25)
        new=run_one(self.p,bank_columns(w[np.ix_(ROW_ORDER,DEST_ORDER)]),
                    self.events,1234,.25,trace=True,row_nodes=ROW_ORDER,dest_nodes=DEST_NODES)
        np.testing.assert_array_equal(new[0],old[0])
        np.testing.assert_array_equal(new[7],old[7])
        self.assertEqual(new[0][-2:].tolist(),[1,1])
        self.assertEqual(new[-1][new[-1][:,1]==1,2].tolist(),[0,7])

    def test_hidden_spike_returns_to_its_new_physical_row(self):
        w=np.zeros((8,8),dtype=np.int8);w[0,0]=1;w[2,6]=1
        ev=tuple(a[:1] for a in self.events)
        raw=run_one(self.p,bank_columns(w[np.ix_(ROW_ORDER,DEST_ORDER)]),ev,1234,.25,
                    trace=True,row_nodes=ROW_ORDER,dest_nodes=DEST_NODES)
        self.assertEqual(raw[0][[0,2,8]].tolist(),[1,1,1])
        self.assertEqual(raw[-1][raw[-1][:,1]==1,2].tolist(),[0,1])
        self.assertEqual(int(raw[3].sum()),2)

    def test_explicit_identity_maps_preserve_existing_engine_results(self):
        w=np.zeros((8,8),dtype=np.int8);w[0,0]=1;w[2,6]=1;w[1,7]=1
        a=run_one(self.p,bank_columns(w),self.events,1234,.25,trace=True)
        b=run_one(self.p,bank_columns(w),self.events,1234,.25,trace=True,
                  row_nodes=np.arange(8),dest_nodes=np.arange(2,10))
        for x,y in zip(a,b):np.testing.assert_array_equal(x,y)

    def test_simultaneous_spikes_use_the_new_physical_round_robin_order(self):
        ev=(self.events[0],np.zeros(2,dtype=np.int64),np.array([1,2],dtype=np.int64))
        bank=bank_columns(np.zeros((8,8),dtype=np.int8))
        old=run_one(self.p,bank,ev,1234,.25,trace=True)
        new=run_one(self.p,bank,ev,1234,.25,trace=True,row_nodes=ROW_ORDER,dest_nodes=DEST_NODES)
        self.assertEqual(old[-1][old[-1][:,1]==1,2].tolist(),[1,2])
        physical=new[-1][new[-1][:,1]==1,2]
        self.assertEqual(physical.tolist(),[1,7])
        self.assertEqual(ROW_ORDER[physical].tolist(),[2,1])

    def test_duplicate_or_missing_mapped_neurones_are_rejected(self):
        w=bank_columns(np.zeros((8,8),dtype=np.int8))
        with self.assertRaises(ValueError):
            run_one(self.p,w,self.events,1234,.25,row_nodes=np.zeros(8,dtype=np.int64))
        with self.assertRaises(ValueError):
            run_one(self.p,w,self.events,1234,.25,dest_nodes=np.arange(8))


if __name__=='__main__':unittest.main()
