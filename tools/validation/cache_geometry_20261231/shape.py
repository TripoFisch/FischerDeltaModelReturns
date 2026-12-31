"""Measure channel shape without looking at flood travel times."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from acquire import SITES
from floods import start, write

CONVERSIONS = dict(flow=("ft^3/s", .3048**3), area=("ft^2", .3048**2),
                   width=("ft", .3048), velocity=("ft/s", .3048))


def visit(p):
    if any(str(p.get(k, "")).lower() in ("poor", "unusable", "rejected")
           for k in ("quality", "measurement_grade", "approval_status")):
        return "quality"
    values = {}
    for k, (unit, factor) in CONVERSIONS.items():
        name = "channel_"+k
        if p.get(name) in ("", None):
            return "missing"
        if p[name+"_unit"] != unit:
            raise ValueError("Unknown field units")
        value = float(p[name])
        if not np.isfinite(value) or value <= 0:
            return "nonpositive"
        values[k] = value*factor
    flow = values["flow"]
    if abs(values["area"]*values["velocity"]-flow) > .10*flow:
        return "inconsistent"
    return values


def select(folder, receipt):
    file = folder/(receipt["site"]+".json")
    if hashlib.sha256(file.read_bytes()).hexdigest() != receipt["sha256"]:
        raise ValueError("Survey receipt changed")
    data = [x["properties"] for x in json.loads(file.read_bytes())["features"]]
    assert len(data) == receipt["n"]
    times = [datetime.fromisoformat(p["time"]) for p in data]
    dates = Counter(t.astimezone(timezone.utc).date() for t in times)
    visits = Counter(p["field_visit_id"] for p in data)
    audit = Counter(downloaded=len(data))
    selected = []
    for p, t in zip(data, times):
        assert p["monitoring_location_id"] == "USGS-"+receipt["site"]
        if t.tzinfo is None or not start(1990) <= t.timestamp() < start(2020):
            raise ValueError("Survey interval mismatch")
        if dates[t.astimezone(timezone.utc).date()] != 1 or visits[p["field_visit_id"]] != 1:
            audit["ambiguous"] += 1
            continue
        item = visit(p)
        if isinstance(item, str):
            audit[item] += 1
            continue
        selected.append(dict(t=t.timestamp(), method=p["channel_measurement_type"], **item))
    selected.sort(key=lambda v: v["t"])
    audit["usable"] = len(selected)
    audit["usableEarlier"] = sum(v["t"] < start(2015) for v in selected)
    for year in range(2015, 1989, -5):
        rows = [x for x in selected if x["t"] >= start(year)]
        flows = [x["flow"] for x in rows]
        if len(rows) >= 8 and max(flows) >= 4*min(flows):
            audit["fit"] = len(rows)
            audit["startYear"] = year
            return rows, audit
    raise ValueError("Too few independent field measurements")


def fit(x, y, robust=True):
    logx, logy = np.log(x), np.log(y)
    if robust:
        i, j = np.triu_indices(len(x), k=1)
        ok = logx[i] != logx[j]
        b = np.median((logy[i[ok]]-logy[j[ok]])/(logx[i[ok]]-logx[j[ok]]))
        a = np.exp(np.median(logy - logx*b))
    else:
        b, c = np.polyfit(logx, logy, 1)
        a = np.exp(c)
    return dict(a=float(a), b=float(b))


def describe(rows, key):
    x = np.array([v["flow"] for v in rows])
    y = np.array([v[key] for v in rows])
    leave_out = [fit(np.delete(x, i), np.delete(y, i))["b"] for i in range(len(rows))]
    robust = fit(x, y)
    return dict(robust=robust, leastSquares=fit(x, y, False), omitOneB=[min(leave_out), max(leave_out)],
                medianAbsoluteLogError=float(np.median(np.abs(np.log(y/(robust["a"]*x**robust["b"]))))))


def describe_site(folder, receipt):
    rows, audit = select(folder, receipt)
    q = [v["flow"] for v in rows]
    methods = Counter(v["method"] for v in rows)
    by_method = {}
    for method in sorted(methods):
        sample = [v for v in rows if v["method"] == method]
        flows = [v["flow"] for v in sample]
        r = dict(n=len(sample), minQ=min(flows), maxQ=max(flows))
        if len(sample) >= 8 and r["maxQ"] >= 4*r["minQ"]:
            r["area"] = describe(sample, "area")
        by_method[method] = r
    area = describe(rows, "area")
    if not 0 < area["robust"]["b"] < 1:
        raise ValueError("Unsupported channel area law")
    return dict(audit=audit, area=area, width=describe(rows, "width"),
                minQ=min(q), maxQ=max(q), medianQ=float(np.median(q)), methods=by_method)


def relation(site, key):
    curve = site["area"]["robust"]
    if key == "fit":
        return curve["a"], curve["b"]
    b = {"manning": .6, "mean": 1.}[key]
    return curve["a"]*site["medianQ"]**(curve["b"]-b), b


def diagnostic(site, flow):
    a, b = relation(site, "fit")
    w = site["width"]["robust"]
    width = w["a"]*flow**w["b"]
    slow = {}
    for key in ("fit", "manning", "mean"):
        alpha, exponent = relation(site, key)
        slow[key] = exponent*alpha*flow**(exponent-1)
    return dict(extrapolated=not site["minQ"] <= flow <= site["maxQ"],
                area=a*flow**b, width=width, depth=a*flow**b/width, secondsPerMetre=slow)


def geometry(folder, path):
    visits = json.loads((folder/"surveys.json").read_bytes())
    stations = {v["site"]: describe_site(folder, v) for v in visits}
    assert tuple(stations) == SITES
    gauges = json.loads(path.read_bytes())["gauges_m"]
    length = gauges[SITES[1]]-gauges[SITES[0]]
    assert length > 0
    levels = []
    for q in (20., 50., 100., 200., 400.):
        details = {s: diagnostic(v, q) for s, v in stations.items()}
        transit = {k: length/7200*sum(x["secondsPerMetre"][k] for x in details.values())
                   for k in ("fit", "manning", "mean")}
        levels.append(dict(q=q, hours=transit, stations=details))
    return dict(length=length, mapSHA256=hashlib.sha256(path.read_bytes()).hexdigest(),
                fits=stations, levels=levels)


if __name__ == "__main__":
    write(Path(sys.argv[2]), geometry(Path(sys.argv[1]), Path("regions/sf-bay-delta/cache.json")))
