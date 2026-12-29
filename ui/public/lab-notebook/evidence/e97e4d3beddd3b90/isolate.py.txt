"""Change the turnover length on only one of the three measured reaches."""
import sys

import numpy as np

import pressure_run
import bank_response

ARMS = {"cut_only":205,"east_only":206,"west_only":213}


def single(w,g,tr,i,last,name,pool,shapes):
    uid=ARMS[name]
    a=g.channel_ids.index(uid)
    prior=tr.net.dispersion.copy()
    active,step,finish=bank_response.partition(w,g,tr,i,last,"canal_3",pool,shapes)
    value=tr.net.dispersion[a]
    tr.net.dispersion[:]=prior
    tr.net.dispersion[a]=value
    assert np.array_equal(np.flatnonzero(tr.net.dispersion!=prior),[a])

    def report():
        details,combined=finish()
        assert np.array_equal(tr.net.dispersion,prior)
        row=details["shear"]
        row["channels"]={str(uid):row["channels"][str(uid)]}
        return details,combined
    return active,step,report


if __name__=="__main__":
    pressure_run.partition=single
    for case in sys.argv[1:]:
        pressure_run.run(case,list(ARMS))
