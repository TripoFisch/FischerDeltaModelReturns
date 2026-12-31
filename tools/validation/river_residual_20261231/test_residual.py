"""Time, units and limiting behavior of the shared residual forecasts."""
import unittest
import numpy as np

from residual import NOW,CLOCK,H,STEP,local_signal,route,estimates,forecast


class Controls(unittest.TestCase):
    def test_shifted_guidance(self):
        t=np.arange(-H,8*H,H)
        pulse=np.arange(len(t),dtype=float)
        earlier=np.full(len(CLOCK),2.)
        x=local_signal(earlier,(t,pulse),0)
        np.testing.assert_array_equal(x,local_signal(earlier,(t,pulse+34.),0))
        self.assertEqual(x[NOW],2.)
        self.assertEqual(x[-1],9.)

    def test_delay_and_zero(self):
        data=np.zeros(len(CLOCK))
        stream=route({"main":data},{"main":H})
        answer,_=estimates({NOW:20.},stream,stream)
        for x in answer.values():
            np.testing.assert_array_equal(x,20.)
        data[NOW+1:]=30.
        stream=route({"main":data},{"main":H})
        answer,_=estimates({NOW:20.},stream,stream)
        self.assertAlmostEqual(answer["fraction"][0],20.)
        self.assertAlmostEqual(answer["fraction"][3*H//STEP],50.)

    def test_opposed_and_constant(self):
        q=np.full((3,len(CLOCK)),40.)
        q[0,NOW+1:]=50.
        q[1:,NOW+1:]=36.
        result,_=estimates({NOW:20.},q,q)
        np.testing.assert_array_equal(result["agreement"],20.)
        q[:,NOW+1:]=50.
        result,_=estimates({NOW:20.},q,q)
        np.testing.assert_allclose(result["fraction"],25.)

    def test_future_history(self):
        data=(CLOCK[:NOW+2],np.ones(NOW+2))
        with self.assertRaises(ValueError):
            forecast({"x":data},{"x":None},0,{"x":(1.,0.)},{"x":None},"x","out")


if __name__=="__main__":
    unittest.main()
