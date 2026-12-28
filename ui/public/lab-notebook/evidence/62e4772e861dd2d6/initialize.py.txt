"""Issue-only marsh salt starts. Never touch future source arrays."""
from pathlib import Path
import json
import numpy as np
from fdmr_plugins.salinity import from_conductance
from fdmr_plugins.transport import salt_restart, salt_approach

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SPEC=ROOT/"regions/sf-bay-delta/dsm2.toml"
FIRST="381142122015801"
SITES=("FFFC1","RYEC1")
FILES=(HERE.parent/"bay_mallard_provisional_20261228/provisional.npz",
       HERE.parent/"bay_mallard_sensors_20261228/rushgauge.npz")


def inverse(values):
    """Only the positive bracketing interval with a unique finite inverse."""
    values=np.asarray(values,float)
    assert np.isfinite(values).all() and (values>0).all()
    lo=np.zeros_like(values)
    hi=np.full_like(values,80000.)
    if (from_conductance(hi)<values).any():
        raise ValueError("outside conductivity bracket")
    for _ in range(44):
        x=(lo+hi)/2
        low=from_conductance(x)<values
        lo[low]=x[low]
        hi[~low]=x[~low]
    out=(lo+hi)/2
    np.testing.assert_allclose(from_conductance(out),values,rtol=0,atol=1.e-8)
    return out


def history(a,origin,psu,strict=False):
    b=a[(a[:,0]<=origin)&(a[:,0]>origin-salt_restart.WINDOW)]
    if strict:
        b=b[(b[:,2]>=b[:,0])&(b[:,2]<=origin)]
    if not len(b):
        return []
    y=inverse(b[:,1]) if psu else b[:,1]
    return [(int(t),float(z))for t,z in zip(b[:,0],y,strict=True)]


def data(mode,origin):
    path=FILES[int(mode!="usgs")]
    keys=([FIRST+"_specific_conductance"] if mode=="usgs" else
          [s+"_salinity" for s in SITES[:2 if mode=="double" else 1]])
    with np.load(path,allow_pickle=False) as file:
        return [[history(file[k],origin,mode!="usgs",check) for k in keys]for check in (False,True)]


def replace_second(grid,tr,pre,report,other):
    """Change only the second arm, after its shared initial update."""
    if "difference" not in other or "difference" not in report["gauges"][0]:
        return 0.
    j=grid.channel_ids.index(490)
    sl=slice(grid.net.first[j],grid.net.last[j]+1)
    y=pre[sl]
    v=tr.v[sl]
    change=np.where(v>0,np.clip(.9*other["difference"],-2*y/3,2*y),0.)
    replacement=y+change
    delta=float((replacement-tr.c[sl])@v)
    tr.c[sl]=replacement
    tr.added+=delta
    report["added"]+=delta
    return delta


def apply(grid,tr,water,clock,issue,prior,station,approach,readings):
    begin=issue-salt_restart.WINDOW//grid.dt
    sl=slice(begin,issue+1)
    dates=clock[sl]
    original=tr.c.copy()
    before=tr.mass()
    measured,verified=readings
    js=[grid.channel_ids.index(x) for x in [489,490][:len(measured)]]
    confirmed=[salt_restart.innovation(dates,prior[:,j],v) for j,v in zip(js,verified,strict=True)]
    result=salt_restart.initialize(grid,tr,dates,prior,[station],{FIRST:measured[0]})
    salt_approach.extend(grid,tr,water.volume[sl],water.flow[sl],[station],result,approach)
    result["received_checks"]=confirmed
    if len(measured)==2:
        other=salt_restart.innovation(dates,prior[:,js[1]],measured[1])
        result["second"]=other
        result["replacement"]=replace_second(grid,tr,original,result,other)
    result["independent"]=float((tr.c-original)@tr.v)
    assert np.all(np.isfinite(tr.c)) and (tr.c>=0).all()
    assert abs(tr.mass()-before-result["added"])<=1.e-11*before
    assert abs(result["independent"]-result["added"])<=1.e-11*before
    return result
