"""Retrospective proxy-level and simultaneous head comparisons."""
import json
from pathlib import Path
from contextlib import closing
import sqlite3
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.tidal_boundary_fortnight_20261231.tides import sample, metrics, LUNAR, DAY, HR


def compute(t, x, start, target):
    if np.max(t)>start or np.min(target)<=start:
        raise ValueError("Check cutoff")
    last = x[-1]
    recent, slow = (x[t>start-hours*HR].mean(axis=0) for hours in (25,72))
    keep_mean = last.mean()+recent-recent.mean()
    keep_head = recent.mean()+last-last.mean()
    methods = {"hold":last,"keepMean":keep_mean, "keepHead":keep_head,"day":recent,"three":slow}
    z = {k:np.tile(v,(len(target),1)) for k,v in methods.items()}
    for name,period in [("solar", DAY),("lunar",LUNAR)]:
        z[name] = np.column_stack([np.interp(start-((start-target)%period),t,r) for r in x.T])
    z["relax"] = slow+(last-slow)*np.exp(-(target-start)[:,None]/LUNAR)
    return z


def main(store, out):
    start = 1797465600
    with closing(sqlite3.connect(store.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        a,b = (sample(db,"ispra",site,"water_level",start) for site in ("BLACK_SEA_NORTH","MARMARA_SOUTH"))
    t,i,j = np.intersect1d(a[0],b[0],return_indices=True)
    observed = np.column_stack([a[1][i],b[1][j]])
    old = (t<=start)&(t>start-14*DAY)
    future = (t>start)&(t<=start+14*DAY)
    estimate = compute(t[old], observed[old], start, t[future])
    results = {}
    for key, values in estimate.items():
        error = values-observed[future]
        late = t[future]>start+2*DAY
        result = {}
        for name, keep in [("early",~late),("extended",late)]:
            n,s = error[keep].T
            result[name] = [metrics(x) for x in (n,s,n-s)]
        results[key] = result
        print(key,[round(m["rmse"],5) for m in result["extended"]])
    out.write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
