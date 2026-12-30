"""Shared slow water temperature changes at fixed registered gauges."""

import json
import os
from contextlib import closing
from pathlib import Path

import numpy as np
from liberty import pairs
from pondchannels import (
    ARCHIVE,
    BANDS,
    KEYS,
    ROOT,
    THERMAL,
    connect,
    digest,
    expanded,
    get,
    matched,
    scores,
)


def centre(signal):
    if len(signal) < 96:
        raise ValueError("A complete launch day is required")
    avg = np.convolve(signal, np.ones(96) / 96, mode="valid")
    return np.pad(avg, (47, 48), mode="edge")


def hourly(history, issue):
    if not history:
        return None
    t = np.array(sorted(history))
    assert 0 <= issue - t[-1] and issue - t[0] < 86400
    bins = (issue - t) // 3600
    y = np.array([history[q] for q in t])
    if len(np.unique(bins)) < 20:
        return None
    return float(np.mean([y[bins == b].mean() for b in np.unique(bins)]))


def forecast(local, other, previous, issue):
    """All forecasts depend only on known channel runs and pre-issue measurements."""
    if not previous or issue - max(previous) > 14400:
        return None
    assert max(previous) <= issue and np.isfinite(local).all()
    y0 = previous[max(previous)]
    slow = centre(local)
    fast = local - slow
    local_change = slow - slow[0]
    peers = [x - x[0] for x in map(centre, other)]
    if len(peers) < 3:
        raise ValueError("Too few independent other channels")
    shared = np.median(peers, axis=0)
    common = (shared + local_change) * 0.5
    anchored = y0 + (fast - fast[0])
    persisted = anchored + local_change
    thermal = hourly(previous, issue)
    if thermal is None:
        adjusted = persisted
    else:
        equilibrium = thermal + common + fast
        adjusted = equilibrium + (y0 - equilibrium[0]) * np.exp(
            -np.arange(len(local)) / 96
        )
    out = {
        "channel": local,
        "hold": np.full_like(local, y0),
        "local": persisted,
        "half": anchored + common,
        "shared": anchored + shared,
        "equilibrium": adjusted,
    }
    for x in out.values():
        assert np.isfinite(x).all() and -2 <= x.min() <= x.max() <= 45
    return out, thermal is not None


def donor_indices(meta, cols, site):
    peers = {}
    target = meta[site]["channel"]
    for j, s in enumerate(cols["names"]):
        code = meta[s]["channel"]
        d = meta[s]["gap_m"]
        valid = meta[s]["eligible"] or (
            meta[s]["original"] and d is not None and d <= 500
        )
        if valid and code != target:
            peers[code] = j
    return peers


def evaluate(times, predictions, issue, paired):
    ix, y, held = paired
    np.testing.assert_array_equal(predictions["hold"][ix], held)
    lead = (times[ix] - issue) / 3600
    stats = {}
    for band, (lo, hi) in BANDS.items():
        take = (lead > lo) & (lead <= hi)
        stats[band] = scores(y[take], {k: v[ix[take]] for k, v in predictions.items()})
    a, b = pairs(times[ix])
    stats["changes"] = scores(
        y[b] - y[a], {k: v[ix[b]] - v[ix[a]] for k, v in predictions.items()}
    )
    return stats


def run(study="thermfront", prepare=None):
    u = Path(os.environ["U"])
    src = Path(os.environ["REF"])
    assert digest(src) == ARCHIVE
    prior = json.loads((ROOT / "pondflux-levels.json").read_bytes())["issues"]
    meta = json.loads((ROOT / "pondchannels.json").read_bytes())["details"]
    out = {"archive": ARCHIVE, "issues": {}}
    with closing(connect(src)) as db:
        for day in KEYS:
            m = prior[day]["meta"]
            issue = m["issue"]
            cols, times, fields, certified = expanded(u, day, m)
            values = fields["control"]
            rows = {}
            if prepare is not None:
                apply, log = prepare(db, day, cols, times, values, meta)
                out.setdefault("inputs", {})[day] = log
            out["issues"][day] = {
                "certified": certified,
                "stations": rows,
                "issue": issue,
            }
            for j, s in enumerate(cols["names"]):
                if not (meta[s]["eligible"] or meta[s]["original"]):
                    continue
                peers = donor_indices(meta, cols, s)
                prior_obs, _ = get(db, s, THERMAL, issue - 86400 + 900, issue)
                projected = forecast(
                    values[:, j],
                    [values[:, k] for k in peers.values()],
                    prior_obs,
                    issue,
                )
                chk, observed = matched(db, s, issue, times)
                rows[s] = chk
                chk["peers"] = sorted(peers)
                if observed is None:
                    continue
                pred, full = projected
                if prepare is not None:
                    apply(s, pred, chk)
                chk["observed_cycle"] = full
                chk["bands"] = evaluate(times, pred, issue, observed)
    (u / (study + ".json")).write_text(
        json.dumps(out, allow_nan=False, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    run()
