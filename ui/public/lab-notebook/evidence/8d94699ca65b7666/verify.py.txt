"""Match the archived issue and experimental estimates at actual observation times."""
from collections import Counter
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from analog import BREAK, CASES, COAST, FIRST, HOUR, METHODS, STOP
from fdmr_plugins.salinity import from_conductance
from grid import check, db, digest, iso, save


def measured(conn, name, source, field, unit, left, right):
    rows = conn.execute("SELECT o.t,o.value,s.unit FROM series s JOIN obs o ON o.series_id=s.id "
                        "WHERE s.site=? AND s.source=? AND s.parameter=? AND o.t>=? AND o.t<? "
                        "AND o.value IS NOT NULL AND o.fetched_at>=o.t ORDER BY o.t",
                        (name, source, field, left, right))
    values = {}
    for t, v, u in rows:
        check(u == unit and t not in values, "bad unit or repeated observation")
        if np.isfinite(v):
            values[t] = v
    return values


def support(dest):
    path = dest/"analog.jsonl.gz"
    header = json.loads((dest/"issued.json").read_bytes())
    check(header["digest"] == digest(path) and header["methods"] == list(METHODS), "changed seal")
    prior = {}
    with gzip.open(path) as f:
        for row in map(json.loads, f):
            key = row["site"], row["minute"], row["issue"]
            earlier = header["cases"][row["site"]][iso(row["issue"])]
            check(key not in prior and row["release"] < min(row["t"]) <= max(row["t"]) < STOP+24*HOUR
                  and earlier["past"]["published"] < row["issue"] < row["release"]
                  and max(row["t"]) <= row["issue"]+24*HOUR, "chronology")
            if earlier["holding"] != "valid":
                check(all(r[-1] is None for r in row["values"]), "imputed persistence")
            prior[key] = row
    return header, prior


def summarize(cases, indices, unique):
    used, labels, errors = set(), set(), []
    for issue, t, y, predictions in cases:
        x = predictions[indices]
        if (unique and t in used) or not np.isfinite(x).all():
            continue
        used.add(t)
        labels.add(issue)
        errors.append(x-y)
    out = dict(n=len(errors), distinct=len(used), issues=len(labels))
    if len(used) >= 24:
        err = np.stack(errors)
        out.update(rmse=np.sqrt((err**2).mean(0)).round(6).tolist(),
                   bias=err.mean(0).round(6).tolist())
    return out


def comparisons(rows, methods, labels=METHODS):
    indices = [labels.index(m) for m in methods]
    result = dict(methods=methods)
    for name, subset in (("overall", rows),
                         ("hours1_6", [r for r in rows if r[1]-r[0] <= 6*HOUR]),
                         ("hours7_24", [r for r in rows if r[1]-r[0] > 6*HOUR]),
                         ("early", [r for r in rows if r[0] < BREAK]),
                         ("late", [r for r in rows if r[0] >= BREAK])):
        result[name] = dict(unique=summarize(subset, indices, True),
                            overlapping=summarize(subset, indices, False),
                            with_holding=summarize(subset, indices+[len(labels)-1], True))
    return result


def verify(base, dest):
    return score_panel(base, *support(dest))


def score_panel(base, receipt, predictions):
    methods = tuple(receipt['methods'])
    report = dict(digest=receipt["digest"], sites={})
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn:
        for station, rule in CASES.items():
            obs = measured(conn, station, rule[-1], rule[3], "uS/cm" if station == "ANH" else "psu",
                           FIRST, STOP+24*HOUR)
            if station == "ANH":
                converted = from_conductance(np.array(list(obs.values())))
                obs = dict(zip(obs, converted))
            group = report["sites"][station] = {}
            for minute in ((15, 0) if station == "ANH" else (17,) if station == COAST else (15,)):
                result = group[str(minute)] = {}
                for label in ("recent", "stale"):
                    eligible, pairs = [], []
                    for (name, offset, issue), case in sorted(predictions.items()):
                        if (name, offset, case["group"]) != (station, minute, label):
                            continue
                        eligible.append(case)
                        for t, x in zip(case["t"], case["values"], strict=True):
                            check(t % HOUR == 60*minute, "target at wrong minute")
                            if t in obs:
                                pairs.append((issue, t, obs[t], np.array(x, dtype=float)))
                    if not eligible:
                        continue
                    standard = methods[:4]
                    test = result[label] = dict(
                        issues=len(eligible), matched=len(pairs),
                        clip_counts=np.sum([v["clipped"] for v in eligible], axis=0).tolist(),
                        ordinary=comparisons(pairs, standard, methods))
                    if methods != METHODS:
                        test["curvature"] = comparisons(pairs, methods[:3], methods)
                    if station == "ANH":
                        test["freshwater"] = comparisons(pairs, methods[:-1], methods)
                if not result:
                    group[str(minute)] = {"unavailable":True}
            group["support"] = dict(Counter(row["past"]["status"] for row in
                                             receipt["cases"][station].values()))
    return report


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    data = verify(root, private)
    save(private/"comparison.json", data)
    print({k:v["support"] for k, v in data["sites"].items()})
