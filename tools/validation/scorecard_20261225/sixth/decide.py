"""Independent evidence checks. The previous baselines remain versioned in the fifth review."""

import json
import math
import sys

from coastal_checks import check
from evaluate import OUT, assess, controls, read

COMPLETE = ("layered", "mapped", "taper", "limited", "kinetic_bed", "area")
FINALIST = None


def run():
    bay = assess("bay", "energy", True)
    assert not assess("bay", "energy")["misses"]
    graded = {m: assess("nl", m) for m in COMPLETE}
    if FINALIST:
        assert not graded[FINALIST]["misses"]
        graded[FINALIST] = assess("nl", FINALIST, True)
    else:
        assert all(row["misses"] for row in graded.values())
    # Show the development-only runs separately.
    screened = {}
    for m, periods in [
        ("column", "aug25 jan25 late"),
        ("protected", "aug25 jan25 late"),
        ("bed_profile", "aug25 sep24 jan25"),
        ("midpoints", "aug25 sep24 jan25"),
        ("kinetic", "aug25 extra sep24"),
    ]:
        screened[m] = {}
        for p in periods.split():
            current = read(f"nl_{m}_{p}")
            assert max(current["relative_error"]) < 1.0e-9
            ref = controls("nl", p)[1]
            assert current["start"] == ref["start"] and current["end"] == ref["end"]
            screened[m][p] = [v["rmse"] for v in current["scores"].values()]
    for m in ("bed", "width"):
        a = read(f"bay_{m}_flood")
        assert a["diagnostics"]["exchanges"] == 8640
        screened[m] = [x["rmse"] for x in a["last5"].values()]
    return {
        "rmse_order": ["original", "previous preferred", "candidate"],
        "preferred": {
            "rotterdam": FINALIST
            if FINALIST and graded[FINALIST]["eligible"]
            else "local",
            "benicia": "energy" if bay["eligible"] else "column",
            "sandy": "unchanged",
        },
        "benicia": bay,
        "rotterdam": graded,
        "screened": screened,
        "sandy": check(),
    }


def traces():
    def verify(a, b, score):
        pairs = [
            (x, y) for x, y in zip(a, b, strict=True) if x is not None and y is not None
        ]
        assert len(pairs) == score["n"]
        assert math.isclose(
            math.sqrt(sum((y - x) ** 2 for x, y in pairs) / len(pairs)),
            score["rmse"],
            rel_tol=1.0e-9,
        )

    for region, modes in (("bay", ("column", "energy")), ("nl", ("local", "limited"))):
        base, trial = (read("trace_" + region + "_" + m) for m in modes)
        assert base["first"] == trial["first"] and base["interval"] == trial["interval"]
        p, key = ("flood", "last5") if region == "bay" else ("aug25", "scores")
        ref = controls(region, p)[1][key]
        other = read(f"{region}_{modes[1]}_{p}")[key]
        for name in ("upper", "lower"):
            a = base[name]["observed"]
            assert a == trial[name]["observed"]
            verify(a, base[name]["model"], ref[name])
            verify(a, trial[name]["model"], other[name])
    for site, row in read("trace_wave").items():
        v = read("wave_sandy")[site]["cases"]["sheltered"]
        assert all(
            abs(a + b - c) < 1.0e-10
            for a, b, c in zip(row["grid"], row["setup"], row["model"], strict=True)
        )
        if site == "01407081":
            assert math.isclose(max(row["model"]), v["peak_only"]["model_peak_m"])
            assert row["observed"][row["model"].index(max(row["model"]))] is None


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Assertions required")
    traces()
    result = run()
    if "--save" in sys.argv:
        (OUT / "decisions.json").write_text(
            json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
    else:
        assert result == read("decisions")
    print(result["preferred"])
    print("Benicia", result["benicia"]["misses"])
    for m, row in result["rotterdam"].items():
        print(m, row["misses"])
