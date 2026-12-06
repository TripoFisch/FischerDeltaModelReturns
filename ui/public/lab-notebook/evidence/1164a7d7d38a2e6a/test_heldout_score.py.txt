import unittest
import numpy as np
from heldout_score import wave_answer
from predict_heldout import schedule


class HeldoutScorerTests(unittest.TestCase):
    def test_staggered_rightward_wave_phase_and_cell_support(self):
        nc,mode,dx=32,11,125.
        theta=2*np.pi*mode/nc
        omega=2*np.sqrt(9.81*40)*np.sin(theta/2)/dx
        t=np.arange(11,dtype=float)
        eta=1e-4*np.cos(theta*(np.arange(nc)[None,:]+.5)-omega*t[:,None])
        u=1e-4*np.sqrt(9.81/40)*np.cos(theta*(np.arange(nc)[None,:]+1)-omega*t[:,None])
        a={'z_top_m':eta[:,:,None],'u_ms':u[:,:,None]}
        steps=np.array([(i,1.) for i in range(10)],dtype=[('exchange',int),('h_s',float)])
        r=wave_answer({'cells':nc,'mode':mode,'dx_m':dx},t,a,steps)
        self.assertLess(r['semidiscrete']['complex_error_relative_initial_max'],1e-13)
        self.assertLess(r['semidiscrete']['phase_error_radians_max'],1e-13)
        self.assertAlmostEqual(r['amplitude_ratio_final'],1.,places=13)
        self.assertGreater(r['continuum']['complex_error_relative_initial_max'],.1)

    def test_equal_partition_exact_horizon_and_limit(self):
        for duration,cfl in [(17,.4),(37,.7),(53,.9),(3,.55)]:
            h=schedule(duration,cfl,True)
            self.assertAlmostEqual(sum(h),duration,places=12)
            self.assertEqual(min(h),max(h))
            self.assertLessEqual(max(h),cfl*125/np.sqrt(9.81*40))


if __name__=='__main__':unittest.main()
