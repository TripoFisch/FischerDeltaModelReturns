"""Compare new routes with the original and both earlier directions on identical clocks."""

import json
import sys
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import assess_loop
from stage_ports import DATES, MODES, TESTS
from strip_sections import PRIOR


@contextmanager
def parameters():
    with (
        patch.object(assess_loop, "TESTS", TESTS),
        patch.object(assess_loop, "MODES", MODES),
        patch.object(assess_loop, "CASES", ("deep_end_100", *TESTS)),
    ):
        yield


def against_loop(data):
    """Reuse the previous forced loop as an extra reference, matching all supports first."""
    old = json.loads((PRIOR / "results.json").read_bytes())
    pair = {}
    for d, item in data.items():
        assert old[d]["ledger"]["original"] == item["ledger"]["original"]
        row = pair[d] = {"sites": {}}
        for site, test in item["sites"].items():
            prior = old[d]["sites"][site]
            assert prior["observations"] == test["observations"]
            assert prior["scores"]["original"] == test["scores"]["original"]
            row["sites"][site] = {
                "scores": {**test["scores"], "deep_end_100": prior["scores"]["inertia"]}
            }
    return assess_loop.versus(pair)


def report(runs, obs, oldruns, out):
    with parameters():
        assess_loop.compare(runs, obs, oldruns, out)
        data = json.loads((out / "results.json").read_bytes())
        scores = against_loop(data)
    water = {d: json.loads((runs / (d + "-water.json")).read_bytes()) for d in DATES}
    for key, record in (("forced", scores), ("water", water)):
        (out / (key + ".json")).write_text(
            json.dumps(record, indent=2, allow_nan=False) + "\n"
        )
    print("against previous loop", [(m, scores[m]["all_errors_pass"]) for m in MODES])
    print(
        "sediment residual",
        max(
            v["closure"]["relative_error"]
            for d in data.values()
            for v in d["ledger"].values()
        ),
    )
    print(
        "tag residual",
        max(v["tracer"]["relative_error"] for d in water.values() for v in d.values()),
    )
    print(
        "water residual",
        max(v["water_residual_m3_s"] for d in water.values() for v in d.values()),
    )
    for d, values in water.items():
        for m in ("wide", "pool", "strips"):
            r = values[m]
            print(
                d,
                m,
                "self",
                round(r["toward264"][0] * 100, 2),
                "BC",
                round(r["BC_gross_m3"] / 1.0e6, 3),
                "DA volume",
                round(r["ports"]["268"]["new_gross_m3"] / 1e6, 3),
                round(r["ports"]["268"]["prior_gross_m3"] / 1e6, 3),
            )


if __name__ == "__main__":
    report(*map(Path, sys.argv[1:5]))
