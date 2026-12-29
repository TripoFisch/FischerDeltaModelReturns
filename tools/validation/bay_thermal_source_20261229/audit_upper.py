"""Perturb future observations in memory and check every launch calculation."""

from unittest.mock import patch

import numpy as np

from collect_source import CHALLENGE, DEV, HERE, read, save
from evaluate_source import PRIMARY, bounds
from forcing_source import DAY, SEASONS, launch
from freeze_source import verify
from score_source import forecast

LOAD = np.load


def future(year, issue):
    path = HERE / f"water-{year}.npz"
    with LOAD(path) as f:
        revised = dict(f)
    h = revised["hours"]
    for key, v in revised.items():
        if key != "hours" and not key.endswith("_flags"):
            v[h > issue] = 500.0
    # Use an in-memory archive and leave the original untouched.
    from io import BytesIO

    raw = BytesIO()
    np.savez(raw, **revised)
    data = raw.getvalue()

    def load(name, *args, **kwargs):
        if name == path:
            return LOAD(BytesIO(data), allow_pickle=False)
        return LOAD(name, *args, **kwargs)

    return load


def run():
    verify()
    out = {}
    for y in (DEV, *CHALLENGE):
        for season in SEASONS:
            for label in ("main", "civil", "embargo"):
                x, target, _ = launch(y, season, label)
                m = len(target) // 2
                t = x["time"][m]
                fit = read("source-fits.json")["civil" if label == "civil" else "main"]
                with patch.object(np, "load", future(y, t)):
                    z, changed, _ = launch(y, season, label)
                assert not np.array_equal(target[m:], changed[m:], equal_nan=True)
                for k, v in x.items():
                    np.testing.assert_array_equal(z[k][: m + 1], v[: m + 1])
                p = forecast(x, fit, label)
                q = forecast({k: v[: m + 1] for k, v in z.items()}, fit, label)
                for key in p:
                    np.testing.assert_allclose(
                        p[key][: m + 1], q[key], equal_nan=True, rtol=0, atol=1e-10
                    )
                # Even a day that ends precisely at issue remains ineligible for a band.
                denied = target.copy()
                denied[
                    x["time"][:, None, None]
                    + DAY * np.arange(1, 15)
                    + np.zeros_like(denied)
                    >= t
                ] = 500.0
                estimates = np.stack([p["hold"], p[PRIMARY["temp"]]], axis=-1)[:, :5]
                before = bounds(x["time"], target[:, :5], estimates)
                denied_ranges = bounds(x["time"], denied[:, :5], estimates)
                np.testing.assert_array_equal(before[: m + 1], denied_ranges[: m + 1])
                out[f"{y}-{season}-{label}"] = {
                    "cutoff": t,
                    "issues": m + 1,
                    "outputs": len(p),
                    "unchanged_inputs": True,
                    "unchanged_forecasts": True,
                    "unchanged_bounds": True,
                }
    save("causality.json", out)


if __name__ == "__main__":
    run()
