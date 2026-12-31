"""Audit bounds, common records, inferred spatial contrast and split decisions."""
import math

from grade_sections import rows
from split_bound import (BASIS,DAYS,FRAC,HERE,LOCATIONS,NAMES,SOURCE,STEPS,
                         conclusion,digest,read,summarize,synthetic)
from verify_projection import match


def load(name):
    for r in rows(HERE/(name+".csv")):
        for k,v in r.items():
            if k in ("day","method","position","period","design"):
                continue
            elif k in ("n","blocked","clipped"):
                r[k] = int(v)
            else:
                r[k] = float(v)
        yield r


def check():
    synthetic()
    proof = read(HERE/"receipt.json")
    assert proof["positions"]==FRAC and proof["flow"]==digest(SOURCE/"receipt.json")
    topology = proof["topology"]
    a,b = topology["arms"]["339"],topology["arms"]["340"]
    assert a["channels"]["379"]==a["channels"]["419"]=="out"
    assert b["channels"]["383"]=="out" and b["channels"]["419"]=="in"
    assert len(proof["support"])==len(DAYS)
    days = set()
    for r in proof["support"]:
        assert r["day"] in DAYS
        assert (r["n"]>=1008 and 0<r["first_week"]<r["n"])==r["eligible"]
        if r["eligible"]:
            days.add(r["day"])
    records = list(load("bounds"))
    waves = list(load("tides"))
    expected = {(d,m,p) for d in days for m in NAMES for p in LOCATIONS}
    found = {(r["day"],r["method"],r["position"],r["period"]) for r in records}
    assert len(records)==len(found) and found=={(*k,w) for k in expected for w in STEPS}
    bands = {(r["day"],r["method"],r["position"],r["design"]) for r in waves}
    assert len(waves)==len(bands) and bands=={(*k,w) for k in expected for w in BASIS}
    for r in records:
        assert math.isclose(r["sse"],r["common"]+r["difference"])
        assert math.isclose(r["sse"],r["sut_sse"]+r["sss_sse"])
        assert math.isclose(r["anomaly_sse"],r["anomaly_net"]+r["anomaly_split"])
        assert math.isclose(r["pair_rms"]**2,2.*r["common"]/r["n"])
        assert 0<=r["clipped"]<=r["n"] and 0<=r["blocked"]<=r["n"]
    for r in waves:
        assert math.isclose(r["total"],r["common"]+r["split"])
        assert math.isclose(r["needed_swap_m3s"]**2*2.,r["split"])
        assert math.isclose(r["share"],r["split"]/r["total"])
    table = list(summarize(records,waves))
    match(table,HERE/"summary.csv")
    assert proof["decisions"]==conclusion(table,records,waves)
    print("Verified all paired split constraints, clocks and retained site alternatives.")


if __name__=="__main__":
    check()
