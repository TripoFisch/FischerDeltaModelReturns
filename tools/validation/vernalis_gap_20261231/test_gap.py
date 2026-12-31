"""A delayed observation is eligible only when both sides bracket the event."""
import unittest
from gap_scan import H,STEP, review


class Gap(unittest.TestCase):
    def test_delayed_change(self):
        values={i*STEP:10. for i in range(-100,-3)}
        values[0]=30.
        self.assertEqual(review(values,sorted(values),0)["status"],"missing_side")
        values[STEP]=10.
        self.assertEqual(review(values,sorted(values),0)["status"],"review")
        values[STEP]=33.
        self.assertEqual(review(values,sorted(values),0)["status"],"ordinary")
        del values[STEP]
        values[7*H]=10.
        self.assertEqual(review(values,sorted(values),0)["status"],"gap_over_six_hours")


if __name__=="__main__":
    unittest.main()
