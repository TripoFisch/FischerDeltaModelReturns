"""Check the 21 leave-one-cell-out reruns against the original inputs and atmosphere."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assess import summarize
from point_stats import close, load

MODES = ("omit_west", "omit_south", "omit_north")
ROOT = Path(__file__).parent


def inspect(folder):
    raw = load(folder / "changeregion.json")
    stats = summarize(folder, "changeregion", MODES)
    control = load(ROOT / "changeforcing.json")
    weather = load(ROOT / "changecells.json")
    assert (
        len(raw["issues"]) == 7
        and raw["issues"].keys() == control["issues"].keys() == weather.keys()
    )
    closure = 0.0
    for day, result in raw["issues"].items():
        ref = control["issues"][day]
        assert result["sites"].keys() == ref["sites"].keys()
        assert result["receipt"] == ref["receipt"] and result["issue"] == ref["issue"]
        assert result["physics"].keys() == set(MODES) | {"regional", "difference"}
        for m, r in result["physics"].items():
            if m not in MODES:
                assert r == ref["physics"][m]
                continue
            baseline = ref["physics"]["serial_mean"]
            assert all(
                r[k] == baseline[k]
                for k in ("issue", "cycle", "water", "extended", "weather", "quarters")
            )
            assert r["quarters"] == (1328 if day == "11-19" else 1336)
            assert r["air_sha"] == weather[day]["prediction"]
            assert (
                len(bytes.fromhex(r["thermal"])) == len(bytes.fromhex(r["trial"])) == 32
            )
            assert abs(r["avg"]) <= r["mae"] + 1e-10 and r["mae"] <= r["extreme"]
            assert 0 <= r["closure"] < 1e-7
            closure = max(closure, r["closure"])
    stats["maximum_heat_residual"] = closure
    stats["solver_trials"] = 3 * len(raw["issues"])
    return stats


if __name__ == "__main__":
    close("changeregion", inspect)
