import numpy as np
from clock_rule import H, estimate, evidence

RULE={"open_above":30.,"max_gap_h":8}


def records():
    t=np.arange(-48,10)*H
    return np.column_stack((t,np.where(t<=-2*H,45.,0.),t))


def test_real_closure():
    a=records()
    assert estimate(a,0,RULE,receipt=True)==(False,True)
    assert estimate(a,6*H,RULE,receipt=True)==(False,False)
    assert evidence(a,0,RULE) is False


def test_slack_and_future():
    a=records()
    decision=estimate(a,0,RULE,receipt=True)
    a[a[:,0]>0,1]=-40.
    assert estimate(a,0,RULE,receipt=True)==decision
    assert evidence(a,0,RULE) is True
    assert estimate(a,2*H,RULE,receipt=True)==(True,True)


def test_missing():
    a=records()
    assert estimate(a[a[:,0]!=-3*H],0,RULE,receipt=False) is None
    assert evidence(a[a[:,0]!=4*H],0,RULE) is None
    a[:,2]=10*H
    assert estimate(a,0,RULE,receipt=True) is None
