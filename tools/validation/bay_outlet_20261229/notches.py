"""Fixed causal filters for astronomical contamination, and a water-account blend."""

from pathlib import Path
from unittest.mock import patch

import account as a
import numpy as np
from scipy.linalg import solve

import dto
import gauges as g
import issuance as u
import nowcast as n

TAGS = ("notch", "process", "slow", "fast", "account")
ALL = (*n.METHODS, *TAGS)
N = n.CUTOFF_HOUR
CLOCK = np.arange(N) / 4.0
EXTRAS = [
    1 / 12.6583,
    1 / 12.0000,
    1 / 23.9345,
    1 / 26.8684,
    1 / 12.1916,
    1 / (7.0 * 24.0),
    1 / (14.0 * 24.0),
]
SUBSET = ["hold", "godin", "dto", *TAGS]
DELAYS = n.DELAYS


def cancel():
    w = np.ones(4) / 4.0
    for f in n.FREQ:
        phase = 2.0 * np.pi * f / 4.0
        k = int(np.floor(np.pi / phase))
        angle = phase * np.array([0, k, k + 1])
        matrix = np.stack([np.ones(3), np.cos(angle), np.sin(angle)])
        solution = np.linalg.solve(matrix, np.array([1.0, 0.0, 0.0]))
        assert np.min(solution) > -1.0e-12
        box = np.zeros(k + 2)
        box[[0, k, k + 1]] = solution
        w = np.convolve(w, box)
    assert len(w) <= N and min(w) >= -1.0e-12
    return np.pad(w, (0, N - len(w)))


def projected(q):
    # Each previous lag is a sum of earlier increments. Pairwise covariances
    # count shared steps backward from the latest admitted measurement.
    count = np.arange(N)
    cov = np.eye(N) + q * np.minimum.outer(count, count)
    keep = np.delete(n.matrix(CLOCK), 1, axis=1)
    V = solve(cov, keep, assume_a="pos")
    targets = np.zeros(V.shape[1])
    targets[0] = 1.0
    weight = V @ solve(keep.T @ V, targets, assume_a="pos")
    assert np.max(abs(keep.T @ weight - targets)) < 1.0e-10
    return weight


def characteristics(w):
    def gain(f):
        return float(abs(w @ np.exp(2j * np.pi * CLOCK * f)))

    cancelled = [gain(f) for f in n.FREQ]
    assert max(cancelled) < 1.0e-10 and abs(w.sum() - 1.0) < 1.0e-10
    test = 23.0 + sum(
        (i + 1) * 300.0 * np.cos(2 * np.pi * f * CLOCK + i)
        for i, f in enumerate(n.FREQ)
    )
    assert abs(w @ test - 23.0) < 1.0e-6
    return {
        "sum": w.sum(),
        "minimum": w.min(),
        "lag_h": w @ CLOCK,
        "max_rejection_frequency_gain": max(cancelled),
        "noise_gain": np.linalg.norm(w),
        "impulse": w.tolist(),
        "extra_gain_by_period_h": {str(round(1.0 / f, 4)): gain(f) for f in EXTRAS},
    }


def archive_inputs():
    trace, accounts, records, diff = n.proxy()
    assert diff < 1.0e-8
    original = dto.read(Path("short.json"))
    source = Path("short-errors.npz")
    assert a.sha(source) == original["error_sha256"]
    panels = {}
    with np.load(source, allow_pickle=False) as f:
        for h in DELAYS:
            rows = n.outputs(trace, accounts, records, h)
            dates, p, _mass, w, _c, targets, counters = rows
            assert np.array_equal(dates, f[f"dates_{h}"])
            assert np.array_equal(w, f[f"known_fraction_{h}"])
            assert counters == original["scores"][str(h)]["omissions"]
            for index, name in enumerate(("proxy", "Dayflow")):
                signed = p - targets[:, index, None, :]
                assert np.array_equal(signed, f[f"errors_{name}_{h}"], equal_nan=True)
            panels[h] = rows
    return trace, panels


def add(trace, dates, base, weights, h):
    def now(raw, stop):
        return weights @ raw[stop - N : stop][::-1]

    expanded = []
    for i, ordinal in enumerate(dates):
        stamp = a.midnight(n.date.fromordinal(int(ordinal)), n.ZONE)
        stop = (stamp - g.FROM) // 900 - 4 * h
        assert g.STAMP[stop - 1] == stamp - h * 3600 - 900
        forecasts = now(trace, stop)
        poison = trace.copy()
        poison[stop:] = -1.0e6
        assert np.array_equal(forecasts, now(poison, stop))
        simple = 0.5 * (base[i, 1, 0] + base[i, 3, 0])
        values = np.r_[forecasts, simple]
        assert np.isfinite(values).all()
        expanded.append(np.tile(values[:, None], (1, 14)))
    result = np.concatenate([base, np.stack(expanded)], axis=1)
    return result[:, [ALL.index(k) for k in SUBSET]]


def main():
    lock = Path("notches.sha256")
    assert not Path("early.json").exists()
    for line in lock.read_text().splitlines():
        sha, f = line.split("  ", 1)
        assert Path(f).name == f and a.sha(Path(f)) == sha
    w = np.stack(
        [cancel(), *[projected(scale / 96.0**2) for scale in (1.0, 0.25, 4.0)]]
    )
    checks = {k: characteristics(q) for k, q in zip(TAGS[:4], w, strict=True)}
    print({k: round(float(v["lag_h"]), 2) for k, v in checks.items()}, flush=True)
    trace, panels = archive_inputs()
    saved = {}
    tables = {}
    for h, (dates, base, _, _, _, obs, missing) in panels.items():
        forecast = add(trace, dates, base, w, h)
        scores = {"paired": len(dates), "omissions": missing}
        saved[f"dates_{h}"] = dates
        with patch.object(u, "METHODS", SUBSET):
            for name, y in zip(
                ("proxy", "Dayflow"), obs.transpose(1, 0, 2), strict=True
            ):
                saved[f"errors_{name}_{h}"] = forecast - y[:, None, :]
                scores[name] = n.panel(forecast, y, dates)
        tables[h] = scores
        first = scores["proxy"]["all_available_by_lead"]["1"]
        print(
            h, len(dates), {k: round(float(row["rms"]), 2) for k, row in first.items()}
        )
    verdict = {k: n.assess(tables, k) for k in TAGS}
    dest = Path("early-errors.npz")
    np.savez_compressed(dest, **saved)
    print(verdict, flush=True)
    a.store(
        "early",
        {
            "identity": a.sha(lock),
            "error_sha256": a.sha(dest),
            "methods": SUBSET,
            "frequencies_per_hour": n.FREQ.tolist(),
            "filters": checks,
            "delays_h": DELAYS,
            "scores": tables,
            "decisions": verdict,
            "sensitivity": ["slow", "fast"],
        },
    )


if __name__ == "__main__":
    main()
