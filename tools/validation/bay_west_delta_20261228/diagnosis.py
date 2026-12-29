"""Directional delivery, backing flows and oscillations on the locked baseline."""

import json

import numpy as np

from common_west import CASES, DSJ, EMM, HERE, PRIOR, series
from paths import TARGETS

M2 = 12.4206


def tide(t, values):
    """Fit on identical sampling masks. Use hours since the same reference."""
    h = (t - t[0]) / 3600
    x = [np.ones_like(h), h - h.mean()]
    for period in (M2, 12, 23.9345, 25.8193):
        a = h * 2 * np.pi / period
        x.extend((np.cos(a), np.sin(a)))
    co = np.linalg.lstsq(np.array(x).T, values, rcond=None)[0]
    return float(np.hypot(*co[2:4])), float(np.arctan2(co[3], co[2]) * M2 / (2 * np.pi))


def tidal(t, obs, y):
    mask = np.isfinite(obs)
    if mask.mean() < 0.75:
        return None
    oa, ot = tide(t[mask], obs[mask])
    ya, yt = tide(t[mask], y[mask])
    return {
        "n": int(mask.sum()),
        "observed": oa,
        "model": ya,
        "delay": (yt - ot + M2 / 2) % M2 - M2 / 2,
        "bias": float((y - obs)[mask].mean()),
        "amplitude_error": abs(oa - ya),
    }


def supply(raw):
    ports = raw["ports"].sum(axis=0)
    nodes = raw["totals"].sum(axis=0)
    ext = json.loads(str(raw["external"]))
    out = {}
    for i, node in enumerate(TARGETS):
        a = {
            "destinations": TARGETS[node],
            "external": [s for s, v in ext if v == node],
        }
        _w, _m, v, s = nodes[i]
        a["delivered_m3"] = v
        a["conductivity"] = s / v
        a["ports"] = {}
        for (n, k), p in zip(raw["keys"], ports, strict=True):
            if n != node:
                continue
            a["ports"][int(k)] = {
                "in_m3": p[0],
                "in_tracer": p[1],
                "out_m3": p[2],
                "out_tracer": p[3],
                "to_branch_m3": p[4],
                "to_branch_tracer": p[5],
                "fraction": p[4] / v,
                "routed_ec": p[5] / p[4] if p[4] > 1 else None,
            }
        a["other_fraction"] = 1 - sum(r["fraction"] for r in a["ports"].values())
        a["other_tracer"] = s - sum(r["to_branch_tracer"] for r in a["ports"].values())
        assert a["other_fraction"] >= -1e-7
        out[node] = a
    return out


def record(case):
    with np.load(HERE / (case + "-paths.npz")) as raw:
        assert raw["residual"] < 1e-6
        data = supply(raw)
        t = raw["t"]
    with np.load(PRIOR / (case + "-observed.npz")) as f:
        np.testing.assert_array_equal(t, f["t"])
        prior = series(case, "prior")[1]["y"]
        ts = {}
        for site in (DSJ, EMM):
            j = f["names"].tolist().index(site)
            ts[site] = tidal(t, f["actual"][:, j], prior[:, j])
    return {"nodes": data, "tides": ts}


if __name__ == "__main__":
    study = {c: record(c) for c in CASES}
    (HERE / "delivery.json").write_text(
        json.dumps(study, indent=2, allow_nan=False) + "\n"
    )
    for c, v in study.items():
        d = v["nodes"]
        print(
            c,
            [round(d[n]["conductivity"]) for n in TARGETS],
            round(d[223]["ports"][215]["fraction"], 2),
            [round(d[n]["delivered_m3"] / 1e6) for n in TARGETS],
            [
                [round(s[k], 2) for k in ("bias", "observed", "model", "delay")]
                if s
                else "-"
                for s in v["tides"].values()
            ],
        )
