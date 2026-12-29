"""Common-support interval checks, physical units and paired block diagnostics."""

from datetime import UTC, datetime

import numpy as np
from cp_intervals import METHODS as OLD
from cp_intervals import radius
from cp_model import GROUPS
from cp_source import read as prior

from pb_policy import LEADS, METHODS, NOMINAL


def inspect(e, r, mask, level=0.8):
    ok = np.isfinite(e) & np.isfinite(r) & mask
    x = e[ok]
    v = r[ok]
    if not len(x):
        return {"n": 0}
    inside = abs(x) <= v
    loss = 2 * v + 2 / (1 - level) * np.maximum(abs(x) - v, 0)
    return {
        "n": len(x),
        "cover": inside.mean(),
        "width": 2 * v.mean(),
        "score": loss.mean(),
        "hotter": (x > v).sum(),
        "cooler": (x < -v).sum(),
    }


def paired(e, reference, candidate):
    rng = np.random.default_rng(642)
    start = rng.integers(0, len(e) - 13, (2000, 8))
    idx = (start[..., None] + np.arange(14)).reshape(len(start), -1)[:, : len(e)]
    ok = np.isfinite(e) & np.isfinite(reference) & np.isfinite(candidate)
    n = ok.sum(1)[idx].sum(1)
    use = n > 0

    def summarize(a):
        s = np.where(ok, a, 0).sum(1)[idx].sum(1)
        return np.quantile(s[use] / n[use], [0.025, 0.5, 0.975])

    diff = candidate - reference
    delta = (abs(e) <= candidate).astype(float) - (abs(e) <= reference)
    gap = np.maximum(abs(e) - candidate, 0) - np.maximum(abs(e) - reference, 0)
    return {
        "count": use.sum(),
        "cover": summarize(delta),
        "width": summarize(2 * diff),
        "score": summarize(2 * diff + 10 * gap),
    }


def check_reference(y, now, dates, truth, pred, values):
    # Recreate every earlier-method readiness mask before comparing the
    # pulse against the stored measurements for these exact target dates.
    old = prior(f"limits-{y}")
    fit = prior("limits-2023")["future_training"]
    ext = []
    for name in OLD:
        x = truth[:, :, -1] - pred[name][:, :, -1]
        earlier = np.full_like(x, np.nan)
        for i, issue in enumerate(now):
            ok = dates[:, -1] < issue
            for j in range(8):
                earlier[i, j] = radius(x[ok, j])
        ext.append(earlier)
        if name == "pulse":
            np.testing.assert_array_equal(
                earlier, values[:, :, METHODS.index("expanding"), 2, 1]
            )
            fixed = np.broadcast_to(np.asarray(fit[name]), x.shape)
            np.testing.assert_array_equal(
                fixed, values[:, :, METHODS.index("fixed"), 2, 1]
            )
    common = np.isfinite(np.stack(ext)).all(0)
    truth_error = truth[:, :, -1] - pred["pulse"][:, :, -1]
    tests = 0
    for m, k in GROUPS.items():
        for label, kind in (("expanding", "recent"), ("fixed", "fixed")):
            ref = old[m]["pulse"][kind]
            table = inspect(
                truth_error[:, k],
                values[:, k, METHODS.index(label), 2, 1],
                common[:, k],
            )
            for key, v in table.items():
                np.testing.assert_allclose(v, ref[key], atol=1e-12, rtol=0)
                tests += 1
    return common, tests


def evaluate(current, values, common):
    months = np.asarray(
        [datetime.fromtimestamp(int(v), UTC).month for v in current["launch"]]
    )
    result = {}
    for label, k in GROUPS.items():
        for j, lead in enumerate(LEADS):
            error = current["errors"][:, k, lead - 1]
            dates = current["target"][:, lead - 1]
            radii = values[:, k, :, j]
            supported = np.isfinite(radii).all((2, 3))
            limited = common[:, k] if lead == 14 else supported
            rows = {}
            for idx, name in enumerate(METHODS):
                a = radii[:, :, idx]
                r = a[:, :, 1]
                ok = np.isfinite(error) & np.isfinite(r)
                row = {
                    "available": inspect(error, r, ok),
                    "dates": np.unique(dates[ok.any(1)]).size,
                    "startup": inspect(
                        error,
                        r,
                        ~np.isfinite(radii[:, :, METHODS.index("expanding"), 1]),
                    ),
                    "previous_support": inspect(error, r, limited),
                    "matched": {
                        str(level): inspect(error, a[:, :, s], supported, level)
                        for s, level in enumerate(NOMINAL)
                    },
                }
                if lead == 14:
                    row.update(
                        {
                            "months": {
                                str(m): inspect(
                                    error[months == m],
                                    r[months == m],
                                    supported[months == m],
                                )
                                for m in (8, 9, 10, 11)
                            },
                            "gauges": [
                                inspect(x, v, z)
                                for x, v, z in zip(
                                    error.T, r.T, supported.T, strict=True
                                )
                            ],
                        }
                    )
                rows[name] = row
            if lead == 14:
                z = radii[:, :, :, 1]
                x = np.where(supported, error, np.nan)
                band = paired(
                    x,
                    z[:, :, METHODS.index("expanding")],
                    z[:, :, METHODS.index("calendar")],
                )
                rows["paired_calendar"] = band
            result[f"{label}_{lead}"] = rows
    return result
