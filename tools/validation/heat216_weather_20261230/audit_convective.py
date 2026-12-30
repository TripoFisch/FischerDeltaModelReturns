"""Validate reconstructed flux fractions and station comparisons."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_pointbias import assess
from weather_review import finish


def inspect(folder):
    raw, res = assess(folder, "convective", ("cool", "warm", "day", "fraction"))
    checks = {}
    for d, row in raw["issues"].items():
        evidence = row["meta"]["forcing"]
        assert len(evidence["digest"]) == 64 and evidence["error"] < 1e-11
        stats = evidence["summary"]
        assert set(row["scores"]) <= stats.keys()
        assert all(0 <= z <= 1 for a in stats.values() for z in a[1:])
        checks[d] = {
            "fractional_exposure": [
                min(r[3] for r in stats.values()),
                max(r[3] for r in stats.values()),
            ],
            "net_flux": [
                min(r[0] for r in stats.values()),
                max(r[0] for r in stats.values()),
            ],
        }
    res["flux"] = checks
    return res


if __name__ == "__main__":
    finish("convective", inspect)
