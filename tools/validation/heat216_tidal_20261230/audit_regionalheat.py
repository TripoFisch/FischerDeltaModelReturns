"""Check paired regionalheat evidence without research archives."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import REACH, ROOT, compare, unpack
from phase_check import phases
from records import finish, load
from weather_review import contrast, groups


def inspect(folder):
    raw = load(folder / "regionalheat.json")
    checks = compare(raw, ["regional", "advection", "difference"])
    checks["phases"] = phases(raw)
    maximum = 0
    for day, info in raw["issues"].items():
        orig = REACH["issues"][day]["meta"]
        for mode, r in info["physics"].items():
            assert all(
                r[k] == orig[k]
                for k in ("issue", "water", "extended", "cycle", "weather")
            )
            assert r["quarters"] == (1328 if day == "11-19" else 1336)
            assert abs(r["avg"]) <= r["mae"] + 1e-9 and r["mae"] <= r["extreme"]
            assert 0 <= r["closure"] < 1e-7
            assert len(r["thermal"]) == len(r["trial"]) == 64
            maximum = max(maximum, r["closure"])
            assert r["air_sha"] == load(ROOT / "aircells.json")[day]["prediction"]
    checks["closure"] = maximum
    base, _ = unpack(raw, raw["methods"][5:])
    g = groups(base)
    for group, record in g.items():
        tested = {}
        for mode in raw["methods"][5:]:
            wins = contrast(record["all"], mode, "channel")
            gates = {
                "all": wins["mean"] < 0,
                "launches": wins["dates"] >= 5,
                "omissions": max(wins["site_omission"], wins["date_omission"]) < 0,
                "late": contrast(record["days_8_14"], mode, "channel")["mean"] < 0,
                "daily": contrast(record["changes"], mode, "channel")["mean"] < 0,
            }
            tested[mode] = {
                "channel": wins,
                "tests": gates,
                "pass": all(gates.values()),
            }
        checks[group]["thermal"] = tested
    return checks


if __name__ == "__main__":
    finish("regionalheat", inspect)
