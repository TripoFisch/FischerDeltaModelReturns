"""Compare a fresh offline replay with frozen reports and independent balances."""

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = ["hydrology", "paired", "fractions", "tilt", "censor", "masks"]


def read(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def check(scratch):
    assert scratch.resolve() != HERE
    for name in NAMES:
        fn = name + ".json"
        assert (HERE / fn).read_bytes() == (scratch / fn).read_bytes()
    water = read("hydrology")
    stats = read("paired")
    assert water["checks"]["solves"] == 1536
    assert len(water["cases"]) == len(stats) == 128
    masses, stages, misses = [], [], []
    for k, case in water["cases"].items():
        for i, r in enumerate(case["records"]):
            out = (
                r["initial_surface_m3"]
                + r["initial_soil_m3"]
                - r["surface_m3"]
                - r["soil_m3"]
            )
            masses.append(abs(out - r["removed_m3"]))
            assert (
                r["withdrawal_m3s"] * water["support"][i]["lead"] + 1e-4 >= out >= -1e-4
            )
            if k.endswith("_0.75"):
                control = water["cases"][k.rsplit("_", 1)[0] + "_3"]["records"][i]
                stages.append(abs(r["head_m"] - control["head_m"]))
                misses.append(abs(r["wrong"] - control["wrong"]))
    assert max(masses) < 1e-4 and len(stages) == 648
    assert not any(r["strict_pass"] for r in stats.values())
    fraction = read("fractions")
    for key in [
        "fixed_fraction",
        "estimated_fraction",
        "fixed_complete",
        "estimated_complete",
    ]:
        assert not all(fraction["summary"][key]["passes"])
    single = read("tilt")
    multi = read("censor")
    assert len(multi["known"]) == 3
    angles = []
    for model in (single, *multi["tests"].values()):
        assert not any(all(q) for q in model["passes"].values())
        for row in model["rows"]:
            for mode in ["fixed", "estimated"]:
                cases = row["cases"]
                assert (
                    len(
                        {
                            cases[k][mode]["remaining_m3"]
                            for k in ["retained", "decayed", "levelled", "reversed"]
                        }
                    )
                    == 1
                )
                angles.extend(c[mode]["volume_error_m3"] for c in cases.values())
    assert max(angles) < 1e-4 and len(angles) == 360
    swaps = read("masks")
    assert len(swaps["rows"]) == 8
    for test in swaps["tests"].values():
        assert test["wins"] < test["n"] == 16
    sources = sorted(
        p for p in HERE.iterdir() if p.suffix in {".py", ".md"} or p.stem in NAMES
    )
    return {
        "reports": NAMES,
        "hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
        "balances": len(masses),
        "max_balance_m3": max(masses),
        "tilt_checks": len(angles),
        "max_tilt_error_m3": max(angles),
        "step_pairs": len(stages),
        "step_max_m": max(stages),
        "step_max_cell_difference": max(misses),
        "changed_cell_counts": sum(int(t > 0) for t in misses),
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    result = check(Path(sys.argv[1]))
    if len(sys.argv) == 3 and sys.argv[2] == "--receipt":
        with (HERE / "verified.json").open("x") as stream:
            stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    assert result == read("verified")
    print({k: v for k, v in result.items() if k != "hashes"})
