"""Run predeclared shore-clock and distributed-pressure alternatives separately."""

import sys
from pathlib import Path

import numpy as np

import peaks
from banks import load
from decisions import evaluate, guard
from original import GRIDS, PERIODS, H, frozen, mesh, read
from reduced import Delayed, Distributed, History

NAMES = ("lag", "lateral")
DT = 300


def fields(label, dx):
    assert label in NAMES
    bank = load(dx)
    return Delayed(dx, bank, DT) if label == "lag" else Distributed(dx, bank)


def test(label, dx):
    f = fields(label, dx)
    n = len(f.core)
    audit = guard(f)
    uniform = {}
    for h in mesh.LEV:
        z = np.full(n, h, dtype=float)
        if label == "lag":
            f.past = f.equilibrium(z)
        w = f.volume(z)
        delta = abs(f.original.volume(z).sum() - w.sum())
        assert delta < 1.0 and min(w) > 0.0
        uniform[str(h)] = delta
    audit["worst_uniform_m3"] = max(uniform.values())
    z = np.sin(np.arange(n) * 0.1) * 1.17
    if label == "lag":
        f.past = f.equilibrium(np.zeros(n))
        slow = f.tau.argmax()
        assert f.tau[slow] > DT
        count = 8
        t = f.tau[slow]
        elapsed = count * DT
        initial = f.past.copy()
        end = f.equilibrium(z)
        for _ in range(count):
            f.change(z, f.volume(z))
        direct = end + (initial - end) * (1.0 - f.weight) ** count
        assert np.max(abs(f.past - direct)) < 0.001
        exact = np.exp(-elapsed / t)
        errors = {
            dt: abs((1 + dt / t) ** (-elapsed / dt) - exact)
            for dt in (DT, DT / 2, DT / 4)
        }
        assert errors[DT] > errors[DT / 2] > errors[DT / 4]
        audit.update(
            exponential_errors=errors, iteration_check_m3=max(abs(f.past - direct))
        )
    else:
        f.change(z, f.volume(z))
        audit["adjoint"] = f.operator.dual_error
        report = read("owners.json")["grids"][str(dx)]
        pressure = {}
        passive = f.grid.storage - f.core
        spread = f.operator.transpose(passive)
        for period in PERIODS:
            i = report[period]["main"]
            unit = np.zeros(n)
            unit[i] = 1.0
            coefficients = f.operator.transpose(unit)
            exposure = f.operator.apply(unit)
            assert (
                abs(coefficients.sum() - 1.0) < 1.0e-10 and min(coefficients) > -1.0e-10
            )
            weights = {
                k: {
                    "self": a[i],
                    "other_top": np.argsort(-a)[:8].tolist(),
                    "weights": np.sort(a)[-8:][::-1].tolist(),
                }
                for k, a in (("from_owner", coefficients), ("to_owner", exposure))
            }
            pressure[period] = {
                "cell": int(i),
                "passive_m2": passive[i],
                "spread_m2": spread[i],
                "sources": weights,
            }
        audit["spread_at_mean"] = pressure
    audit["synthetic"] = f.stats
    return audit


def stage():
    identity = frozen("memory")
    source = {label: {str(dx): test(label, dx) for dx in GRIDS} for label in NAMES}
    print("Checked 61 uniform levels, delayed exchange and adjoint", flush=True)
    H.save("memory-checked", {"identity": identity, "tests": source})


def run(label):
    lock = frozen("memory")
    assert label in NAMES
    assert read("memory-checked.json")["identity"] == lock
    for dx in GRIDS:
        for period in PERIODS:
            key = f"{label}-{period}-{dx}"
            assert not Path(key + ".json").exists()
            try:
                f = fields(label, dx)
                _, report = peaks.solve(History(f, DT), key, period, DT)
                assert f.stats["steps"] > 0
                report["volume_model"] = f.stats
            except (AssertionError, RuntimeError, ValueError, FloatingPointError) as e:
                report = {
                    "failure": type(e).__name__,
                    "context": "pressure and storage",
                    "reason": str(e)[:320],
                }
            H.save(key, {"identity": lock, **report})
            mode = report.get("probes", {}).get("scored", {})
            print(
                key,
                report.get("mean_rmse", report.get("reason")),
                mode.get("peak_ms"),
                mode.get("max_reference_froude"),
                flush=True,
            )
    evaluate(label)


if __name__ == "__main__":
    for item in sys.argv[1:]:
        if item == "check":
            stage()
        else:
            run(item)
