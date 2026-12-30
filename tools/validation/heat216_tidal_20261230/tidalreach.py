"""Score new, geographically screened instruments after all previous controls pass."""

import numpy as np
from liberty import pairs
from targets import BASE, FRESH, U, campaign, each

BANDS = {
    "all": (0, 336),
    "hour_one": (0, 1),
    "day_one": (0, 24),
    "days_2_7": (24, 168),
    "days_8_14": (168, 336),
    "day_14": (312, 336),
}


def profile(y, pred):
    if not len(y):
        return None
    error = np.array(pred) - y
    assert error.shape == (len(pred), len(y)) and np.isfinite(error).all()
    return {
        "n": len(y),
        "rmse": np.sqrt(np.mean(error**2, axis=1)).tolist(),
        "bias": np.mean(error, axis=1).tolist(),
        "mae": np.mean(np.abs(error), axis=1).tolist(),
    }


def metrics(y, lead, fields):
    rows = {}
    for k, (lo, hi) in BANDS.items():
        mask = (lead > lo * 3600) & (lead <= hi * 3600)
        rows[k] = profile(y[mask], fields[:, mask])
    first, last = pairs(lead)
    rows["changes"] = profile(y[last] - y[first], fields[:, last] - fields[:, first])
    return rows


def collect(source):
    controls = 0
    evidence = {}
    for s, (pred, detail, idx, y, lead) in source.items():
        if s not in FRESH:
            controls += len(y)
            continue
        results = metrics(y, lead, np.array([pred[k][idx] for k in BASE]))
        evidence[s] = {"history": detail, "scores": results}
    return controls, evidence


def run():
    raw = {"archive": campaign.ARCHIVE, "methods": list(BASE), "issues": {}}
    for d, params, _, source in each():
        n, entries = collect(source)
        raw["issues"][d] = {"meta": params[0], "previous_readings": n, "new": entries}
    campaign.save(U / "tidalreach.json", raw)


if __name__ == "__main__":
    run()
