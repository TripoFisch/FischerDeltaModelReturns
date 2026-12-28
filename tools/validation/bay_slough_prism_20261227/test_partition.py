"""The second leg may have the opposite network orientation."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from partition import account


def test_reverse_leg_and_lateral():
    # 10 enters the junction and splits into 4 and 6. The second
    # junction receives that 4 and one lateral. Two go into storage.
    q=np.array([[[10,10],[-2,-4],[6,6],[3,3]]]*2,dtype=float)
    v=dict(ids=[379,380,381,382],edges=np.array([[1,2],[3,2],[2,4],[3,5]]),
           q=q,v=np.array([[1000]*4,[1000,1600,1000,1000]]),step=np.ones((2,1)),xnodes=[3])
    meta={"active":[2,3,4],"unsupported":[4]}
    target,groups,skipped=account(v,meta,379,False)
    assert skipped==[4]
    assert groups["junction_2"]["channel_380"][0]==4
    for g in groups.values():
        assert np.array_equal(target,sum(g.values()))
