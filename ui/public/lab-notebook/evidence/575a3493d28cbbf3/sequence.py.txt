"""Post-launch diagnostics. No output from here may feed a prediction."""

import numpy as np
from score import labels

from discharge import residual, usgs
from forecast import DATES, history, read
from paired import compact, inputs

SITES = {5: "PCT", 11: "MAL", 12: "GZL", 6: "CSE", 8: "ANH"}
TRACK = (
    "base",
    "fade",
    "half",
    "main",
    "pulse",
    "front",
    "arrival",
    "earlier",
    "through",
    "split",
    "splitShrink",
    "splitNoTide",
    "point",
    "moving",
)


def bins(x):
    v = x[np.isfinite(x)]
    entry = {"readings": len(v)}
    if len(v) >= 75:
        entry.update(
            mean=float(np.mean(v)),
            low=float(np.percentile(v, 10)),
            high=float(np.percentile(v, 90)),
        )
    return entry


def station(q, pred, j):
    rec = []
    for r in range(0, len(q), 100):
        end = min(r + 100, len(q))
        obs = q[r:end]
        part = bins(obs)
        part["hours"] = [(r + 1) / 4.0, end / 4.0]
        valid = np.isfinite(obs)
        if "mean" in part:
            errors = {
                k: float(u[r:end, j][valid].mean() - part["mean"])
                for k, u in pred.items()
                if k in TRACK and np.isfinite(u[r:end, j][valid]).all()
            }
            part["bias"] = errors
        rec.append(part)
    return rec


def tide_by_phase(y, pred, j):
    valid = np.isfinite(y)
    # Classify by simulated concentration, independently of observed errors.
    under = np.zeros(len(y), bool)
    for start in range(0, len(y), 100):
        part = pred["base"][start : start + 100, j]
        under[start : start + len(part)] = part <= np.median(part)
    result = {}
    for key, mask in (("fresh_half", under), ("salty_half", ~under)):
        ok = valid & mask
        if ok.sum() < 24:
            continue
        record = {"n": int(ok.sum())}
        for k in TRACK:
            delta = pred[k][ok, j] - y[ok]
            if np.isfinite(delta).all():
                record[k] = [float(delta.mean()), float(np.sqrt(np.mean(delta**2)))]
        result[key] = record
    return result


def timing(y, pred, j):
    common = np.flatnonzero(np.isfinite(y))
    keep = common[(common >= 1) & (common + 1 < len(y))]
    return {
        k: [
            round(float(np.sqrt(np.mean((v[keep + lag, j] - y[keep]) ** 2))), 4)
            for lag in (-1, 0, 1)
        ]
        for k, v in pred.items()
        if k in TRACK and len(keep) >= 24 and np.isfinite(v[:, j]).all()
    }


def main():
    raw, _ = usgs()
    results = {}
    for c in DATES:
        source = read("launches.json")["receipts"][c]
        p = inputs(c, "nominal")
        y, _, _ = labels(c)
        t, x, future = history(c, source, 0)
        assert t[-1] < future[0]
        blocks = [
            residual(raw, t[-1] + i * 72 * 3600) for i in range(1, 1 + len(y) // 288)
        ]
        out = {"post_72h": blocks}
        for j, tag in SITES.items():
            out[tag] = {
                "history": [bins(r) for r in np.split(x[-600:, j], 6)],
                "observed": station(y[:, j], p, j),
                "halves": tide_by_phase(y[:, j], p, j),
                "timing": timing(y[:, j], p, j),
            }
        results[c] = out
    compact("sequence", results)


if __name__ == "__main__":
    main()
