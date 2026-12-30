"""Check pool coverage, exposure and gross opening exchanges from public totals."""

import json
import math
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def inspect(folder):
    data = json.loads((folder / "ponds.json").read_bytes())
    previous = json.loads(
        (ROOT.parent / "heat216_optics_20261230/reflection-levels.json").read_bytes()
    )
    names = data["curves"]
    assert len(names) == 10
    assert data["issues"].keys() == previous["issues"].keys()
    for q in names.values():
        assert (
            q["max_relative"] < 1.0e-6
            and q["area_range_m2"][0] >= 1.0
            and q["edge_volume_m3"] > 0
        )
    for day, r in data["issues"].items():
        old = previous["issues"][day]["meta"]
        assert old["water"] == r["water"] and old["issue"] == r["issue"]
        assert r["table"] == data["digest"] and set(names) == set(r["pools"])
        held = sum(v["wet_m2"] for v in r["pools"].values())
        assert math.isclose(r["open_m2"], held)
        assert math.isclose(r["share"], held / (held + r["channel_m2"]))
        assert math.isclose(
            r["release_m3"], sum(v["release_m3"] for v in r["pools"].values())
        )
        for name, v in r["pools"].items():
            assert v["release_m3"] >= 0.0 and v["intake_m3"] >= 0.0
            assert 0 <= v["wet_m2"] <= names[name]["area_range_m2"][1]
            if not v["release_m3"]:
                assert v["turnover_h"] is None
            else:
                assert math.isclose(
                    v["turnover_h"],
                    v["hold_m3"] * r["steps"] * 300 / (v["release_m3"] * 3600),
                )
    cases = list(data["issues"].values())

    def total(name):
        return sum(r["pools"][name]["release_m3"] for r in cases)

    return {
        "network_minimum": min(r["share"] for r in cases),
        "network_maximum": max(r["share"] for r in cases),
        "withdrawn_from_table": sum(
            v["unsupported"] for a in cases for v in a["pools"].values()
        ),
        "dry": sum(v["dry"] for a in cases for v in a["pools"].values()),
        "releases": {
            k: {
                "total_m3": total(k),
                "mean_wet_m2": mean(r["pools"][k]["wet_m2"] for r in cases),
            }
            for k in sorted(names, key=total, reverse=True)
        },
        "proceed": all(
            r["share"] >= 0.01
            and r["release_m3"] > 0.0
            and not sum(v["unsupported"] for v in r["pools"].values())
            for r in cases
        ),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = inspect(ROOT)
    assert result == json.loads((ROOT / "ponds-checks.json").read_bytes())
    print(result["proceed"], list(result["releases"]))
