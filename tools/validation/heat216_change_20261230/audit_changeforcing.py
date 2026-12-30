"""Check forcing support, heat balance, archived air and every paired station."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assess import summarize
from point_stats import OLD, REACH, close, load

MODES = ("serial_mean", "base_mean", "serial", "serial_pair")


def inspect(folder):
    result = summarize(folder, "changeforcing", MODES)
    raw = load(folder / "changeforcing.json")
    old = load(OLD / "regionalheat.json")
    sky = load(Path(__file__).with_name("changeaccum.json"))
    largest = 0.0
    for day, row in raw["issues"].items():
        prior = REACH["issues"][day]["meta"]
        assert set(row["physics"]) == set(MODES[:3]) | {"regional", "difference"}
        for name, r in row["physics"].items():
            if name in ("regional", "difference"):
                assert r == old["issues"][day]["physics"][name]
                continue
            assert all(
                r[k] == prior[k]
                for k in ("issue", "cycle", "water", "extended", "weather")
            )
            assert r["quarters"] == (1328 if day == "11-19" else 1336)
            assert r["air_sha"] == sky[day]["prediction"]
            assert (
                len(bytes.fromhex(r["thermal"])) == len(bytes.fromhex(r["trial"])) == 32
            )
            assert abs(r["avg"]) <= r["mae"] + 1e-10 and r["mae"] <= r["extreme"]
            assert 0 <= r["closure"] < 1e-7
            largest = max(largest, r["closure"])
    result["maximum_heat_residual"] = largest
    result["solver_trials"] = len(raw["issues"]) * 3
    return result


if __name__ == "__main__":
    close("changeforcing", inspect)
