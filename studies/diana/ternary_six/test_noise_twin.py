import unittest
import numpy as np
from noise_twin import waveform,prepare,positive_times,events,FS,NFFT
from optimise_stochastic_noise import candidates,valid_stochastic,PROB_MIN,PROB_MAX,BASE,extra_metrics


class AcousticNoiseTests(unittest.TestCase):
    def test_waveform_is_bandlimited_unit_rms(self):
        y=waveform(78127,220,440)
        f=np.fft.rfftfreq(NFFT,1/FS);power=abs(np.fft.rfft(y))**2
        outside=(f<220)|(f>440)
        self.assertLess(power[outside].sum()/power.sum(),1e-20)
        self.assertAlmostEqual(np.mean(y*y),1)

    def test_clean_ears_share_exact_delayed_source(self):
        p=prepare(78127,'low_white');tau=round(.225/343*1e9*np.sin(np.deg2rad(30)))
        t,k,s=events(p,'low_white',30)
        left=t[s==0];right=t[s==1]
        np.testing.assert_array_equal(left-tau,right[:len(left)])
        self.assertTrue(np.all(k==1));self.assertTrue(np.all(np.diff(t)>=0))

    def test_encoder_restarts_at_positive_zero_crossing(self):
        t=positive_times(np.array([-1.,1.,1.,-1.]),fs=100000,
                         step_ns=12500,start_ns=1000000,end_ns=2000000)
        np.testing.assert_array_equal(t,[1005000,1017500])

    def test_stochastic_search_cannot_use_deterministic_endpoint(self):
        self.assertFalse(valid_stochastic(BASE))
        for p in candidates(100,np.random.default_rng(71)):
            self.assertTrue(valid_stochastic(p));self.assertGreaterEqual(p['leak_prob'],PROB_MIN)
            self.assertLessEqual(p['leak_prob'],PROB_MAX)

    def test_case_error_domains_use_angle_and_trial_axes_correctly(self):
        angles=np.arange(-90,91,dtype=float)
        counts=np.zeros((8,3,len(angles),10))
        counts[:,:,:,-2]=200-angles[None,None,:]/2
        counts[:,:,:,-1]=200+angles[None,None,:]/2
        for case in extra_metrics(counts,angles,1):
            self.assertAlmostEqual(case['full_mae_deg'],0)
            self.assertAlmostEqual(case['core_mae_deg'],0)
            self.assertAlmostEqual(case['outer_mae_deg'],0)


if __name__=='__main__':unittest.main()
