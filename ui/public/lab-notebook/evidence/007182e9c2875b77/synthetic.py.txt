"""Check coverage where the physical observation times are identical on three grids."""
from pathlib import Path
import json
import math
import numpy as np
from fdmr_plugins.transport import Network
from fdmr_plugins.transport.assimilate import Assimilation
from occupied import Timed
from archive_cases import sha,HERE


def simulate(step,fast=True,future=False,legacy=False):
    ticks=3600//step
    issue=25*ticks
    delta=(np.arange(issue+ticks+1)-issue)*step
    names=["hourly","short","half","fault","low","missing","neighbour"]
    points=[(k,0,1000.+i*500) for i,k in enumerate(names)]
    net=Network(2,[0],[1],[6000.],[0.])
    observed=np.full((len(delta),len(names)),np.nan)
    full=(delta%3600==0)&(delta<=0)&(delta>-90000)
    for j,count in enumerate([25,12,13,25,25,13]):
        observed[full&(delta>-count*3600),j]=[1100.,1050.,1075.,4000.,90.,1050.][j]
    if fast:
        observed[(delta%900==0)&(delta<=0),-1]=1000.
    if future:
        observed[delta>0,:]=8888.
    model=Assimilation if legacy else Timed
    args={} if legacy else {"step_s":step}
    a=model(net,points,observed,[issue],25*ticks,base=100.,**args)
    for i in np.flatnonzero(np.isfinite(observed).any(axis=1)):
        a.model[i]=np.where(np.isfinite(observed[i]),[1000.,1000.,1000.,1000.,90.,1000.,1000.],np.nan)
    a.model[issue][5]=np.nan
    d,info=a.innovations(issue)
    if not legacy:
        np.testing.assert_allclose(d[[0,2]],np.log(np.array([1000.,975.])/900.))
        assert np.isnan(d[[1,3,4,5]]).all()
        assert [v["occupied_hours"] for v in info[:6]]==[25,12,13,25,25,12]
        assert info[3]["left_out"]=="beyond the largest innovation"
        assert info[4]["left_out"]=="at or below the base"
        assert info[0]["measured"]==1100. and info[2]["model"]==1000.
        assert a.min_share==.5
    return info


def evaluate():
    checks={}
    for step in (60,300,900):
        result=simulate(step)
        assert result==simulate(step,future=True)
        assert result[:-1]==simulate(step,fast=False)[:-1]
        assert result==simulate(300)
        checks[str(step)]=dict(original=simulate(step,legacy=True),
                               original_alone=simulate(step,fast=False,legacy=True),independent=result)
    return dict(checks=checks,sha256={p.name:sha(p) for p in [Path(__file__),HERE/"occupied.py"]})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
