import unittest
from model import Config,original_map,simulate
from profile_run import vector,simulate_profile


class FixedProfileTests(unittest.TestCase):
    def test_role_threshold_vector_includes_frontend_change(self):
        self.assertEqual(vector('12/6/3',6).tolist(),[12,12]+[6]*6+[3,3])

    def test_explicit_engine_call_matches_existing_profiles(self):
        w=original_map(6)
        for profile in ['6/6/6','6/3/1']:
            c=Config(profile=profile)
            a=simulate(c,w,30)
            b=simulate_profile(c,w,30,profile)
            self.assertEqual(a['counts'].tolist(),b['counts'].tolist())
            self.assertEqual(a['source_events'].tolist(),b['source_events'].tolist())

    def test_input_12_is_actually_integrated_at_12(self):
        w=original_map(6);c=Config()
        six=simulate_profile(c,w,30,'6/6/6')['counts']
        twelve=simulate_profile(c,w,30,'12/6/3')['counts']
        self.assertLess(twelve[0],six[0]);self.assertLess(twelve[1],six[1])


if __name__=='__main__':unittest.main()
