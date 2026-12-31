"""Physical and limiting behavior of the three outlet updates."""
import unittest
import numpy as np

from arrival import update, weights, NOW, DAY, H, STEP


class Pulse(unittest.TestCase):
    def test_stationary_and_no_spread(self):
        history = {i: 20. for i in range(NOW+1)}
        prior = np.full((3,NOW+1), 20.)
        stopped = np.full((3,NOW+97), 20.)
        output, info = update(history, prior, stopped, np.full(1344,20.), H)
        for result in output.values():
            np.testing.assert_allclose(result, 20.)
        np.testing.assert_allclose(info["weights"], np.full(3,1/3))

    def test_late_step_only_arrives_once(self):
        history = {NOW: 20.}
        prior = np.full((3,NOW+1), 20.)
        stopped = np.full((3,NOW+97), 60.)
        stopped[:, :NOW+25] = 50.
        output, info = update(history, prior, stopped, np.full(1344,26.), 2*H)
        self.assertEqual(info["prior_alignment"], 0)
        np.testing.assert_allclose(output["travelling"][:24], 20.)
        np.testing.assert_allclose(output["travelling"][24:72], 30.)
        for result in output.values():
            np.testing.assert_array_equal(result[DAY//STEP-1:], np.full(1249,26.))
        self.assertTrue(np.all(np.diff(output["storage"][:96]) >= -1.e-10))

    def test_clock_selection_and_reversal(self):
        h = np.sin(np.arange(NOW+1)*.23)
        prior = np.stack((np.roll(h, 6), h, np.roll(h, -9)))
        history = dict(enumerate(h))
        a, _ = weights(history,prior)
        b, _ = weights(history,prior[::-1])
        np.testing.assert_allclose(a,b[::-1])
        self.assertGreater(a[1], .75)
        fallback, n = weights({NOW: 1.},prior)
        self.assertEqual(n,0)
        np.testing.assert_allclose(fallback, np.full(3,1/3))

    def test_missing_and_future_history(self):
        values = np.ones(1344)
        with self.assertRaises(AssertionError):
            update({NOW+1: 1000.},np.ones((3,NOW+1)),np.ones((3,NOW+97)),values,H)


if __name__ == "__main__":
    unittest.main()
