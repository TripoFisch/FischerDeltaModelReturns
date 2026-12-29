"""Attribution at the previously declared Gridley temperature and flow screen."""

from datetime import UTC, datetime

import numpy as np

from gl_forecast import line
from gl_source import BIO, CACHE, HP, YEARS, H, digest, openings, read, report, save

TC = 20.5
QC = read("seasonal", HP)["cut"][3][1]


def energy(y):
    path = CACHE["BIOCACHE"] / f"paths-{y}.npz"
    assert digest(path) in str(read("receipts", BIO))
    with np.load(path, allow_pickle=False) as z:
        fields = (
            "time",
            "clean_flow",
            "clean",
            "t_branch_blend",
            "temp",
            "flow",
            "flow_prior",
            "flow_hold",
            "flow_mean",
        )
        return {k: z[k].copy() for k in fields}


def run(y):
    t, a, *_ = openings(y)
    z = energy(y)
    temp = z["temp"][:, 7]
    model = z["t_branch_blend"][:, 7]
    obs = z["flow"][:, 3]
    clean = z["clean"][:, 7] & z["clean_flow"][:, 3]
    dates = z["time"][:, None] + 24 * H * np.arange(1, 15)
    i = np.searchsorted(t, z["time"])
    np.testing.assert_array_equal(t[i], z["time"])
    leads = np.arange(1, 337)
    path = a["flow"][i[:, None] + leads].reshape(-1, 14, 24)
    count = np.isfinite(path).sum(axis=-1)
    actual = np.where(
        count >= 18, np.nansum(path, axis=-1) / np.maximum(1, count), np.nan
    )
    np.testing.assert_allclose(actual, obs, rtol=0, atol=1.0e-9, equal_nan=True)

    def daily(x):
        return x.reshape(-1, 14, 24).mean(axis=-1)

    q = {k: z["flow_" + k][:, 3] for k in ("prior", "mean", "hold")}
    base = np.isfinite(temp + obs + model + q["prior"] + q["hold"] + q["mean"])
    for age in (1, 2):
        f, _, _ = line(a, i - age, age, leads)
        for k in (
            "hold",
            "previous",
            "total",
            "supported",
            "split",
            "six_split",
            "fade_split",
        ):
            q[f"{k}_{age}"] = daily(f[k])
    together = base & np.logical_and.reduce([np.isfinite(v) for v in q.values()])
    truth = (temp > TC) & (obs > QC)
    # A sensitivity bracket, not a calibrated accuracy claim.
    far = (abs(temp - TC) > 0.3) & (abs(obs - QC) > 0.05 * QC)

    def screen(tm, flow, allowed):
        valid = allowed & np.isfinite(flow + tm)
        need = truth & valid
        yes = (tm > TC) & (flow > QC) & valid
        positive = np.unique(dates[need])
        return {
            "n": valid.sum(),
            "issues": valid.any(1).sum(),
            "dates": len(np.unique(dates[valid])),
            "positive": need.sum(),
            "hits": (need & yes).sum(),
            "misses": (need & ~yes).sum(),
            "false": (yes & ~need).sum(),
            "miss_clean_far": (need & ~yes & far & clean).sum(),
            "positive_dates": len(positive),
            "dates_caught": len(np.unique(dates[need & yes])),
            "dates_false": len(np.unique(dates[~need & yes])),
            "T": report((tm - temp)[valid]),
            "Q": report((flow - obs)[valid]),
        }

    out = {
        "thresholds": [TC, QC],
        "possible": temp.size,
        "valid": base.sum(),
        "common_pairs": together.sum(),
        "clean": (clean & base).sum(),
        "observed_T_above": (base & (temp > TC)).sum(),
        "observed_Q_above": (base & (obs > QC)).sum(),
        "near_T": (base & (abs(temp - TC) <= 0.3)).sum(),
        "near_Q": (base & (abs(obs - QC) <= 0.05 * QC)).sum(),
        "targets": [],
    }
    for key, allowed in (
        ("available", base),
        ("common", together),
        ("clean_far", base & far & clean),
        ("day14", together & (np.arange(14) == 13)),
    ):
        out[key] = {
            "historical_launch_estimates": {
                k: screen(model, flow, allowed) for k, flow in q.items()
            },
            "future_temperature": {
                k: screen(temp, flow, allowed) for k, flow in q.items()
            },
            "future_flow": screen(model, obs, allowed),
        }
    for d in np.unique(dates[base & truth]):
        idx = base & (dates == d)
        x = temp[idx]
        v = obs[idx]
        assert np.ptp(x) == 0 and np.ptp(v) == 0
        mask = idx & (model > TC)
        out["targets"].append(
            {
                "end_UTC": datetime.fromtimestamp(int(d), UTC).isoformat(),
                "mean_T": x[0],
                "mean_Q": v[0],
                "pairs": idx.sum(),
                "clean_far": (idx & clean & far).sum(),
                "temp_hits": mask.sum(),
                "flow_hits": {k: (idx & (flow > QC)).sum() for k, flow in q.items()},
                "joint_hits": {k: (mask & (flow > QC)).sum() for k, flow in q.items()},
            }
        )
    return out


if __name__ == "__main__":
    save("heat", {y: run(y) for y in YEARS})
