"""Unit-volume transfer of in-flight release changes. No issued hydrograph needed."""

import sys

import numpy as np
from scipy.optimize import minimize

from gridley_history import TARGET, change, hourly
from gridley_issued import groups
from gridley_metrics import event, point
from gridley_sources import read, save

M = 12
LAGS = np.arange(1, M + 1)
LEADS = (1, 2, 3, 6, 12, 24)
KEYS = ("three", "cascade", "fitted", "regime")


def line(t, q, u, k):
    return np.where((u[k] <= t) & (u[k] > 0), q[k], np.nan)


def samples(group):
    t, q, _, u = hourly(group)
    release = line(t, q, u, "THA85")
    gridley = line(t, q, u, "GRL20")
    finite = np.isfinite(release)
    lag = np.arange(M + 1, len(t))
    matrix = release[lag[:, None] - LAGS] - release[lag[:, None] - LAGS - 1]
    y = gridley[lag] - gridley[lag - 1]
    keep = np.isfinite(y) & np.isfinite(matrix).all(1) & finite[lag - 1]
    return matrix[keep], y[keep], release[lag[keep] - 1], release[finite]


def developed():
    pairs = [samples(k) for k in ("2021", "2022")]
    x, y, r, v = [np.concatenate(i) for i in zip(*pairs, strict=True)]
    center = np.median(v)
    three = np.zeros(M)
    three[2] = 1.0
    # Smooth positive packet around an approximately three-hour translation.
    cascade = (LAGS**2) * np.exp(-LAGS)
    cascade /= cascade.sum()
    weights = {"three": three, "cascade": cascade}
    out = {"threshold_m3_s": center, "training_rows": len(x)}
    for name, take in [
        ("fitted", np.ones(len(x), bool)),
        ("low", r < center),
        ("high", r >= center),
    ]:
        X, z = x[take], y[take]

        def residual(w, X=X, z=z):
            return np.mean((X @ w - z) ** 2)

        ans = minimize(
            residual,
            cascade,
            method="SLSQP",
            bounds=[(0.0, 1.0)] * M,
            constraints={"type": "eq", "fun": lambda w: w.sum() - 1.0},
            options={"ftol": 1.0e-12, "maxiter": 200},
        )
        assert ans.success and abs(ans.x.sum() - 1.0) < 1.0e-9
        weights[name] = ans.x / ans.x.sum()
    out["weights"] = {}
    for k, w in weights.items():
        assert np.min(w) >= 0 and abs(w.sum() - 1.0) < 1.0e-10
        impulse = np.convolve(np.r_[1.0, np.zeros(2 * M)], w)
        step = np.convolve(np.ones(2 * M), w)
        assert abs(impulse.sum() - 1.0) < 1.0e-10 and np.allclose(step[M : 2 * M], 1.0)
        out["weights"][k] = {
            "values": list(w),
            "centroid": w @ LAGS,
            "training": point(x @ w - y),
            "step_error": np.max(abs(step[M : 2 * M] - 1.0)),
            "impulse_total": impulse.sum(),
        }
    d = np.median(y - x @ weights["fitted"])
    out["median_unexplained_delta"] = d
    offset = {}
    for name, mask in [
        ("all", lambda v: v >= 0),
        ("high", lambda v: v >= center),
        ("low", lambda v: v < center),
    ]:
        data = []
        for k in ("2021", "2022"):
            t, q, _, u = hourly(k)
            r = line(t, q, u, "THA85")[:-3]
            g = line(t, q, u, "GRL20")[3:]
            ok = mask(r) & np.isfinite(g) & (r > 0)
            data.extend((g[ok] - r[ok]).tolist())
        offset[name] = {"n": len(data), "median": float(np.median(data))}
    out["offset"] = offset
    save("kernels", out)
    return out


def carry(v):
    keep = np.isfinite(v)
    indices = np.maximum.accumulate(np.where(keep, np.arange(len(v)), -1))
    return np.where(indices >= 0, v[indices], np.nan)


def route(r, weights, base_index, leads):
    """Carry only the release history supplied. No future gauge is sampled."""
    end = len(r) - 1
    ix = base_index - LAGS
    old = r[np.clip(ix, 0, end)]
    future = r[np.clip(end + leads[..., None] - LAGS, 0, end)]
    if np.ndim(weights) == 1:
        return np.sum((future - old) * weights, axis=-1)
    return np.sum((future - old) * weights[..., None, :], axis=-1)


def weighted(d, release):
    weights = {k: np.asarray(v["values"]) for k, v in d["weights"].items()}
    k = "low" if release < d["threshold_m3_s"] else "high"
    return {k: weights[k] for k in KEYS[:-1]} | {"regime": weights[k]}


def trailing(p):
    recent = p.q["GRL20"][-24:]
    ok = np.isfinite(recent)
    return float(np.mean(recent[ok])) if ok.any() else np.nan


def baseline(p):
    last, _ = p.last("GRL20")
    return {"hold": np.full(336, last), "mean24": np.full(336, trailing(p))}


def catchment(p, d):
    q0, age = p.last("GRL20")
    q = p.q["GRL20"]
    release, _how = p.last("THA85")
    index = len(q) - 1 - (age - p.omitted) if age is not None else -1
    raw = p.q["THA85"]
    r = carry(raw)
    # Deviations are relative to the last known GRL sample, even during
    # an outage. Unlike verification, a missing input may use a causal hold.
    g = q[3:] - r[:-3]
    recent = g[-24:]
    local = float(np.nanmedian(recent)) if np.isfinite(recent).any() else np.nan
    center = d["threshold_m3_s"]
    regime = d["offset"]["low" if release < center else "high"]["median"]
    w = weighted(d, release)
    paths = {}
    for method, values in w.items():
        diff = (
            route(r, values, index, TARGET + p.omitted)
            if index >= M
            else np.full(336, np.nan)
        )
        paths[method] = np.maximum(0.0, q0 + diff)
    prior = r[index - 3] if index >= 3 else np.nan
    offset = q0 - prior
    shifted = paths["three"] - q0 + prior
    for label, target in (("regime", regime), ("zero", 0.0), ("recent", local)):
        for hours in (24, 72):
            paths[f"relax_{label}_{hours}"] = np.maximum(
                0.0,
                shifted
                + target
                + (offset - target) * np.exp(-(TARGET + p.omitted) / hours),
            )
    paths["ratio"] = (
        np.maximum(0.0, shifted * q0 / prior) if prior > 0 else np.full(336, np.nan)
    )
    paths["release_only"] = np.full(336, release)
    paths["historical"] = np.full(
        336, max(release + regime, 0.0) if np.isfinite(release) else np.nan
    )
    paths["recent"] = np.full(336, release + local)
    return paths


def evaluate(group, d, by_lead=False):
    t, q, _, u = hourly(group)
    g = line(t, q, u, "GRL20")
    r = line(t, q, u, "THA85")
    # A launch at i+1 knows at most the hour i. A lead h therefore
    # verifies at i+1+h. Require valid recent releases for all 12 lags.
    i = np.arange(M + 1, len(r) - (1 if by_lead else max(LEADS)) - 1)
    # Late short leads stay eligible even when day one is unavailable.
    if by_lead:
        g = np.pad(g, (0, max(LEADS)), constant_values=np.nan)
    old = r[i[:, None] - LAGS]
    mask = np.isfinite(g[i]) & np.isfinite(old).all(1) & np.isfinite(r[i])
    i = i[mask]
    old = old[mask]
    flag = change(r[i - 1], r[i])
    w = {k: np.asarray(v["values"]) for k, v in d["weights"].items()}
    w["regime"] = np.where((r[i] >= d["threshold_m3_s"])[:, None], w["high"], w["low"])
    output = {
        "starts": len(i),
        "missing_history": len(mask) - len(i),
        "pulse": int((flag != 0).sum()),
        "distinct_pulse_runs": int(np.sum(np.diff(i[flag != 0], prepend=-10) > 1)),
        "leads": {},
    }
    for lead in LEADS:
        y = g[i + 1 + lead]
        future = r[i[:, None] + np.minimum(0, 1 + lead - LAGS)]
        diff = future - old
        vals = {"hold": g[i]}
        for k in KEYS:
            vals[k] = np.maximum(0.0, g[i] + (diff * w[k]).sum(1))
        vals["pulse_only"] = np.where(flag != 0, vals["three"], g[i])
        tests = {}
        for name, take in [
            ("pulse", flag != 0),
            ("quiet", flag == 0),
            ("all", np.ones(len(i), bool)),
        ]:
            tests[name] = {
                k: dict(
                    point((p - y)[take]), events=event(y[take], p[take], g[i[take]])
                )
                for k, p in vals.items()
            }
        output["leads"][lead] = tests
    return output


def choose(panel):
    def score(k):
        rows = [panel["leads"][h]["all"][k] for h in (1, 2, 3, 6)]
        return np.sqrt(
            sum(r["n"] * r["rmse"] ** 2 for r in rows) / sum(r["n"] for r in rows)
        )

    errors = {k: score(k) for k in KEYS}
    return {"error_2023": errors, "selected": min(errors, key=errors.get)}


def main(mode):
    d = developed() if mode == "open" else read("kernels")
    for group in groups(mode):
        ans = evaluate(group, d)
        save("pulse-" + group, ans)
        if group == "2023":
            save("lag-selection", choose(ans))
        print(
            group,
            ans["starts"],
            ans["pulse"],
            ans["distinct_pulse_runs"],
            {
                k: round(v["rmse"], 2)
                for k, v in ans["leads"][3]["pulse"].items()
                if v.get("n")
            },
        )


if __name__ == "__main__":
    main(sys.argv[1])
