"""Grade approach directions against unchanged development controls and station guards."""

import json
import math
import sys
from pathlib import Path
from unittest.mock import patch

import compare216
import numpy as np
from circulation import MODES
from project216 import CASES as TESTS
from replay import DATES

CASES = ("deep_end_100", *TESTS)

ROOT = Path(__file__).resolve().parent
OLDER = ROOT.parents[0] / "delta_franks_channels_20261230" / "results.json"


def approach(case):
    z = case["route"]
    return {
        "toward264_delta_kg": z["delta_kg_by_port"][0],
        "fraction_265": z["favor265_s"] / z["joint_supply_s"],
        "fraction_268": z["favor268_s"] / z["joint_supply_s"],
        "swapped_m3": z["swapped_m3"],
    }


def score(data):
    with patch.object(compare216, "CASES", CASES):
        return compare216.grade(data)


def audit(data, previous):
    out = {}
    for day, item in data.items():
        ledger = item["ledger"]
        control = ledger["original"]
        assert previous[day]["ledger"]["original"] == control
        assert {k: v for k, v in ledger["identity"].items() if k != "route"} == control
        row = out[day] = {}
        row["approaches"] = {key: approach(ledger[key]) for key in CASES}
        for s in item["sites"].values():
            neutral = s["scores"]["identity"]
            assert neutral["error"] == s["scores"]["original"]["error"]
            if s["observations"]["measured"]:
                assert neutral["absolute_change_mg_l"]["maximum"] == 0.0
        assert previous[day]["ledger"]["deep_end_100"] == ledger["deep_end_100"]

        def delta(m, case=item):
            return math.fsum(
                float(x["to117_kg"]) for x in case["flux"][m]["full"]["node"].values()
            )

        row["gross_to117_change_kg"] = {k: delta(k) - delta("original") for k in CASES}
    return out


def versus(data):
    alt = {}
    for d, item in data.items():
        sites = alt[d] = {"sites": {}}
        for name, v in item["sites"].items():
            scores = v["scores"]
            sites["sites"][name] = {
                "scores": {**scores, "original": scores["deep_end_100"]}
            }
    result = score(alt)
    return {"reference": result["original"], **{key: result[key] for key in MODES}}


def compare(runs, obs, oldruns, out):
    older = json.loads(OLDER.read_bytes())
    data = {d: compare216.evaluate_date(d, runs, obs, TESTS) for d in DATES}
    for d, case in data.items():
        ref = compare216.evaluate_date(d, oldruns, obs, ["deep_end_100"])
        for field in ("ledger", "flux"):
            case[field]["deep_end_100"] = ref[field]["deep_end_100"]
        for site, v in case["sites"].items():
            before = ref["sites"][site]
            assert before["observations"] == v["observations"]
            v["scores"]["deep_end_100"] = before["scores"]["deep_end_100"]
    audit_data = audit(data, older)
    metrics = score(data)
    for m, r in metrics.items():
        h = [a["sites"]["HOL"]["scores"][m]["error"]["all"] for a in data.values()]
        e = r["errors"]["all"]
        print(
            "|",
            m,
            "|",
            " | ".join(
                [f"{s['rmse']:.5f}" for s in h]
                + [f"{a[b]:.6f}" for a in (e, r["other_four"]) for b in ("mae", "rmse")]
            ),
            "|",
            r.get("stations_better_both"),
            r.get("stations_worse_both"),
            r.get("passes_errors"),
            r.get("all_errors_pass"),
        )
        if m == "original":
            continue
        print(
            "max",
            max(
                (round(z, 6), k, v)
                for k, g in r["changes_percent"].items()
                for v, z in g.items()
            ),
        )
        a = [day["approaches"][m] for day in audit_data.values()]
        print(
            "265",
            np.round([v["fraction_265"] for v in a], 3),
            "load",
            np.round([v["toward264_delta_kg"] for v in a], 2),
        )
    against = versus(data)
    for m in MODES:
        print(
            "against prior",
            m,
            against[m]["stations_better_both"],
            against[m]["all_errors_pass"],
        )
    for name, content in (
        ("previous", against),
        ("results", data),
        ("summary", metrics),
        ("routing", audit_data),
    ):
        fmt = {"separators": (",", ":")} if name == "results" else {"indent": 2}
        (out / (name + ".json")).write_text(
            json.dumps(content, allow_nan=False, **fmt) + "\n"
        )


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:5]))
