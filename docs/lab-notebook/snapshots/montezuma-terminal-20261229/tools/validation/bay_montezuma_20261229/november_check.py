"""Score locked gate candidates against the independently recovered November EC."""
from pathlib import Path
import csv
import json
import os
import sys

import numpy as np
import gate_pier
import gate_scores as gs
from marsh import MC, TR, HERE, clock, save, sha

ARCHIVE=Path(os.environ["RESEARCH"])/"build/bay/extended-obs.npz"
C="nov19"


def evidence():
    with np.load(ARCHIVE) as e,np.load(gs.PRIOR/"nov19-observed.npz") as z:
        t=e["t"]
        np.testing.assert_array_equal(t,z["t"])
        sites=e["sites"].tolist()
        labels=z["names"].tolist()
        with (HERE.parent/"bay_reaches_20261229"/"station-clocks.csv").open(newline="") as f:
            rows=[r for r in csv.DictReader(f) if r["case"]==C]
        assert sites==[r["site"] for r in rows] and labels==[r["name"] for r in rows]
        retained=z["actual"]
        later=np.where(np.isfinite(retained),retained,e["archive"])
        merged=np.where(np.isfinite(later),later,e["service"])
        np.testing.assert_array_equal(merged,e["merged"])
        assert retained.shape==merged.shape==(1328,43)
        return t,sites,retained,merged


def assess(arms):
    t,sites,old,combined=evidence()
    hh=(t-clock(C)[0])/3600
    gs.ALIASES.update(gs.identity())
    out=dict(extended_sha256=sha(ARCHIVE),case=C,station={})
    for code in ("MSL","NSL"):
        j=sites.index(code)
        observed=combined[:,j]
        available=np.isfinite(old[:,j])
        models={}
        for a in arms:
            with gs.get(C,a) as z:
                np.testing.assert_array_equal(t,z["t"])
                models[a]=z["y"][:,j]
        if code=="MSL":
            with np.load(MC/"nov19-samples.npz") as z:
                np.testing.assert_array_equal(t,z["t"])
                np.testing.assert_allclose(models["base"],z["y"][:,0],rtol=0,atol=.00001)
                for k,name in enumerate(z["names"].tolist()[1:],start=1):
                    models[name]=z["y"][:,k]
        bands=out["station"][code]={}
        for label,mask in (("whole",hh>0),("week2",hh>168)):
            records=bands[label]={}
            for subset,m in (("all",mask),("initial",mask&available),("new",mask&~available)):
                ok=m&np.isfinite(observed)
                item=records[subset]=dict(n=ok.sum())
                if ok.sum()>=24:
                    for k,x in models.items():
                        item[k]=gs.stats(x,observed,ok)
            print(code,label,{k:round(float(x["rmse"]),1) for k,x in records["all"].items() if k!="n"})
    save("november-gauges.json",out)


if __name__=="__main__":
    if sys.argv[1]=="samples":
        data=gate_pier.reproduce(C,retain=True)
        original=json.loads((HERE/"lock-detail.json").read_bytes())[C]
        for k in gate_pier.NAMES:
            assert np.isclose(data["bands"]["whole"][k]["rmse"],original["bands"]["whole"][k]["rmse"],rtol=1e-12)
    elif sys.argv[1]=="check":
        evidence()
    else:
        assess(["base","mode","physical","issuegate","speed","head","both"])
