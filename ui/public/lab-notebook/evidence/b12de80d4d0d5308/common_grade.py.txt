"""Re-evaluate only previously screened matching station times, withholding unsupported starts."""
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

from common_water import DAYS, STATIONS, CHANNEL, DATES, TRANSFER, ATTRIBUTION, ROOT, digest
from gate_check import inputs, confirm, write
from get_downstream import parse
from grade_inflow import STATIONS as PUBLIC, observe, validate
from transfer_sources import instruments, SLOUGHS
from fork_grade import score
import grade_transfer as prior

SUMMARY = ("base", "legacy", "connected", "center")
PERIODS = dict(prior.PERIODS, original=("09-03", "10-03", "11-02"),
               original_later=("10-03","11-02"))


def obs(day, t, private, lab):
    records = {}
    flags = {}
    if day in DATES:
        label = DATES[day]
        clock, series, records, flags = inputs(lab/"forks", lab/"meter", label)
        np.testing.assert_array_equal(clock, t)
        confirm(label, series, records, flags)
        validate(private/"inflow-src")
        main, _ = observe(private/"inflow-src",label,t)
        for s in PUBLIC:
            records[s] = np.column_stack([main[s,k] for k in (20,1)])
        down = private/"down-src"/(label+".json")
        archived = ROOT/"fork_downstream_20261231"/"signs.json"
        assert digest(down) == json.loads(archived.read_bytes())["pages"][down.name]["sha256"]
        lower, _ = parse(json.loads(down.read_bytes()), t)
        for s in CHANNEL:
            z, q, v = (lower[s,k] for k in (1,20,21))
            ok = np.isfinite(q+z+v)
            records[s] = np.column_stack([np.where(ok,y,np.nan) for y in (q,z)])
    else:
        archive = private/"transfer-src"
        for name, page in json.loads((TRANSFER/"sources.json").read_bytes())["pages"].items():
            assert digest(archive/name) == page["sha256"]
        all_obs = instruments(day,t,archive)
        for s in STATIONS:
            z, q, v = (all_obs[s,k] for k in (1,20,21))
            good = np.isfinite(z+q+v)
            if s in ("SUT","SSS"):
                flags[s] = good & (q*v>0.) & (abs(q)>5.) & (abs(v)>.05)
            records[s] = np.column_stack([np.where(good,y,np.nan) if s in SLOUGHS else y for y in (q,z)])
    assert set(records) == set(STATIONS) and set(flags) == {"SUT","SSS"}
    return records, flags


def detail(day, values, records, flags):
    for j,s in enumerate(STATIONS):
        for k,key in enumerate(("discharge","stage")):
            y = records[s][:,k]
            models = {name:series[:,j,k] for name,series in values.items()}
            assert all(np.isfinite(a).all() for a in models.values())
            scores = score(y,models,bool(k))
            for period, ix in (("all",slice(None)), ("week1",slice(0,672)), ("week2",slice(672,None))):
                group = scores[period]
                for name, data in group["models"].items():
                    strong = opposed = None
                    if s in flags and not k:
                        m = models[name][ix]
                        strong = int(flags[s][ix].sum())
                        opposed = int((flags[s][ix] & (abs(m)>5.) & (m*y[ix]<0)).sum())
                    yield dict(start=day, station=s, field=key, period=period, method=name,
                               n=group["n"], supported=bool(scores["covered"]),
                               rmse=float(np.sqrt(data["sse"]/group["n"])), raw_bias=data["bias"],
                               strong=strong, opposed=opposed)


def confirm_previous(pooled):
    known = {(r["period"],r["station"],r["field"],"legacy" if r["method"]=="dsm" else r["method"]):r
             for r in prior.rows(TRANSFER/"pooled.csv") if r["method"] in ("base","dsm","connected","center")}
    for r in pooled:
        if r["period"] not in prior.PERIODS or r["method"] not in SUMMARY:
            continue
        earlier = known.pop((r["period"],r["station"],r["field"],r["method"]))
        assert r["n"] == int(earlier["n"])
        np.testing.assert_allclose(r["rmse"],float(earlier["rmse"]),atol=1.e-10,rtol=1.e-11)
        for k in ("strong","opposed"):
            if r[k] is not None:
                assert r[k] == int(earlier[k])
    assert not known


def assess(private, lab, source, methods=ATTRIBUTION):
    checks = json.loads((source/"receipt.json").read_bytes())
    rows = []
    for day in DAYS:
        path = source/(day+".npz")
        assert digest(path) == checks[day]["predictions"]
        with np.load(path,allow_pickle=False) as data:
            measured, signs = obs(day,data["t"],private,lab)
            values = {name:data[name] for name in methods}
        rows.extend(detail(day,values,measured,signs))
    groups = [r for r in rows if r["period"]=="all"]
    with patch.object(prior,"PERIODS",PERIODS):
        pooled = list(prior.pooled(groups))
    confirm_previous(pooled)
    return rows, groups, pooled


def grades(private, lab, source):
    rows, groups, pooled = assess(private,lab,source)
    with patch.object(prior,"SCHEMES",("center","connected")):
        decisions = prior.decisions(groups,pooled)
    ranks = []
    for record in pooled:
        if record["method"] not in ("base","center","connected"):
            continue
        keys = {k:record[k] for k in ("period","station","field")}
        subset = {r["method"]:r["rmse"] for r in pooled if all(r[k]==v for k,v in keys.items())}
        sign = {m:float(record["rmse"]-subset[m]) for m in ("legacy","dsm","weighted")}
        ranks.append(dict(**keys,method=record["method"],n=record["n"],**sign,
                          flips=bool(np.sign(sign["legacy"])!=np.sign(sign["dsm"]))))
    for key, values in (("starts",rows),("pooled",pooled),("margins",ranks)):
        write(source/(key+".csv"), values)
    (source/"decision.json").write_text(json.dumps(decisions,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    grades(*(Path(x) for x in sys.argv[1:]))
