"""Hydraulically determined terminal exchange with overlapping demand."""
import inspect,sys
from unittest.mock import patch

import tp_disjoint as flow

ARMS=("mnet","mopp")


def weighted(name,Q,q):
    assert name in ARMS and Q>=0.
    # At a degree-one terminal, the magnitude of the net flux is the
    # difference between local supply and local take, up to roundoff.
    assert abs(q)<=Q+1.e-8
    progress=min(1.,abs(q)/Q) if Q else 0.
    return progress if name=="mnet" else 1.-progress


def audited(a,Q,q,D):
    S=Q+min(q,0.)
    assert abs(S-.0849505364894867)<1.e-7
    assert abs(Q-max(S,D))<1.e-6 and abs(S-D-q)<1.e-6
    return weighted(a,Q,q)


def analytic():
    result={}
    for a in ARMS:
        gaps=[]
        weights=[]
        for q in (-2.,-.1,0.,.02,.1):
            for supply,cell in ((1500.,500.),(0.,0.),(0.,125.),(1600.,1600.)):
                Q=.1+max(-q,0.)
                D=Q-max(q,0.)
                I=(.1*supply+max(-q,0.)*cell)/Q
                b=weighted(a,Q,q)
                weights.append(b)
                O=I+b*(cell-I)
                local=q*(O if q>0 else cell)+Q*(I-O)
                m=1500.*cell+100.*local
                assert 0.<=b<=1. and m>=0. and O>=0.
                gaps.append(abs(m+100.*D*O-1500.*cell-10.*supply))
        assert max(gaps)<1.e-7
        result[a]=dict(n=len(gaps),maximum=max(gaps),low=min(weights),high=max(weights))
    return result


def run(c,a):
    assert a in ARMS
    formula="fraction(self.name,Q,step,v_mid[k],self.r)"
    code=inspect.getsource(flow.Capture)
    assert code.count(formula)==1
    env={**vars(flow),"audited":audited}
    exec(compile(code.replace(formula,"audited(self.name,Q,qu[j],D)"),"<terminal-swept>","exec"),env)
    with patch.object(flow,"Capture",env["Capture"]),patch.object(flow,"analytic",analytic):
        flow.instrument(c,a,1)


if __name__=="__main__":
    if sys.argv[1]=="score":
        with patch.object(flow.reviewer,"ARMS",(flow.REF,*ARMS)):
            flow.reviewer.main(sys.argv[2],sys.argv[3:])
    else:run(*sys.argv[1:])
