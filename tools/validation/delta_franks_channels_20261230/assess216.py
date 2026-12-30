"""Grade approach directions against unchanged development controls and station guards."""

import json
import math
import sys
from pathlib import Path
from unittest.mock import patch

import compare216
import numpy as np
from replay import DATES
from score216 import approach
from wet216 import CASES as TESTS

CASES = ("hydraulic", *TESTS)

ROOT = Path(__file__).resolve().parent
OLDER = ROOT.parents[0] / "delta_franks_momentum_20261230" / "results.json"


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
        assert previous[day]["ledger"]["hydraulic"] == ledger["hydraulic"]
        for key in TESTS:
            prior = ledger[key]["route"].get("identical_to")
            if prior:
                assert ledger[key]["channel_hash"] == ledger[prior]["channel_hash"]
                assert (
                    ledger[key]["route"]["alignment"]
                    == ledger[prior]["route"]["alignment"]
                )

        def delta(m, case=item):
            return math.fsum(
                float(x["to117_kg"]) for x in case["flux"][m]["full"]["node"].values()
            )

        row["gross_to117_change_kg"] = {k: delta(k) - delta("original") for k in CASES}
    return out


def compare(runs, obs, oldruns, out):
    older = json.loads(OLDER.read_bytes())
    data = {d: compare216.evaluate_date(d, runs, obs, TESTS) for d in DATES}
    for d, case in data.items():
        ref = compare216.evaluate_date(d, oldruns, obs, ["hydraulic"])
        for field in ("ledger", "flux"):
            case[field]["hydraulic"] = ref[field]["hydraulic"]
        for site, v in case["sites"].items():
            before = ref["sites"][site]
            assert before["observations"] == v["observations"]
            v["scores"]["hydraulic"] = before["scores"]["hydraulic"]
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
        if m not in ("original", "hydraulic", "identity"):
            print(
                "same", next(iter(data.values()))["ledger"][m]["route"]["identical_to"]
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
            "angles",
            np.round(a[0]["turn_deg_to264"], 1),
            "max speed",
            np.round(np.max([v["max_speed_m_s"] for v in a], axis=0), 3),
            "265",
            np.round([v["fraction_265"] for v in a], 3),
            "load",
            np.round([v["local_kg_to264"] for v in a], 2),
        )
    for name, content in (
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
