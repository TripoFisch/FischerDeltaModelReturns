"""Recompute eligibility, aggregate errors and all verdicts from archived scalar summaries."""
import csv
import json
import math
from pathlib import Path
from collections import defaultdict

from island_grade import review, PERIODS, DAYS
from island_mesh import OPTIONS, PROSPECT, FULL, SPLITS, USGS, PRIMARY, LINK

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_bytes())


def rows(name):
    with (HERE/name).open() as stream:
        for record in csv.DictReader(stream):
            for k,x in record.items():
                if not x:
                    record[k] = None
                elif k in ("period","method","start","starts","station","location","field"):
                    continue
                elif k=="supported":
                    assert x in ("True","False")
                    record[k] = x=="True"
                else:
                    record[k] = float(x)
            yield record


def validate():
    assert len(DAYS)==6 and DAYS==PERIODS["six"] and len(set(DAYS))==6
    assert SPLITS[1]<PRIMARY<SPLITS[2]<USGS<SPLITS[3] and SPLITS[-1]==1.
    evidence = read("receipt.json")
    book = evidence["details"]
    assert set(book)==set(DAYS)
    allowed = []
    for day,cases in book.items():
        assert set(cases)==set(OPTIONS)|{"alternate"}
        assert cases["alternate"]["balances"]
        for m in OPTIONS:
            case = cases[m]
            assert case["day"]==day and case["mode"]==m and case["water"]==cases["alternate"]["water"]
            if not case["solver"]:
                assert case["failure"] and "projection" not in case
                continue
            valid = True
            arms = case["arms"]
            if m not in ("plain","paired"):
                assert {str(code) for code in LINK}<=set(arms)
            for channel in arms.values():
                assert channel["minimum_m3"]>0. and channel["gross_m3"]>0.
                valid = valid and channel["residual"]<.001
            for surface in case["surfaces"].values():
                assert surface["minimum_m3"]>0.
                valid = valid and surface["residual"]<.001 and max(
                    surface["head_error_m"],surface["opposing_m"])<=.0002
            if m in ("redistribute",*FULL):
                assert {"liberty","liberty_north"}<=set(case["surfaces"])
                valid = valid and case["internal_error_m3s"]<.0001
            if m in PROSPECT:
                valid = valid and case["mapped"]["balances"]
            assert valid==case["balances"] and len(case["projection"])==64
    for m in OPTIONS:
        control = "paired" if m in PROSPECT else "plain"
        bad = [[d,k] for d in DAYS for k in dict.fromkeys((m,control)) if not book[d][k].get("balances",False)]
        if bad:
            assert evidence["withheld"][m]==bad
        else:
            allowed.append(m)
    assert allowed==evidence["allowed"]
    expected = set(allowed)|{"base","dsm","mapped"}
    raw = list(rows("stations.csv"))
    terms = list(rows("tides.csv"))
    pooled = list(rows("pooled.csv"))
    assert {r["method"] for r in raw}==expected
    windows = defaultdict(dict)
    waves = {(r["location"],r["station"],r["field"],r["start"],r["method"]):r for r in terms}
    for r in raw:
        assert r["location"]=="cdec" or r["station"]=="SGG"
        if r["period"]!="all":
            continue
        key = (r["location"],r["station"],r["field"],r["start"],r["method"])
        assert r["start"] in DAYS
        if not r["supported"]:
            assert key not in waves
            continue
        if key in waves:
            wave = waves[key]
            assert wave["n"]==r["n"] and math.isclose(wave["rmse"],r["rmse"],rel_tol=1.e-9)
        for period,days in PERIODS.items():
            if r["start"] in days:
                key = (r["location"],r["station"],r["field"],period,r["method"])
                assert r["start"] not in windows[key]
                windows[key][r["start"]] = r
    for r in pooled:
        key = (r["location"],r["station"],r["field"],r["period"],r["method"])
        sample = windows.pop(key)
        assert sample.keys()==set(r["starts"].split())
        assert r["n"]==sum(s["n"] for s in sample.values())
        error = math.sqrt(sum(s["n"]*s["rmse"]**2 for s in sample.values())/r["n"])
        assert math.isclose(error,r["rmse"],rel_tol=1.e-11)
        if r["strong"] is not None:
            for marker in ("strong","opposed"):
                assert r[marker]==sum(s[marker] for s in sample.values())
    assert not windows
    assert review(allowed,raw,terms,pooled)==read("decision.json")
    print("Verified 66 trajectories and controls,",len(raw),"window rows and",len(pooled),"matched pooled scores.")


if __name__=="__main__":
    validate()
