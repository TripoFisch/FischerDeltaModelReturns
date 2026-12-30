"""Out-of-window test of whether published velocity explains discharge."""
from pathlib import Path
import json
import sys

import numpy as np

from get_meter import DATES, SITES, sha
from meter_audit import times, parse
from meter_phase import tide


def design(h, v):
    return np.column_stack([np.ones_like(v), h, v, h * v])


def calibrate(z, v, q):
    datum = z.mean()
    X = design(z - datum, v)
    coeff, _, rank, _ = np.linalg.lstsq(X, q, rcond=None)
    assert len(z) >= 504 and rank == 4
    return dict(datum=float(datum), level=[float(z.min()), float(z.max())],
                velocity=[float(v.min()), float(v.max())], velocity_only=float(v @ q / (v @ v)),
                coefficients=coeff.tolist(), constant=float(q.mean()), n=len(z))


def check(z, v, q, fit):
    a, b = fit["level"]
    c, d = fit["velocity"]
    inside = (z >= a) & (z <= b) & (v >= c) & (v <= d)
    models = dict(fixed=np.full_like(q, fit["constant"]), velocity=v * fit["velocity_only"],
                  combined=design(z - fit["datum"], v) @ fit["coefficients"])
    report = {}
    for name, ok in (("all", np.ones_like(inside)), ("inside", inside), ("outside", ~inside)):
        cell = report[name] = dict(n=int(ok.sum()))
        if not ok.any():
            continue
        for method, pred in models.items():
            e = (pred - q)[ok]
            cell[method] = dict(rms=float(np.mean(e**2)**.5), bias=float(e.mean()),
                                opposing=int((pred[ok] * q[ok] < 0).sum()))
    return report


def review(src, pins):
    out = {s: {} for s in SITES}
    for key in DATES:
        f = src / (key + ".json")
        assert sha(f) == pins["pages"][f.name]["sha256"]
        t = times(key)
        data, _ = parse(json.loads(f.read_bytes()), t)
        for site in SITES:
            z, v, q = [data[site, k] for k in (1, 21, 20)]
            ok = np.isfinite(z + v + q)
            station = out[site]
            selected = ok.copy()
            if key == "sep03":
                selected[:672] = False
                training = ok & ~selected
                station["fit"] = calibrate(z[training], v[training], q[training])
            away = ok & (abs(v) >= .1)
            strong = ok & (abs(v) > .05) & (abs(q) > 5.)
            row = station[key] = dict(n=int(ok.sum()), signed_r=float(np.corrcoef(v[ok], q[ok])[0, 1]),
                strong=int(strong.sum()), strong_opposed=int((strong & (q * v < 0)).sum()),
                v_negative=int((v[ok] < 0).sum()), q_negative=int((q[ok] < 0).sum()),
                away=int(away.sum()), provisional_area=float(np.median(q[away] / v[away])) if away.any() else None,
                test=check(z[selected], v[selected], q[selected], station["fit"]))
            if ok.sum() >= 1008:
                row["amplitude"] = {k: abs(tide(t[ok], y[ok])) for k, y in (("h", z), ("v", v), ("q", q))}
    return out


if __name__ == "__main__":
    pins = json.loads(Path(sys.argv[2]).read_bytes())
    print(json.dumps(review(Path(sys.argv[1]), pins), indent=1, allow_nan=False))
