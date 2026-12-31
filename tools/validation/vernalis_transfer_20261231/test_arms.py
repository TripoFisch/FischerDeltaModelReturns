"""Check physical transfer limits and clock isolation."""
import unittest
import numpy as np

from replay import CLOCK,NOW,H,STEP,profiles
from two_arms import DONORS,SITES,MAIN,ARMS,waves,donors,boundary,travel


class Fixed:
    def velocity(self,q):
        return 2./3.


class TestTransfer(unittest.TestCase):
    def test_step_and_balance(self):
        zero={s:np.zeros(len(CLOCK)) for s in DONORS}
        times={MAIN:3*H,ARMS[0]:H,ARMS[1]:H/2}
        np.testing.assert_array_equal(waves(zero,times),0.)
        flow={s:values+10. for s,values in zero.items()}
        first=waves(flow,times)
        np.testing.assert_allclose(first,30.)
        flow[ARMS[0]][NOW:]+=5.
        result=waves(flow,times)
        np.testing.assert_allclose(result[0,:NOW+H//STEP],30.)
        np.testing.assert_allclose(result[0,NOW+H//STEP:],35.)

    def test_future_record(self):
        records={s:(CLOCK[:NOW+1],np.ones(NOW+1)) for s in SITES}
        self.assertIsNotNone(donors(records,0))
        records[MAIN]=(CLOCK[:NOW+2],np.ones(NOW+2))
        with self.assertRaises(ValueError):
            donors(records,0)

    def test_path_clock(self):
        flow={s:np.full(len(CLOCK),30.) for s in DONORS}
        path={MAIN:(20000.,0.),ARMS[0]:(3000.,2000.),ARMS[1]:(500.,6000.)}
        short,long=travel(flow,path,{s:Fixed() for s in DONORS})
        self.assertEqual(short[MAIN],long[MAIN])
        self.assertLess(short[ARMS[1]],short[ARMS[0]])
        self.assertGreater(long[ARMS[1]],long[ARMS[0]])

    def test_bridge_equivalence(self):
        data=np.full(len(CLOCK),33.)
        t=np.arange(-H,180*H,H)
        forcing=(t,30.+np.sin(t/H))
        ref=profiles({"GRL":data,"11421000":data},{"GRIC1":forcing,"MRYC1":forcing},0)
        old,changed=boundary(data,forcing,0)
        np.testing.assert_array_equal(old,ref["GRL"]["join"])
        np.testing.assert_array_equal(changed,ref["GRL"]["change"])


if __name__=="__main__":
    unittest.main()
