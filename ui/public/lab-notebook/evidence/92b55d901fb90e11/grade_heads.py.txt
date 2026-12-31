"""Score both frozen data sets, retaining the exact original conflict windows."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

from fork_project import DATES
from gate_check import inputs, confirm, discharge, write, rms, mean
from grade_inflow import STATIONS, observe, validate, control, reversal, moving
from grade_layers import confirm as reproduce
from grade_layers import verdict
from generate_heads import COMPLETE
import measure


PAGES = Path(__file__).resolve().parents[1]/"fork_inflow_20261231"/"readings.csv"


def original_scores(rows,modes):
    def key(r):
        return tuple(r[c] for c in ("start","station","field","method"))
    with PAGES.open() as f:
        expected = {key(r):r for r in csv.DictReader(f)}
    for r in rows:
        if r["method"] in modes:
            continue
        previous = expected.pop(key(r))
        assert int(previous["n"]) == r["n"]
        for k in ("mean","rmse"):
            if r[k] is None:
                assert previous[k]==""
            else:
                np.testing.assert_allclose(r[k],float(previous[k]),rtol=1.e-10,atol=1.e-10)
    assert not expected


def windows(label, data, strong):
    source = data["measured"]
    keep = strong["SUT"] & np.isfinite(moving(source["FPT"]))
    base = data["base"]["SUT"]
    opposed = keep & (abs(base)>5.) & (base*source["SUT"]<0.)
    for m, branch in data.items():
        for period,group in (("all",keep), ("base_opposed",opposed)):
            for s in ("FPT","SUT","SSS","SDC"):
                x,y = moving(branch[s]),moving(source[s])
                valid = group & np.isfinite(x+y)
                yield dict(start=label,period=period,method=m,station=s,n=int(valid.sum()),
                           actual=mean(y[valid]),modeled=mean(x[valid]),
                           bias=mean((x-y)[valid]),rmse=rms((x-y)[valid]))


def pool(readings,modes):
    for method in ("base","dsm","earlier",*modes):
        for station in STATIONS:
            for field in ("discharge","stage"):
                group = [r for r in readings if r["method"]==method and r["station"]==station
                         and r["field"]==field and r["n"]>=1008]
                assert len(group)==3
                n = sum(r["n"] for r in group)
                yield dict(method=method,station=station,field=field,n=n,
                           rmse=(sum(r["n"]*r["rmse"]**2 for r in group)/n)**.5)


def main(out, source, base, meter, modes=COMPLETE):
    measure.OPTIONS = modes
    scores = list(measure.verify(out,meter))
    reproduce([r for r in scores if r['method'] not in modes])
    pooled = list(measure.aggregate(scores))
    validate(source)
    readings, signs, roll = [], [], []
    for label in DATES.values():
        t,series,old,strong = inputs(base,meter,label)
        confirm(label,series,old,strong)
        obs,_ = observe(source,label,t)
        with np.load(out/(label+".npz"),allow_pickle=False) as store:
            for k,v in series.items():
                np.testing.assert_array_equal(store[k],v)
            series.update({k:store[k] for k in modes})
        readings.extend(control(label,series,old,obs))
        current = dict(old)
        for s in STATIONS:
            current[s] = np.column_stack([obs[s,k] for k in (20,1)])
        data = discharge(series,current)
        signs.extend(reversal(label,data,strong))
        roll.extend(windows(label,data,strong))
    original_scores(readings,modes)
    public = list(pool(readings,modes))
    decisions = verdict(scores,pooled,modes)
    ges = {(r["method"],r["field"]):r["rmse"] for r in public if r["station"]=="GES"}
    for mode, d in decisions.items():
        checks = d["checks"]
        assert checks["GES_gage_height"] is None
        checks["GES_gage_height"] = ges[mode,"stage"] <= ges["base","stage"]
        checks["GES_public_discharge"] = ges[mode,"discharge"] <= ges["base","discharge"]
        d["passes"] = all(checks.values())
    for name, rows in (("starts",scores),("pooled",pooled),("public",readings),
                       ("directions",signs),("windows",roll),("public_pooled",public)):
        write(out/(name+".csv"),rows)
    (out/"decision.json").write_text(json.dumps(decisions,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*(Path(v) for v in sys.argv[1:]))
