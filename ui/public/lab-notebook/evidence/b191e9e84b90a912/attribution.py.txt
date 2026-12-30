"""Diagnose the scale of fork errors, without updating forecasts."""
import json
from pathlib import Path
import sys

import numpy as np
from fork_grade import observe
from fork_project import DATES, SITES, OLD, digest

MODES = ("base", "shear", "dsm", "earlier")


def decomposition(hours, target, trial):
    cols = [np.ones(len(hours)), hours - hours.mean()]
    for period in (23.93447, 25.81934, 12.4206012, 12.):
        phase = 2 * np.pi * hours / period
        cols.extend([np.cos(phase), np.sin(phase)])
    a = np.column_stack(cols)
    assert np.linalg.matrix_rank(a) == 10
    basis = np.linalg.qr(a, mode="reduced")[0]
    err = trial - target
    co = basis.T @ err
    residue = err - basis @ co
    parts = dict(mean=co[0]**2, trend=co[1]**2, daily=co[2:6] @ co[2:6],
                 twice=co[6:] @ co[6:], remainder=residue @ residue)
    assert np.isclose(sum(parts.values()), err @ err, rtol=1.e-11)
    return {k: float(v) for k, v in parts.items()}


def diagnostics(t, v):
    consecutive = np.diff(t) == 900
    same = (np.diff(v) == 0) & consecutive
    crossings = ((v[:-1] * v[1:]) < 0) & consecutive
    stops = np.flatnonzero(~np.r_[False, same, False])
    return dict(mean=float(v.mean()), sd=float(v.std()), repeated=int(same.sum()),
                longest=int(np.diff(stops).max()), turns=int(crossings.sum()),
                negative=int((v < 0).sum()), adjacent=int(consecutive.sum()))


def assess(t, y, methods):
    out = {}
    for band, ix in (("all", slice(None)), ("week1", slice(0, 672)), ("week2", slice(672, None))):
        valid = np.isfinite(y[ix])
        ts, truth = t[ix][valid], y[ix][valid]
        result = out[band] = dict(n=len(ts))
        if not len(ts):
            continue
        x = {k: v[ix][valid] for k, v in methods.items()}
        assert all(np.isfinite(v).all() for v in x.values())
        strong = (abs(truth) > 5.) & (abs(x["base"]) > 5.) & (abs(x["shear"]) > 5.)
        result["strong"] = int(strong.sum())
        result["measured"] = diagnostics(ts, truth)
        result["models"] = scores = {}
        for k, vals in x.items():
            error = vals - truth
            stressed = {str(a): float(np.sum((vals - truth * a)**2)) for a in (.95, 1., 1.05)}
            row = scores[k] = dict(signal=diagnostics(ts, vals), opposed=int(((vals * truth < 0) & strong).sum()),
                                   sse=stressed, bias=float(error.mean()))
            if len(ts) >= 96:
                row["parts"] = decomposition((ts - ts[0]) / 3600, truth, vals)
    return out


def run(src):
    sensor_file = OLD / "seasonbend-sensors.npz"
    pin = json.loads(sensor_file.with_suffix(".json").read_text())["hashes"][sensor_file.name]
    assert digest(sensor_file) == pin
    results = {}
    with np.load(sensor_file, allow_pickle=False) as store:
        for case in DATES.values():
            data = results[case] = {}
            with np.load(src / (case + ".npz"), allow_pickle=False) as f:
                t = f["t"]
                series = {m: f[m][:, :, 0] for m in MODES}
                data["supply"] = supply = {}
                freeport = list(SITES).index("FPT")
                for m in MODES:
                    change = series[m][:, freeport] - series["base"][:, freeport]
                    supply[m] = dict(mean_difference=float(change.mean()), rms_difference=float(np.mean(change**2)**.5),
                                     greatest=float(abs(change).max()))
                for j, s in enumerate(SITES):
                    y, _, _, _ = observe(store[case + "_" + s + "_discharge"], t)
                    data[s] = assess(t, y, {k: v[:, j] for k, v in series.items()})
    return results


def review(results):
    for d, result in results.items():
        print(d, "Freeport earlier-current RMS", round(result["supply"]["earlier"]["rms_difference"], 5))
        for s in ("SUT", "SSS"):
            row = result[s]["all"]
            print(s, "n", row["n"], "observed SD", round(row["measured"]["sd"], 3),
                  "longest same", row["measured"]["longest"], "turns", row["measured"]["turns"])
            for k in ("base", "shear"):
                m = row["models"][k]
                print(k, "bias/sd/turns", round(m["bias"], 3), round(m["signal"]["sd"], 3), m["signal"]["turns"],
                      "mean trend daily twice rest %", *[round(a / m["sse"]["1.0"] * 100, 1) for a in m["parts"].values()])
    for s in SITES:
        scores = {d: a[s]["all"] for d, a in results.items() if a[s]["all"]["n"] >= 1008
                  and a[s]["week1"]["n"] and a[s]["week2"]["n"]}
        if not scores:
            continue
        keep = sum(v["strong"] for v in scores.values())
        oppose = [sum(v["models"][k]["opposed"] for v in scores.values()) for k in ("base", "shear")]
        def percentage(omitted, a):
            left, right = [sum(v["models"][k]["sse"][str(a)] for d, v in scores.items() if d != omitted)
                           for k in ("base", "shear")]
            return round(100 * ((right / left)**.5 - 1.), 4)
        print(s, "strong oppositions", *oppose, "of", keep, "stress %",
              [percentage(None, a) for a in (.95, 1., 1.05)],
              "omissions %", [percentage(d, 1.) for d in scores] if len(scores) > 1 else [])


if __name__ == "__main__":
    root = Path(sys.argv[1])
    if root.is_file():
        review(json.loads(root.read_bytes()))
    else:
        data = run(root)
        Path(sys.argv[2]).write_text(json.dumps(data, indent=1, allow_nan=False) + "\n")
        review(data)
