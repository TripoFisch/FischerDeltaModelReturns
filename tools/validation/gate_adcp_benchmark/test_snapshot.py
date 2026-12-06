import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from snapshot import barycentric, vertical_average


class NativeOperatorTests(unittest.TestCase):
    def test_containment_and_outside_refusal(self):
        triangle=[[0,0],[1,0],[0,1]]
        self.assertEqual(barycentric([.25,.25],triangle).tolist(),[.5,.25,.25])
        self.assertIsNone(barycentric([2,2],triangle))
    def test_exact_overlap_and_no_bed_extrapolation(self):
        self.assertEqual(vertical_average([0,1,3],[2,4],[4,8],.5,1.5),(3,6))
        self.assertIsNone(vertical_average([0,1,3],[2,4],[4,8],2.9,3.1))
    def test_nonfinite_used_layer_and_wrong_order_refused(self):
        self.assertIsNone(vertical_average([0,1,3],[2,float('nan')],[4,8],.5,1.5))
        self.assertIsNone(vertical_average([0,3,1],[2,4],[4,8],.5,1.5))
    def test_nonfinite_interfaces_and_bounds_refused(self):
        for edges,lo,hi in [([0,float('nan'),3],.5,1.5),([0,1,float('inf')],.5,1.5),([0,1,3],float('nan'),1.5),([0,1,3],.5,float('inf'))]:
            self.assertIsNone(vertical_average(edges,[2,4],[4,8],lo,hi))


if __name__=='__main__':unittest.main()
