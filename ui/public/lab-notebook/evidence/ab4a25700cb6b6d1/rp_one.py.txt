"""One measurement per configuration. All other known flows are targets."""

from dataclasses import replace

import numpy as np
from fdmr_plugins.river_routing.channel import wide_channel

from rp_data import GRADE, WIDTH, rows
from rp_physics import depth, section, vector
from rp_scores import metrics
from rp_sources import read, save


def evaluate(t, label, p):
    train = t.q.argmin() if label == "lowest" else t.q.argmax()
    q = t.q[train]
    h = t.h[train]
    # Treat Q and observed H as the calibration pair. Neither target depth
    # nor target speed is used in any calculation.
    u = q / (h * WIDTH)
    n = h ** (2.0 / 3.0) * np.sqrt(GRADE) / u
    c = u / np.sqrt(h * GRADE)
    t = t.take(np.arange(len(t)) != train)
    out = {
        "constant_velocity": t.q / (u * WIDTH),
        "low_submergence": h * (t.q / q) ** 0.4,
    }
    for key, kwargs in (("manning", {"manning_n": n}), ("chezy", {"chezy": c})):
        base = wide_channel(WIDTH, GRADE, **kwargs)
        np.testing.assert_allclose(base.depth(q), h, rtol=1.0e-12)
        out[key] = np.array([base.depth(d) for d in t.q])
    blind = replace(t, h=None, r=None, u=None, us=None, u_us=None)
    for k in ("bed_fitted", "bed_published"):
        u0 = vector(blind, p, k, np.full(len(t), h))
        out[k] = depth(blind, p, k, t.q / WIDTH * u0 / u)
    ratio = t.q / q
    low = np.zeros(len(t))
    hi = np.full(len(t), 3.0)
    for _ in range(50):
        mid = (low + hi) / 2
        lt = mid / h * (section(mid) / section(h)) ** (2.0 / 3.0) < ratio
        low = np.where(lt, mid, low)
        hi = np.where(lt, hi, mid)
    out["fixed_wall"] = (low + hi) / 2.0
    assert np.all([np.all(np.diff(v[np.argsort(t.q)]) > 0.0) for v in out.values()])
    return t.h, out


def each(v, p, mode):
    forecasts = {}
    truth = []
    for g in np.unique(v.group):
        h, out = evaluate(v.take(v.group == g), mode, p)
        truth.extend(h)
        for k, value in out.items():
            forecasts.setdefault(k, []).extend(value)
    return {
        k: metrics(np.array(x) * 1000.0, np.array(truth) * 1000.0)
        for k, x in forecasts.items()
    }


if __name__ == "__main__":
    from rp_data import subsets

    p = read("calibration")
    lab = rows()["lab"].grade()
    sets = subsets({"lab": lab}) | {"all": lab}
    summary = {}
    for mode in ("lowest", "highest"):
        scores = {key: each(v, p, mode) for key, v in sets.items()}
        print(mode, {k: round(v["rmse"], 2) for k, v in scores["test"].items()})
        summary[mode] = scores
    save("reference", summary)
