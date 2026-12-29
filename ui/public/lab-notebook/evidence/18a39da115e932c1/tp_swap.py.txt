"""Reuse registered withdrawals for carrier-exchanged geometry with private keys."""
import inspect
import sys
from unittest.mock import patch
import numpy as np
import tp_switch as ts
import tp_switch_score as score
from tp_switch import MC,ci

CODES={"pbase":"pbase","pbranch":"xswap","pfixed":"xfixed","preverse":"xreverse","pfirst":"xfirst"}


def renamed(f):
    s=inspect.getsource(f)
    for old,key in CODES.items():
        s=s.replace('"'+old+'"','"'+key+'"')
    attrs={}
    exec(compile(s,"<branch-attribution>","exec"),f.__globals__,attrs)
    return attrs[f.__name__]


def verify(c):
    for old,new in (("icurr","pbase"),("iswitch","xswap")):
        for tail in ("","-history","-checks"):
            with np.load(MC/(c+"-"+old+tail+".npz")) as a,np.load(MC/(c+"-"+new+tail+".npz")) as b:
                assert a.files==b.files
                for k in a.files:np.testing.assert_array_equal(a[k],b[k])


def main(c,arm):
    assert c in ("aug19","nov02")
    mapping={CODES[k]:(split,CODES.get(src)) for k,(split,src) in ts.POLICY.items()}
    with patch.object(ts,"POLICY",mapping),patch.object(score,"POLICY",mapping),patch.object(ci,"F",1.-ci.F):
        if arm.startswith("review"):
            verify(c)
            def write(file,d):
                d["reference_checks"]="pbase=icurr and xswap=iswitch, all fields identical"
                ts.save(file.replace("-tp-","-swap-"),d)
            with patch.object(score,"save",write):
                renamed(score.inspect)(c,arm.removeprefix("review"))
        else:
            assert arm in ("xswap","xfixed","xreverse","xfirst")
            if arm!="xswap":verify(c)
            renamed(ts.run)(c,arm)


if __name__=="__main__":main(*sys.argv[1:])
