"""Reconstruct just the 2024 development cases from the public temperature archive."""

import hashlib
import json
from pathlib import Path

import numpy as np
from climate_memory import make
from shadow import Clock, pool
from thermal_guard import plateau
from thermal_recovery import repair
from thermal_years import set_year, sun

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "bay_hybrid_20261228"
ROLE = {g: [r["site"] for r in stations] for g, stations in sun.cycles.config().items()}
NAMES = [v for group in ROLE.values() for v in group]


def load(path):
    return json.loads(path.read_bytes())


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def forecasts(paths):
    set_year(2024)
    model = make()
    cfg = load(SOURCE / "climate-coefficients.json")
    sun_curve = sun.solar()
    times = sun.ISSUES.copy()
    assert len(times) == 142 and len(NAMES) == 12
    shape = (len(times), len(NAMES), 336)
    clocks = [None] * len(times)
    enabled = np.zeros(shape[:2], bool)
    ref = {k: np.full(shape, np.nan) for k in ("guard", "confidence", "hold")}
    for i, stamp in enumerate(times):
        issue = int(stamp)
        past = {s: v[v[:, 0] <= issue] for s, v in paths.items()}
        fits = {
            s: sun.coefficients(past[s], issue, sun_curve) for s in ROLE["interior"]
        }
        clocks[i] = []
        for j, s in enumerate(NAMES):
            a = past[s]
            latest = int(a[-1, 0]) if len(a) else 0
            assert latest <= issue
            clocks[i].append(Clock(issue, issue, latest, None))
            base = sun.predict(a, issue, s, fits)
            if base is None:
                continue
            guard = base[:, 4]
            prev = plateau(a, issue)
            if prev is not None and np.sum(prev[:, 0] > prev[-1, 0] - 86400) >= 18:
                guard = repair(prev, issue, base, None)[:, 1]
            trial = model(a, issue, cfg[s], np.column_stack((base, guard)))[:, 1]
            ref["hold"][i, j] = base[:, 0]
            ref["guard"][i, j] = guard
            ref["confidence"][i, j] = trial
            hourly = (issue - a[:, 0]) / 3600
            recent = hourly[(hourly < 168) & (hourly >= 0)]
            assert np.all(recent % 1 == 0)
            present = np.isin(np.arange(168), recent)
            enabled[i, j] = (
                present[:2].any()
                and np.sum(present[:25]) >= 20
                and np.sum(present[24:] & present[:-24]) >= 100
            )
    assert np.isfinite(ref["confidence"][:, :, 0]).sum() == 1629
    return times, ref, enabled, clocks


def shared(issues, candidates, enabled, clocks):
    result = dict(candidates)
    counts = {g: {} for g in ROLE}
    for control in ("guard", "confidence"):
        out = candidates[control].copy()
        for g, sites in ROLE.items():
            ix = [NAMES.index(s) for s in sites]
            count = 0
            for i, t in enumerate(issues):
                projected, eligible = pool(
                    [clocks[i][j] for j in ix],
                    t + 3600 * np.arange(1, 337),
                    candidates[control][i, ix].T,
                    enabled[i, ix],
                    retrospective=True,
                )
                out[i, ix] = projected.T
                if np.sum(eligible) >= 4:
                    count += int(eligible.sum())
            numbers = np.isfinite(out[:, ix, 0])
            changed = (
                np.max(abs(out[:, ix] - candidates[control][:, ix]), axis=2) > 1.0e-10
            )
            counts[g][control] = {
                "issued": int(numbers.sum()),
                "eligible": count,
                "changed": int(changed.sum()),
                "unchanged": int(numbers.sum() - changed.sum()),
            }
        result["pooled_" + control] = out
    return result, counts


def observed(paths, issues, has):
    result = np.full_like(has, np.nan)
    for j, s in enumerate(NAMES):
        row = dict(paths[s][:, :2])
        for i, t in enumerate(issues):
            if not np.isfinite(has[i, j, 0]):
                continue
            day = np.array(
                [row.get(h, np.nan) for h in t + np.arange(1, 337) * 3600]
            ).reshape(14, 24)
            day[np.isfinite(day).sum(axis=1) < 18] = np.nan
            result[i, j] = day.ravel()
    return result


def build(out):
    file = SOURCE / "weather-2024.npz"
    with np.load(file, allow_pickle=False) as z:
        arrays = {k: z[k] for k in NAMES}
    times, controls, enabled, clocks = forecasts(arrays)
    methods, counts = shared(times, controls, enabled, clocks)
    truth = observed(arrays, times, controls["hold"])
    np.savez(
        out / "historical.npz", times=times, truth=truth, enabled=enabled, **methods
    )
    files = [
        "weather-2024.npz",
        "climate-coefficients.json",
        "climate-sensitivity.json",
        "memory-verification.json",
        "thermal_guard.py",
        "thermal_recovery.py",
        "thermal_years.py",
        "climate_memory.py",
    ]
    receipt = {
        "groups": ROLE,
        "counts": counts,
        "inputs": {n: fingerprint(SOURCE / n) for n in files},
        "shadow": fingerprint(HERE / "shadow.py"),
        "array": fingerprint(out / "historical.npz"),
    }
    (out / "season.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(counts)


if __name__ == "__main__":
    import sys

    build(Path(sys.argv[1]))
