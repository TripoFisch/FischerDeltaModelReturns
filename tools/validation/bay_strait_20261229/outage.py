"""Keep an outage local. Input arrays are restricted by site before a launch."""

from __future__ import annotations

import sys

import numpy as np

from forecast_strait import HOUR, LEADS, STORE, H, calendar
from orbit import fields
from score_strait import BANDS, decision, panel
from support_strait import LEVELS, civil, dump, timestamp

KEPT = np.arange(len(LEVELS)) != 1


def independent(sample, delay=1):
    tide, _ = fields(sample)
    d = np.load(sample + "-inputs.npz")
    t, y = d["t"], d["obs"].copy()
    p = d["external"]
    if sample == "transfer":
        y[t < timestamp("20240801"), 1] = np.nan
    valid = []
    origins = calendar(sample)
    for now in origins:
        j = np.searchsorted(t, now) + 1 - delay
        assert t[j - 1] == now - delay * HOUR
        ok = np.isfinite(y[j - H : j])
        valid.append(
            (ok.sum(0) >= 0.85 * H) & (ok[-25:].sum(0) >= 20) & (ok[-72:].sum(0) >= 58)
        )
    valid = np.stack(valid)
    k = np.searchsorted(t, origins)
    prior = k[:, None] - np.arange(72)[None, :] - delay
    target = k[:, None] + LEADS
    z = y[target]
    predictions = {"published": p[target]}
    for name, basis in [
        ("control", tide["annual_alt"]),
        ("long", tide["long"]),
        ("reference_adjusted", p),
    ]:
        resid = y[prior] - basis[prior]
        mean = np.nansum(resid, 1) / np.maximum(1, np.isfinite(resid).sum(1))
        v = basis[target] + mean[:, None, :]
        v[~np.broadcast_to(valid[:, None, :], v.shape)] = np.nan
        predictions[name] = v
    audit = {}
    for key, fn in (("control", "water"), ("long", "orbit")):
        m = np.load(STORE / f"{fn}-{sample}-{delay}.npz")
        mask = np.isin(origins, m["t"])
        idx = np.searchsorted(m["t"], origins[mask])
        delta = abs(m[key][idx] - predictions[key][mask])
        assert np.nanmax(delta) < 1e-9
        audit[key] = {
            "maximum": float(np.nanmax(delta)),
            "pairs": int(np.isfinite(delta).sum()),
        }
    np.savez_compressed(
        STORE / f"outage-{sample}-{delay}.npz",
        origins=origins,
        valid=valid,
        obs=z,
        raw=d["raw"][target],
        **predictions,
    )
    return audit


def block(d, key, rows, sites):
    obs = d[key][rows][:, :, sites]
    model = {
        m: d[m][rows][:, :, sites]
        for m in ("control", "long", "published", "reference_adjusted")
    }
    if not len(obs):
        return None
    return panel(obs, model, BANDS, np.asarray(LEVELS)[sites].tolist())


def run(sample):
    out = {}
    for lag in (1, 5):
        out["audit_" + str(lag)] = independent(sample, lag)
        a = np.load(STORE / f"outage-{sample}-{lag}.npz")
        t, v = a["origins"], a["valid"]
        eligible = v[:, KEPT].all(1)
        out["support_" + str(lag)] = {
            "total": len(t),
            "valid": v.sum(0).tolist(),
            "eligible_six": int(eligible.sum()),
            "eligible_seven": int(v.all(1).sum()),
            "gate_only": [civil(q) for q in t[v[:, 1]]],
        }
        if lag == 5:
            out["delayed"] = block(a, "obs", eligible, KEPT)
            continue
        out["main"] = block(a, "obs", eligible, KEPT)
        out["independent"] = block(a, "obs", np.ones(len(t), dtype=bool), KEPT)
        out["spaced"] = block(a, "obs", eligible & (np.arange(len(t)) % 5 == 0), KEPT)
        out["finite"] = block(a, "raw", eligible, KEPT)
        out["gate"] = block(a, "obs", v[:, 1], ~KEPT)
        for name, which in (
            (
                "early",
                t < timestamp(str(2023 if sample == "develop" else 2024) + "0801"),
            ),
            (
                "late",
                t >= timestamp(str(2023 if sample == "develop" else 2024) + "0801"),
            ),
        ):
            out[name] = block(a, "obs", eligible & which, KEPT)
    out["decision"] = decision(out, "long")
    dump(sample + "-outage", out)
    for k in ("main", "independent", "early", "late", "gate"):
        print(
            k,
            [
                (m, round(row["equal_rmse"] * 100, 3))
                for m, row in out[k]["whole"]["models"].items()
            ]
            if out[k]
            else None,
        )


if __name__ == "__main__":
    for sample in sys.argv[1:]:
        run(sample)
