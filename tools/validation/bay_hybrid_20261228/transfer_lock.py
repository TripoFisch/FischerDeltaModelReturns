"""Freeze the candidates before constructing the 2025 evaluation."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import summer

import thermal_recovery as recover
from thermal_memory import HERE, H, inputs, sun
from thermal_years import METHODS, set_year


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def snapshot():
    src = HERE.parents[2]
    paths = [
        HERE / (t + ".py")
        for t in (
            "thermal_memory",
            "thermal_guard",
            "thermal_anchor",
            "thermal_recovery",
            "thermal_years",
            "thermal_scores",
            "historical_heat",
            "earlier_data",
            "transfer_lock",
        )
    ]
    paths.extend(
        [
            Path(mod.__file__)
            for mod in (
                sun,
                summer,
                sun.cycles,
                sun.heat,
                sun.cycles.phase,
                sun.cycles.habitat,
            )
        ]
    )
    paths.extend(
        [sun.cycles.CFG, sun.cycles.FISH, HERE / "delta-frozen-temperature-plan.md"]
    )
    return {str(p.relative_to(src)): digest(p) for p in paths}


def independent(year):
    _groups, rows = inputs()
    if year != 2026:
        with np.load(HERE / f"weather-{year}.npz") as z:
            rows = {s: z[s] for s in rows}
    set_year(year)
    checked = 0
    with np.load(Path(os.environ["RESEARCH"]) / f"build/transfer-{year}.npz") as z:
        y, p = z["obs"], z["forecast"]
        names = z["names"].tolist()
    for i in range(0, len(sun.ISSUES), 14):
        t = int(sun.ISSUES[i])
        for j, name in enumerate(names):
            if not np.isfinite(p[i, j, 0, 0, 0]):
                continue
            a = rows[name]
            prefix = a[a[:, 0] <= t]
            # Matured day-one residuals are calculated from predictions
            # actually available before this issue, not fitted values.
            usable = []
            for k in range(max(0, i - 28), i):
                assert sun.ISSUES[k] + 24 * H <= t
                target = y[k, j, 0]
                ok = np.isfinite(target)
                if ok.sum() >= 18:
                    usable.append(
                        np.mean(p[k, j, 0, ok, METHODS.index("clock")] - target[ok])
                    )
            change = 0.0
            if len(usable) >= 14:
                med = np.median(usable)
                se = (
                    1.2533
                    * max(0.1, 1.4826 * np.median(abs(np.asarray(usable) - med)))
                    / len(usable) ** 0.5
                )
                change = np.sign(med) * max(0.0, abs(med) - se)
            assert np.isfinite(prefix).all()
            if recover.plateau(prefix, t) is not None:
                change = 0.0
            np.testing.assert_allclose(
                p[i, j, :, :, METHODS.index("clock")] - change,
                p[i, j, :, :, METHODS.index("sequential")],
                rtol=0,
                atol=1e-12,
            )
            checked += 1
    return checked


def run():
    lock = HERE / "transfer-lock.json"
    assert not lock.exists() and not (HERE / "weather-2025.npz").exists()
    obj = {
        "primary": "sequential",
        "secondary": "clock",
        "checked": {str(y): independent(y) for y in (2024, 2026)},
        "inputs": snapshot(),
    }
    with lock.open("x") as f:
        json.dump(obj, f, indent=1)
    print(obj["checked"], digest(lock))


if __name__ == "__main__":
    run()
