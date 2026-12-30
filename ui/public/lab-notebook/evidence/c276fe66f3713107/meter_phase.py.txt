"""Independent clock matching for the paired flow and level diagnostic."""
from pathlib import Path
import sys
import json

import numpy as np

from fork_grade import observe, score
from fork_pool import combine
from fork_project import OLD, SITES as CODES
from get_meter import DATES, sha, SITES
from meter_audit import times, parse, PIN

PERIOD = 12.4206
MODES = ("base", "shear", "earlier", "dsm")


def tide(t, v):
    hours = (t - t[0]) / 3600.
    cols = [np.ones(len(hours)), hours - hours.mean()]
    for p in [PERIOD, 23.9345]:
        a = hours * 2 * np.pi / p
        cols.extend([np.cos(a), np.sin(a)])
    c, _, rank, _ = np.linalg.lstsq(np.column_stack(cols), v, rcond=None)
    assert rank == 6
    return complex(c[2], c[3])


def response(t, height, flow):
    h, q = tide(t, height), tide(t, flow)
    assert abs(h) > 1.e-6
    return dict(height_m=abs(h), flow_m3s=abs(q), gain=abs(q / h),
                peak_after_height_h=float(np.angle(q / h) * PERIOD / (2 * np.pi)))


def pair(t, measurements, models, old):
    z, q, v = measurements
    valid = np.isfinite(z + q + v)
    outputs = {"all_clean": valid, "also_in_archive": valid & np.isfinite(old)}
    result = {}
    for label, ok in outputs.items():
        levels = {m: x[:, 1] for m, x in models.items()}
        flows = {m: x[:, 0] for m, x in models.items()}
        record = result[label] = {"level": score(np.where(ok, z, np.nan), levels, True),
                                  "flow": score(np.where(ok, q, np.nan), flows, False)}
        opposed = ok & (np.sign(q) == np.sign(v)) & (abs(q) > 5.) & (abs(v) > .05)
        record["n_strong"] = int(opposed.sum())
        record["opposed"] = {k: int(np.sum(opposed & (abs(a) > 5.) & (a * q < 0))) for k, a in flows.items()}
        if record["flow"]["covered"]:
            fit = record["fit"] = {"measured": response(t[ok], z[ok], q[ok])}
            for k in levels:
                fit[k] = response(t[ok], levels[k][ok], flows[k][ok])
    return result


def review(src, directory, receipt):
    ref = OLD / "seasonbend-sensors.npz"
    assert sha(ref) == PIN
    paired = {}
    with np.load(ref, allow_pickle=False) as old:
        for key in DATES:
            name = key + ".json"
            assert sha(src / name) == receipt["pages"][name]["sha256"]
            t = times(key)
            series, _ = parse(json.loads((src / name).read_bytes()), t)
            record = paired[key] = {}
            with np.load(directory / (key + ".npz"), allow_pickle=False) as f:
                np.testing.assert_array_equal(t, f["t"])
                for site in SITES:
                    data = [series[site, k] for k in (1, 20, 21)]
                    original = observe(old[key + "_" + site + "_discharge"], t)[0]
                    j = list(CODES).index(site)
                    record[site] = pair(t, data, {k: f[k][:, j] for k in MODES}, original)
                i, j = (list(CODES).index(site) for site in SITES)
                levels = {k: f[k][:, i, 1] - f[k][:, j, 1] for k in MODES}
                record["height_difference"] = score(series["SUT", 1] - series["SSS", 1], levels, True)
    pools = {}
    for site in SITES:
        for subset in ("all_clean", "also_in_archive"):
            for field in ("flow", "level"):
                rows = [r[site][subset][field] for r in paired.values()]
                pools["_".join([site, subset, field])] = [r for r in rows if r["covered"]]
    pools["height_difference"] = [r["height_difference"] for r in paired.values() if r["height_difference"]["covered"]]
    totals = {k: {week: combine(rows, week) for week in ("all", "week1", "week2")} for k, rows in pools.items()}
    return dict(starts=paired, pooled=totals)


if __name__ == "__main__":
    receipt = json.loads(Path(sys.argv[3]).read_bytes())
    print(json.dumps(review(Path(sys.argv[1]), Path(sys.argv[2]), receipt), allow_nan=False, indent=1))
