"""Isolate confluence, travel time and observation behavior."""
import unittest
import numpy as np

from replay import H, NOW, STEP, CLOCK
from transit import estimators, resolution


class TransitTest(unittest.TestCase):
    def setUp(self):
        self.tau = 48*H
        self.prior = np.full((3,NOW+1),25.)
        self.path = np.full((3,len(CLOCK)),25.)
        self.control = np.full(len(CLOCK)-NOW-1,20.)
        self.history = {i:20. for i in range(NOW+1)}

    def run_case(self, guided):
        return estimators(self.history,self.prior,self.path,guided,self.control,self.tau)

    def test_stationary(self):
        for result in self.run_case(self.path).values():
            np.testing.assert_allclose(result,self.control)

    def test_main_and_branch(self):
        i = 12*H//STEP
        j = 4*H//STEP
        self.path[:,NOW+1+i:] += 6.
        guided = self.path.copy()
        guided[:,NOW+1+j:] += 2.
        result = self.run_case(guided)
        for key, values in result.items():
            a = 0 if key=="transit" else 2
            np.testing.assert_allclose(values[:j],20.)
            np.testing.assert_allclose(values[j:i],20.+a)
            np.testing.assert_allclose(values[i:i+48],26.+a)
            np.testing.assert_array_equal(values[60*H//STEP-1:],self.control[60*H//STEP-1:])

    def test_disagreement_and_history(self):
        guided = self.path.copy()
        guided[:2,NOW+1:] += 6.
        guided[-1,NOW+1:] -= 1.
        result = self.run_case(guided)
        np.testing.assert_allclose(result["sparse"],self.control)
        self.assertGreater(result["branch"][0],20.)
        np.testing.assert_array_equal(resolution({NOW:1.},5),np.zeros(5))
        self.history[NOW+1] = 9.
        with self.assertRaises(AssertionError):
            self.run_case(self.path)

    def test_sparse_decrease(self):
        self.history = {i: i/10. for i in range(NOW+1)}
        guided = self.path.copy()
        guided[:,NOW+1:] -= 6.
        values = self.run_case(guided)["sparse"]
        self.assertAlmostEqual(values[0],self.history[NOW]-5.9)
        self.assertAlmostEqual(values[80],self.history[NOW]-1.2)


if __name__=="__main__":
    unittest.main()
