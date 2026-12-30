"""Check every hour by fixed local clock and confirm prior aggregate support."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_yearpulse import same
from records import finish


def inspect(folder):
    raw, scores = same(folder, "yearcycle")
    checks = {}
    for group, r in scores.items():
        records = raw["records"][group]
        parts = raw["evidence"]["parts"][group]
        h = sum(row["hours"] for row in parts.values())
        assert h == records["all"]["hours"]
        for k in ("hold", "short", "direct", "daily", "lunar", "both"):
            v = sum(row["hours"] * row[k] ** 2 for row in parts.values()) / h
            assert abs(v**0.5 - r["scores"]["all"]["hourly"][k]) < 1e-10
        tests = {}
        index = raw["methods"].index("direct")
        for k in r["methods"]:
            n = raw["methods"].index(k)
            win = sum(
                row["hourly"][n] < row["hourly"][index]
                for s, row in records.items()
                if s.startswith("site_")
            )
            flags = {
                b: r["scores"][b]["hourly"][k]
                < min(r["scores"][b]["hourly"][name] for name in ("direct", "hold"))
                for b in ("all", "week2", "day14")
            }
            flags.update(
                {
                    a: row[k] < min(row["direct"], row["hold"])
                    for a, row in parts.items()
                }
            )
            flags["stations"] = win >= 4
            tests[k] = {
                "hourly_wins": win,
                "checks": flags,
                "passes": all(flags.values()),
            }
        checks[group] = {
            "hourly": r["scores"]["all"]["hourly"],
            "mean_day": r["scores"]["all"]["rmse"],
            "parts": parts,
            "tests": tests,
        }
    return checks


if __name__ == "__main__":
    finish("yearcycle", inspect)
