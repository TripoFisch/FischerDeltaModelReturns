"""Score all registered sites including the thin dates and the negative controls."""
import json
from pathlib import Path
import sys

import numpy as np

from resistance import MODES
from fork_grade import observe, score
from fork_pool import combine
from fork_project import OLD, DATES, SITES
from get_meter import sha
from locations import METER
from meter_audit import PIN, parse, times
from run import observations
from shear_score import X
from water import SITES as CONTROL


def points(day, folder, meter, history, pins):
    name = DATES[day]
    link = meter / (name + ".json")
    assert sha(link) == pins["pages"][link.name]["sha256"]
    t = times(name)
    data, _ = parse(json.loads(link.read_bytes()), t)
    nearby, _ = observations(X, day, t)
    checks = json.loads((folder / (name + ".json")).read_bytes())
    fields = {}
    with np.load(folder / (name + ".npz"), allow_pickle=False) as f:
        np.testing.assert_array_equal(f["t"], t)
        trials = {k: f[k] for k in MODES}
        turner = {k: f[k + "_turner"] for k in MODES}
        gauges = {}
        for j, site in enumerate(SITES):
            values = {k: v[:, j, 0] for k, v in trials.items()}
            y = observe(history[name + "_" + site + "_discharge"], t)[0]
            gauges[site] = y
            fields[site] = score(y, values, False)
            if site not in ("SUT", "SSS"):
                continue
            z, flow, velocity = [data[site, k] for k in (1, 20, 21)]
            paired = np.isfinite(flow + z + velocity)
            strong = paired & (flow * velocity > 0) & (abs(flow) > 5.) & (abs(velocity) > .05)
            for code, ix, truth in [("flow", 0, flow), ("stage", 1, z)]:
                values = {k: v[:, j, ix] for k, v in trials.items()}
                row = fields[site + "_" + code] = score(np.where(paired, truth, np.nan), values, ix == 1)
                if ix == 0:
                    row["strong"] = int(strong.sum())
                    row["opposed"] = {m: int((strong & (v * flow < 0) & (abs(v) > 5.)).sum())
                                      for m, v in values.items()}
        triple = ("SUT", "SSS", "SDC")
        keys = [list(SITES).index(s) for s in triple]
        fields["sum"] = score(sum(gauges[s] for s in triple),
                              {k: v[:, keys, 0].sum(axis=1) for k, v in trials.items()}, False)
        for j, site in enumerate(CONTROL):
            for i, num in enumerate([20, 1]):
                y = nearby[site, num]
                code = site + ("_stage" if i else "_flow")
                fields[code] = score(y, {k: v[:, j, i] for k, v in turner.items()}, i == 1)
    return dict(checks=checks, fields=fields)


def pooled(rows):
    result = {b: combine(rows, b) for b in ("all", "week1", "week2")}
    if rows and "strong" in rows[0]:
        result["strong"] = sum(r["strong"] for r in rows)
        result["opposed"] = {m: sum(r["opposed"][m] for r in rows) for m in MODES}
    return result


def grade(folder, meter):
    history = OLD / "seasonbend-sensors.npz"
    assert sha(history) == PIN
    pins = json.loads(METER.read_bytes())
    with np.load(history, allow_pickle=False) as h:
        data = {day: points(day, folder, meter, h, pins) for day in DATES}
    totals = {}
    for name in data["09-03"]["fields"]:
        rows = [case["fields"][name] for case in data.values()]
        totals[name] = pooled([r for r in rows if r["covered"]])
    for field in ("flow", "stage"):
        subset = [case["fields"][s+"_"+field] for case in data.values() for s in ("SUT", "SSS")]
        totals["pair_" + field] = pooled([row for row in subset if row["covered"]])
    return dict(cases=data, pools=totals)


def table(result):
    print("RMSE in m3/s and relative stage RMSE in m")
    print("site n", *MODES)
    for field, row in result["pools"].items():
        a = row["all"]
        if a["n"]:
            print(field, a["n"], *["%.6f" % a["methods"][m]["rmse"] for m in MODES])
        else:
            print(field, "thin")
        if "strong" in row:
            print("opposed", row["strong"], *[row["opposed"][m] for m in MODES])
    for key in ("mass", "momentum", "largest_m"):
        print(key, *["%.5g" % max(case["checks"]["runs"][m][key] for case in result["cases"].values())
                     for m in MODES])


if __name__ == "__main__":
    report = grade(Path(sys.argv[1]), Path(sys.argv[2]))
    Path(sys.argv[3]).write_text(json.dumps(report, allow_nan=False, indent=1) + "\n")
    table(report)
