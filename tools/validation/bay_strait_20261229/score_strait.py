"""Same station, clock and mask for each panel. No recentering except labeled tide shape."""

from __future__ import annotations

import sys

import numpy as np

from collect_strait import LEVELS
from forecast_strait import HOUR, LEADS, MATRIX_NAMES, STORE, calendar
from support_strait import dump

BANDS = {
    "whole": (1, 336),
    "short": (1, 48),
    "middle": (49, 168),
    "week2": (169, 336),
    "day14": (313, 336),
}
DAYS = {f"day{i + 1}": (24 * i + 1, 24 * (i + 1)) for i in range(14)}


def evaluate(y, models, minimum, stations):
    """Columns are stations. Shape removes means within site and issue only."""
    valid = np.isfinite(y)
    for pred in models.values():
        valid &= np.isfinite(pred)
    n = valid.sum(axis=1)
    n0 = n.copy()
    valid &= (n >= minimum)[:, None, :]
    n = valid.sum(axis=1)
    if not np.all(n.sum(0) > 0):
        raise ValueError("no common records for a station")
    pairs = n.sum(axis=0)
    out = {
        "stations": list(stations),
        "pairs": pairs.tolist(),
        "possible": [int(y.shape[0] * y.shape[1])] * len(stations),
        "complete": (n > 0).sum(axis=0).tolist(),
        "available": n0.sum(0).tolist(),
        "models": {},
    }

    def spread(z):
        return np.where(valid, z, -np.inf).max(1) - np.where(valid, z, np.inf).min(1)

    dy = np.where(n > 0, spread(y), 0)
    per = {}
    for key, pred in models.items():
        e = np.where(valid, pred - y, 0)
        mean = e.sum(1) / np.maximum(n, 1)
        shape = np.where(valid, e - mean[:, None, :], 0)
        rmse = np.sqrt((e * e).sum((0, 1)) / pairs)
        abs_e = np.abs(e).sum((0, 1)) / pairs
        bias = e.sum((0, 1)) / pairs
        re = np.where(n > 0, spread(pred), 0) - dy
        delta = re.sum(0) / (n > 0).sum(0)
        tide = np.sqrt((shape * shape).sum((0, 1)) / pairs)
        per[key] = np.sqrt((e * e).sum(1) / np.maximum(n, 1))
        out["models"][key] = {
            "rmse": rmse.tolist(),
            "mae": abs_e.tolist(),
            "bias": bias.tolist(),
            "shape": tide.tolist(),
            "range_error": delta.tolist(),
            "equal_rmse": rmse.mean(),
            "equal_mae": abs_e.mean(),
            "equal_shape": tide.mean(),
        }
    ok = (n > 0).all(1)
    if "control" in models and ok.any():
        for key in models:
            dif = (per[key][ok] - per["control"][ok]).mean(1)
            out["models"][key].update(
                gain_starts=int(np.sum(dif < 0)),
                usable_starts=len(dif),
                paired_change_p10_50_90=np.quantile(dif, [0.1, 0.5, 0.9]).tolist(),
            )
    return out


def panel(y, models, span, stations):
    out = {}
    for name, (a, b) in span.items():
        view = slice(a - 1, b)
        out[name] = evaluate(
            y[:, view, :],
            {k: v[:, view, :] for k, v in models.items()},
            0.9 * (b - a + 1),
            stations,
        )
    return out


def paired(sample, delay=1, raw=False, spaced=False, sources=None):
    src = np.load(sample + "-inputs.npz")
    water = np.load(STORE / f"water-{sample}-{delay}.npz")
    t = water["t"]
    keep = np.isin(t, calendar(sample)[:: 5 if spaced else 1])
    rows = t[keep, None] + LEADS[None, :] * HOUR
    i = np.searchsorted(src["t"], rows)
    assert np.array_equal(src["t"][i], rows)
    y = src["raw" if raw else "obs"][i]
    models = {k: water[k][keep] for k in MATRIX_NAMES}
    models["published"] = src["external"][i]
    if sources:
        for fname in sources:
            tmp = np.load(STORE / f"{fname}-{sample}-{delay}.npz")
            np.testing.assert_array_equal(tmp["t"], t)
            for k in tmp.files:
                if k != "t":
                    models[k] = tmp[k][keep]
    return y, models


def decision(panels, candidate, ctrl="control"):
    nominal = panels["main"]

    def errors(panel, band, name):
        return np.asarray(panels[panel][band]["models"][name]["rmse"])

    def change(panel, band):
        return float(
            errors(panel, band, candidate).mean() / errors(panel, band, ctrl).mean() - 1
        )

    gains = {b: change("main", b) for b in BANDS}
    site_changes = {
        k: errors("main", k, candidate) / errors("main", k, ctrl) - 1 for k in BANDS
    }
    worst = max(site_changes, key=lambda k: float(max(site_changes[k])))
    station = int(np.argmax(site_changes[worst]))
    worst_change = site_changes[worst][station]
    others = {q: change(q, "whole") for q in ("delayed", "spaced", "finite")}
    diff = errors("main", "whole", candidate) - errors("main", "whole", ctrl)
    external = errors("main", "whole", candidate) - errors("main", "whole", "published")
    pass_gate = bool(
        max(gains["whole"], gains["week2"]) <= -0.01
        and max(gains["short"], gains["day14"]) <= 0
        and worst_change <= 0.05
        and max(others.values()) < 0
    )
    return {
        "reference": ctrl,
        "pass_gate": pass_gate,
        "rmse_changes": gains,
        "worst_site": nominal[worst]["stations"][station],
        "worst_band": worst,
        "worst_change": worst_change,
        "other_full": others,
        "sites_won": int(sum(diff < 0)),
        "largest_change_omit_one": float(max((diff.sum() - diff) / (len(diff) - 1))),
        "sites_won_published": int(sum(external < 0)),
        "equal_change_published": external.mean(),
        "station_changes_published": external.tolist(),
    }


def run(sample, stem="water", sources=None):
    scores = {}
    for name, options in [
        ("main", {}),
        ("spaced", {"spaced": True}),
        ("delayed", {"delay": 5}),
        ("finite", {"raw": True}),
    ]:
        y, m = paired(sample, sources=sources, **options)
        scores[name] = panel(y, m, BANDS, LEVELS)
        if name == "main":
            dump(f"{stem}-{sample}-daily", panel(y, m, DAYS, LEVELS))
    decisions = {}
    for k in m:
        refs = (
            ["control", "grouped"] if k in ("volume", "rate", "drain") else ["control"]
        )
        decisions[k] = [decision(scores, k, ctrl) for ctrl in refs]
        whole = scores["main"]["whole"]["models"][k]
        print(
            k,
            round(100 * whole["equal_rmse"], 3),
            round(100 * whole["equal_shape"], 3),
            [round(100 * g, 2) for g in decisions[k][0]["rmse_changes"].values()],
            decisions[k][0]["sites_won_published"],
            all(d["pass_gate"] for d in decisions[k]),
        )
    dump(f"{stem}-{sample}-scores", scores)
    dump(f"{stem}-{sample}-decisions", decisions)


if __name__ == "__main__":
    for sample in sys.argv[1:]:
        run(sample)
