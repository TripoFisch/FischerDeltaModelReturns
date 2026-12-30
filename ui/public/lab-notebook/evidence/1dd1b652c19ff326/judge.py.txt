"""Exact paired comparisons with the previous weather controls, before any promotion."""

import json
from pathlib import Path
import sys
from statistics import mean
from unittest.mock import patch

import pairing
from sky import CONTROL, CLOUD
from trace_heat import KEYS

ARMS = {"cloud": CLOUD, "direct": ("L", "solar", "flat", "sky")}


def checks(out, mode, reference):
    gains = {k: r[reference] - r[mode] for k, r in out["lead"]["all"]["starts"].items()}
    wins = sum(g > 0 for g in gains.values())
    dates = (
        {a: mean(v for k, v in gains.items() if k != a) for a in gains}
        if len(gains) > 1
        else {}
    )
    ratios = {s: r[mode] / r[reference] for s, r in out["stations"].items()}
    periods = {
        k: r["equal"][mode] / r["equal"][reference] for k, r in out["lead"].items()
    }
    sep = out["issues"].get("09-18")
    hazard = None
    if sep:
        v = sep["metrics"]["all"]["RVB"]
        hazard = v[mode]["rmse"] / v[reference]["rmse"]
    full = set(gains) == set(KEYS)
    passed = (
        full
        and wins >= 5
        and mean(gains.values()) > 0
        and min(dates.values()) > 0
        and max(max(ratios.values()), max(periods.values()), hazard) <= 1.05
    )
    return dict(
        wins=wins,
        gain=mean(gains.values()),
        omissions=dates,
        site=ratios,
        lead=periods,
        september_rvb=hazard,
        passed=passed,
    )


def verify(kind, folder, db, keys):
    assert keys and len(set(keys)) == len(keys) and set(keys) <= set(KEYS)
    modes = ("base", *ARMS[kind])
    with (
        patch.object(pairing, "MODES", modes),
        patch.object(pairing, "WINDOWS", tuple(keys)),
    ):
        result = pairing.summary(folder, db)
    controls = json.loads(CONTROL.read_bytes())["issues"]
    budgets = []
    for key, row in result["issues"].items():
        base = controls[key]
        for field in ("water", "issue", "cycle", "supported_h", "driver_sha256"):
            assert base["meta"][field] == row["meta"][field]
        for label, v in row["metrics"].items():
            old = base["metrics"][label]
            assert set(v) == set(old)
            for s, values in v.items():
                for method in ("base", "L", "hold"):
                    assert values.get(method) == old[s].get(method)
        for arm in ARMS[kind]:
            budgets.append(row["meta"]["ledger"][arm]["budget"]["relative_error"])
    assert max(budgets) < 1.0e-7
    result["max_residual"] = max(budgets)
    result["checks"] = {
        m: {z: checks(result, m, z) for z in ("base", "L")} for m in modes[2:]
    }
    return result


if __name__ == "__main__":
    kind, folder, db = sys.argv[1:4]
    print(
        json.dumps(
            verify(kind, Path(folder), Path(db), sys.argv[4:] or KEYS),
            indent=2,
            allow_nan=False,
        )
    )
