"""Closed-form limits of the design crest screen."""
import numpy as np

from overtop import event, wetted, G, LENGTH


def check():
    unit = LENGTH*np.sqrt(G)*(2./3.)**1.5
    hidden = event(np.zeros(10),300.)
    assert hidden["samples"]==0 and hidden["hours"]==hidden["total_index_m3"]==0.
    rising = event(np.array([-1.,1.]),300.)
    falling = event(np.array([1.,-1.]),300.)
    for value in (rising,falling):
        np.testing.assert_allclose(value["hours"],1./24.)
        np.testing.assert_allclose(value["total_index_m3"],60.*unit)
    fixed = event(np.ones(13),300.)
    np.testing.assert_allclose(fixed["total_index_m3"],3600.*unit)
    assert fixed["hours"]==1.
    area = wetted(([0.,2.],[1.,3.],[1.,4.]),np.array([1.,2.,3.]))
    np.testing.assert_allclose(area,[1.5,4.,7.])


if __name__=="__main__":
    check()
