"""Attribution only. Water values below do not enter any forecast."""

from unittest.mock import patch

import numpy as np
import of_sources
from hz_source import RAW
from rr_data import mean

from sp_model import DAY, dates, trends

KEYS = (
    "base",
    "step",
    "step_one",
    "step_stored_one",
    "three_one",
    "seven_one",
    "three_two",
    "bounded_one",
    "target_one",
    "band_one",
    "step_reverse",
)


def groups(y, start):
    indicators = [(start <= a) & (start + 14 * DAY > a) for a in dates(y)]
    assert not (indicators[0] & indicators[1]).any()
    return {
        "june1": indicators[0],
        "june16": indicators[1],
        "other": ~(indicators[0] | indicators[1]),
        "all": np.ones(len(start), bool),
    }


def pulse(y, f, t, pred):
    results = {}
    for key, where in groups(y, f["issue"]).items():
        subset = t[where, 5:8]
        base = pred["base"][where, 5:8]
        ok = np.isfinite(subset + base)
        out = {}
        for k in KEYS:
            proposed = pred[k][where, 5:8]
            row = {}
            for name, lead in (("daily", slice(None)), ("last", slice(-1, None))):
                records = []
                for j in range(3):
                    mask = ok[:, j, lead]
                    error = (proposed - subset)[:, j, lead][mask]
                    shifted = abs(proposed - base)[:, j, lead][mask] > 1e-10
                    records.append(
                        {
                            "count": error.size,
                            "moved": shifted.sum(),
                            "rmse": np.sqrt((error**2).mean()) if error.size else None,
                            "bias": error.mean() if error.size else None,
                        }
                    )
                row[name] = records
            out[k] = row
        results[key] = {
            "starts": where.sum(),
            "sites": ["FTA", "FOW", "GRL"],
            "scores": out,
        }
    return results


def upstream(y, f):
    with patch.object(of_sources, "CACHE", RAW):
        t, data, _ = of_sources.unpack(y)
    ix = np.searchsorted(t, f["issue"])
    temp = mean(data["ORF25"])
    initial = temp[ix, None]
    np.testing.assert_allclose(initial[:, 0], f["ORF25"], atol=1e-10, rtol=0)
    observed = temp[ix[:, None] + np.arange(1, 15)]
    alternatives = trends(
        y, {"start": f["issue"], "history": np.stack([initial, initial], axis=-1)}
    )
    alternatives["hold"] = np.zeros_like(observed)
    valid = np.isfinite(initial + observed)
    scored = {}
    for k, delta in alternatives.items():
        error = initial + delta - observed
        scored[k] = {}
        for label, mask in groups(y, f["issue"]).items():
            for lead, select in (("all", True), ("day14", np.arange(14) == 13)):
                ok = valid & mask[:, None] & select
                e = error[ok]
                scored[k][label + "_" + lead] = {
                    "n": e.size,
                    "rmse": np.sqrt(np.mean(e**2)) if len(e) else None,
                }
    shifts = {}
    for a in ("ORF25", "FRA"):
        found = []
        for b in dates(y):
            i = np.searchsorted(t, b + DAY)
            sample = data[a][i - 3 : i + 3]
            clean = np.isfinite(sample).all() and not np.any(
                data[a + "flag"][i - 3 : i + 3]
            )
            b1, b2 = sample.reshape(2, 3, 24).mean((1, 2))
            found.append(
                {"start": b, "valid": clean, "change": b2 - b1 if clean else None}
            )
        shifts[a] = found
    return {"scores": scored, "observed": shifts}
