"""Repeat conservative projection with moving-tide estimates in gaps."""

import sys
from dataclasses import replace

import numpy as np
from scipy.sparse import diags, eye, hstack, kron
from scipy.sparse.linalg import spsolve

from gd_balance import score
from gd_flow import BIN, closures
from gd_lock import complete, require, seal
from gd_project import NAMES, bounds, fields, support
from gd_source import AXES, CLOCK, HERE, X, save
from gd_transport import inject, run
from gd_wave import WAVE, assess, meter_tests, missing


def project(d, wave, omit=None, width=0.10, direct=False):
    fill, count, _ = missing(d, wave, omit)
    A = d.midpoint
    t, k = A.shape
    V = d.volumes
    mask = d.covered.copy()
    if omit is not None:
        mask[:, omit] = False
    est = np.where(mask, d.predicted, fill) * A
    if direct:
        return V.copy(), est
    relative = np.where(count > 0, width, 0.50)
    dq = np.where(mask, 0.03 + 0.25 * abs(d.predicted), relative) * A
    rerr = d.inflow * 0.30
    upstream = (est[:, 0] / dq[:, 0] ** 2 + d.inflow / rerr**2) / (
        1.0 / dq[:, 0] ** 2 + 1.0 / rerr**2
    )
    est[:, 0] = upstream
    dq[:, 0] = 1.0 / np.sqrt(1.0 / dq[:, 0] ** 2 + 1.0 / rerr**2)
    ht = diags([-1.0, 1.0], [0, 1], shape=(t, t + 1))
    hx = diags([-1.0, 1.0], [0, 1], shape=(k - 1, k))
    H = hstack([kron(ht, eye(k - 1)), BIN * kron(eye(t), hx)], format="csr")
    x = np.r_[V.ravel(), est.ravel()]
    var = np.r_[V.ravel() * 0.15, dq.ravel()] ** 2
    B = H.T.multiply(var[:, None])
    z = x - B @ spsolve((H @ B).tocsc(), H @ x)
    assert np.max(abs(H @ z)) < 2e-5
    return z[: V.size].reshape(V.shape), z[V.size :].reshape(t, k)


def under_cover(d, args):
    report = {}
    for i, name in enumerate(NAMES):
        a, b = project(d, omit=i, **args)
        altered = d.observed.copy()
        altered[:, i] = 12345.0
        x, y = project(replace(d, observed=altered), omit=i, **args)
        assert np.array_equal(x, a) and np.array_equal(y, b)
        check = assess(
            d.observed[:, i],
            b[:, i] / (d.midpoint[:, i] * d.fractions[:, i]),
            d.covered[:, i],
        )
        report[name] = check | {"max_volume": np.max(abs(a / d.volumes - 1.0))}
    return report


def candidate(day, wave, width=0.1, dx=30.0, placement="profile", direct=False):
    d = support(day, dx=dx, placement=placement)
    mode = "interpolate" if direct else "joint"
    opts = {"wave": wave, "width": width, "direct": direct}
    v, q = project(d, **opts)
    check = bounds(d, v, q, mode)
    held = under_cover(d, opts)
    check.update(
        held_mae=np.mean([i["mae"] for i in held.values()]),
        held_sign=np.mean([i["sign"] for i in held.values()]),
        held_volume_max=max(i["max_volume"] for i in held.values()),
    )
    doc = {
        "geometry": check,
        "held": held,
        "dx": dx,
        "placement": placement,
        "options": opts,
    }
    a, q = fields(d, v, q, mode)
    check["area_min"] = a.min()
    if check["max_volume"] > 0.5 or a.min() <= 0.0 or check["speed_max"] > 1.5:
        doc["skip"] = "Volume, positivity or velocity check"
        return doc
    u = q / a
    if np.abs(u).max() > 1.5:
        doc["skip"] = "Interior velocity check"
        return doc
    probes = {s: X[s] for s in AXES[day] if s != "R"}
    dose = inject(day, 0.5 * (d.grid[1:] + d.grid[:-1]))
    out = run(d.grid, dx, a, u, dose, probes, closures()["K"]["river"])
    summary, rows = score(day, out)
    summary.update(inclusive=np.mean([s["w1_min"] for s in rows.values()]))
    return doc | {"conservation": out.summary, "scores": summary, "sites": rows}


def run_day(day):
    meter = {p: meter_tests(day, p) for p in ("raw", "profile", "fit")}
    save(day + "-meters", meter)
    rows = {}
    cases = {k: {"wave": k} for k in WAVE}
    for wave in ("simultaneous", "gravity", "linear", "drag"):
        for tag, kw in {
            "direct": {"direct": True},
            "fine": {"dx": 15.0},
            "tight": {"width": 0.045},
            "loose": {"width": 0.2},
            "field": {"placement": "fit"},
            "low": {"placement": "bounded"},
        }.items():
            cases[wave + "_" + tag] = {"wave": wave, **kw}
    for name, kw in cases.items():
        z = candidate(day, **kw)
        rows[name] = z
        q = z["geometry"]
        s = z.get("scores", {})
        print(
            day,
            name,
            *[round(q[k], 3) for k in ("held_mae", "held_sign", "speed_max")],
            *[
                round(s.get(k, -1), 1)
                for k in ("w1_min", "inclusive", "peak_min", "hits")
            ],
            flush=True,
        )
    save(day + "-wave", rows)


def main(action):
    complete()
    require("follow")
    require("checked")
    names = [d + "-" + suffix + ".json" for d in CLOCK for suffix in ("wave", "meters")]
    if action == "lock":
        assert not any((HERE / f).exists() for f in names)
        seal(
            "wave",
            [
                "checked.json",
                "gd_wave.py",
                "gd_gaps.py",
                "pressure-plan.md",
                "gaps-plan.md",
                "coherence-plan.md",
                "prior.md",
            ],
        )
        return
    require("wave")
    if action == "run":
        for day in CLOCK:
            run_day(day)
    elif action == "done":
        seal("tide", ["wave.json", *names])
    elif action == "verify":
        require("tide")
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main(sys.argv[1])
