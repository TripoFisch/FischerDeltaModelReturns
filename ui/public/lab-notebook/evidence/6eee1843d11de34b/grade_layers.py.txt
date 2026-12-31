"""Apply the existing seven-station score to previously generated trajectories."""
import csv
import json
from pathlib import Path
import sys

import numpy as np

from gate_check import PRIOR, write
from layers import OPTIONS
import measure


def confirm(rows):
    def key(r):
        return tuple(r[x] for x in ("start", "station", "measure", "period", "method"))
    with (PRIOR/"starts.csv").open() as stream:
        original = {key(r):r for r in csv.DictReader(stream)
                    if r["method"] in ("base", "dsm", "earlier")}
    for row in rows:
        if row["method"] in OPTIONS:
            continue
        expected = original.pop(key(row))
        assert str(row["valid"]) == expected["valid"]
        for name in ("n", "rmse", "mae", "raw_bias", "wrong", "strong", "opposed"):
            if row[name] is None:
                assert expected[name] == ""
                continue
            np.testing.assert_allclose(float(row[name]), float(expected[name]), rtol=1.e-10, atol=1.e-10)
    assert not original


def verdict(rows, pooled, modes):
    def overall(method, station="SUT", measure="discharge"):
        return next(r for r in pooled if r["period"]=="all" and r["station"]==station
                    and r["measure"]==measure and r["method"]==method)
    def sut(method):
        return {r["start"]:r["rmse"] for r in rows if r["period"]=="all"
                and r["station"]=="SUT" and r["measure"]=="discharge" and r["method"]==method and r["valid"]}
    control = sut("base")
    result = {}
    for name in modes:
        at = sut(name)
        assert set(at) == set(control) == {"sep03", "oct03", "nov02"}
        checks = dict(pooled=overall(name)["rmse"] < overall("base")["rmse"],
                      direction=overall(name)["opposed"] < overall("base")["opposed"],
                      dsm=overall(name)["rmse"] < overall("dsm")["rmse"])
        checks.update({d:at[d] < control[d] for d in control})
        for s in ("SSS", "GES"):
            for m in ("discharge", "gage_height"):
                if any(r["station"]==s and r["measure"]==m for r in pooled):
                    checks[s+"_"+m] = overall(name,s,m)["rmse"] <= overall("base",s,m)["rmse"]
                else:
                    checks[s+"_"+m] = None
        result[name] = dict(checks=checks, passes=all(checks.values()))
    return result


def grade(out, meter, modes):
    measure.OPTIONS = modes
    rows = list(measure.verify(out, meter))
    confirm(rows)
    pooled = list(measure.aggregate(rows))
    decisions = verdict(rows, pooled, modes)
    write(out/"starts.csv", rows)
    write(out/"pooled.csv", pooled)
    (out/"decision.json").write_text(json.dumps(decisions, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    grade(Path(sys.argv[1]), Path(sys.argv[2]), OPTIONS)
