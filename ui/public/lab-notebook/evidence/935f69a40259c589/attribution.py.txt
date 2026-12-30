"""Post-event diagnosis only. Does a routed measured error explain the residual?"""

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from imports import quarters
from measure import connect
from memory import readings
from report import KEYS, SITES, check, kernel, load
from trace_heat import load as case


def daily(v, y, ctrl):
    rows = []
    for start in range(0, len(v), 96):
        q = v[start : start + 96]
        err = y[start : start + 96] - ctrl[start : start + 96]
        ok = (q > 0) & np.isfinite(err)
        n = int(ok.sum())
        share = float(q[ok].sum() / q.sum()) if q.sum() > 0 else 0.0
        supported = n >= 48 and share >= 0.8
        value = float(np.average(err[ok], weights=q[ok])) if supported else None
        rows.append({"receiving": n, "share": share, "delta": value})
    return rows


def diagnose(day, work, root, db, out):
    _, key, _, d, g, w, _, clock = case(day, work, root / "season" / "09-18")
    prior = load(out / "forecast.json")["issues"][day]
    pulse = load(out / "pulses.json")[day]
    assert key == pulse["meta"]["water"] and d["issue"] == pulse["meta"]["issue"]
    n = int(prior["meta"]["supported_h"] * 4)
    issue = d["issue"]
    t = issue + np.arange(1, n + 1) * 900
    ix = (t - d["start"]) // 900
    np.testing.assert_array_equal(t, d["start"] + 900 * ix)
    constant = np.asarray(d["temperature"]["sac"])[ix]
    at = int(np.searchsorted(clock, issue))
    np.testing.assert_array_equal(clock[at + 3 : at + 3 * n + 1 : 3], t)
    q = quarters(w.qext[at + 1 : at + 3 * n + 1][:, [g.qext_names.index("sac")]])
    assert np.isclose(q[:96].sum(), pulse["meta"]["positive_volume"])

    def view(s):
        r = readings(db, s, issue + 1, int(t[-1]))
        return np.array([r.get(k, (np.nan, None))[0] for k in t])

    days = daily(q, view("FPT"), constant)
    y = view("RVB")
    valid = np.isfinite(y)
    j = list(SITES).index("RVB")
    with np.load(out / "point" / (day + ".npz")) as f:
        clock = f["times"]
        np.testing.assert_array_equal(clock[:n], t)
        forecasts = {k: f[k][:n, j].astype(float) for k in ("base", "pair")}
    h, c = (check(out / m / (day + "-C.npz"), clock) for m in ("warm", "cold"))
    effect = kernel((h[:n, j] - c[:n, j]) * 0.5, [r["delta"] or 0.0 for r in days])
    timing = pulse["response"]["RVB"]["heat"]
    lead = (t - issue) / 3600.0
    result = {"days": days}
    for label, keep in (
        ("all", valid),
        ("before", valid & (lead < timing["first"])),
        ("late", valid & (lead >= timing["peak_hour"])),
    ):
        r = result[label] = {"n": int(keep.sum())}
        if not keep.any():
            continue

        def rms(z, keep=keep):
            return float(np.sqrt(np.mean(z[keep] ** 2)))

        r["effect"] = rms(effect)
        for k, p in forecasts.items():
            err = p - y
            r[k] = {"original": rms(err), "residual": rms(err + effect)}
            if label == "all":
                old = prior["metrics"]["all"]["RVB"][k]
                assert r["n"] == old["n"] and abs(old["rmse"] - rms(err)) < 1e-10
    return result


if __name__ == "__main__":
    work, root, archive, out = map(Path, sys.argv[1:])
    with closing(connect(archive)) as conn:
        results = {k: diagnose(k, work, root, conn, out) for k in KEYS}
    (out / "attribution.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    for k, v in results.items():
        print(k, sum(r["delta"] is not None for r in v["days"]), v["all"])
