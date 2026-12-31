"""Check every supported start, its exact midpoint, omissions and geography."""
from pathlib import Path
from math import isclose

from branch_projection import CASES,DAYS,MAPS,NAMES,PRIOR,LOCATIONS,read,digest,weights
from grade_projection import aggregate,decision,compare,geography,omitting
from grade_sections import rows

HERE = Path(__file__).resolve().parent


def typed(path):
    keys = ("start","station","starts","method","location","period","field")
    for r in rows(path):
        for k,v in r.items():
            if not v:
                r[k] = None
            elif k in ("n","strong","opposed"):
                r[k] = int(v)
            elif k=="supported":
                r[k] = v=="True"
            elif k not in keys:
                r[k] = float(v)
        yield r


def match(data,path):
    for left,right in zip(data,rows(path),strict=True):
        assert left.keys()==right.keys()
        for k,v in left.items():
            if v is None:
                assert not right[k]
            elif isinstance(v,str):
                assert right[k]==v
            else:
                assert isclose(float(v),float(right[k]),rel_tol=1.e-11,abs_tol=1.e-12)


def verify():
    control = read(PRIOR/"receipt.json")["details"]
    seal = read(HERE/"receipt.json")
    assert seal["points"]==weights()
    assert set(seal["locks"])==set(DAYS)
    for day in DAYS:
        record = seal["locks"][day]
        assert set(record["records"])==set(NAMES)
        assert record["n"]==(1328 if day=="11-19" else 1344)
        for m,r in record["records"].items():
            assert r["exact"] and r["day"]==day and r["model"]==m
            assert r["weights"]==digest(MAPS/"coordinates.csv") and r["water"]==CASES[day]["water_sha256"]
            if m in ("base","dsm"):
                assert r["control"]==control[day]["alternate"][m]
            else:
                assert r["control"]==control[day][m]["projection"] and r["balances"]
    stations = list(typed(HERE/"stations.csv"))
    tides = list(typed(HERE/"tides.csv"))
    pooled = list(aggregate(stations))
    omitted = list(omitting(stations,tides))
    assert set(r["location"] for r in stations)==set(LOCATIONS)
    baseline = {(r["station"],r["field"],r["method"],r["period"]):r
                for r in rows(PRIOR/"pooled.csv") if r["location"]=="cdec" and r["method"] in NAMES}
    for r in pooled:
        prior = baseline[r["station"],r["field"],r["method"],r["period"]]
        assert int(prior["n"])==int(r["n"]) and prior["starts"]==r["starts"]
        if r["location"]=="midpoint":
            assert float(prior["rmse"])==float(r["rmse"])
    for label,data in (("pooled",pooled),("comparison",compare(pooled)),("geography",geography(pooled)),
                       ("sensitivity",omitted)):
        match(data,HERE/(label+".csv"))
    assert decision(pooled,omitted)==read(HERE/"decision.json")
    print("Checked every source, midpoint, support count, omitted-date test and station decision.")


if __name__=="__main__":
    verify()
