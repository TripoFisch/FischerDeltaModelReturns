"""Re-use unchanged five-gauge guards. Summarize directions and earlier pool settlement."""

import json
import math
import sys
from pathlib import Path
from unittest.mock import patch

import compare216
import numpy as np
from momentum216 import CASES
from replay import DATES

ROOT = Path(__file__).resolve().parent
OLDER = ROOT.parents[0] / "delta_franks_routes_20261230" / "results.json"


def score(data):
    with patch.object(compare216, "CASES", CASES):
        return compare216.grade(data)


def approach(value):
    row = value["route"]
    aa = np.array(row["alignment"])
    together = row["joint_supply_s"]
    assert together > 0
    return {
        "mean_hydraulic_m2": row["hydraulic_mean_m2"],
        "max_speed_m_s": row["max_speed_m_s"],
        "turn_deg_to264": [float(np.rad2deg(np.arccos(aa[i, 0]))) for i in (1, 2)],
        "hours_together": together / 3600.0,
        "fraction_265": row["favor265_s"] / together,
        "fraction_268": row["favor268_s"] / together,
        "local_kg_to264": row["delta_kg_by_port"][0],
        "max_stock_share": row["max_stock_share"],
        "max_balance_g": row["max_balance_g"],
    }


def audit(data, previous):
    out = {}
    for day, item in data.items():
        ledger = item["ledger"]
        control = ledger["original"]
        assert previous[day]["ledger"]["original"] == control
        assert {k: v for k, v in ledger["identity"].items() if k != "route"} == control
        row = out[day] = {}
        row["approaches"] = {key: approach(ledger[key]) for key in CASES}
        for site, s in item["sites"].items():
            neutral = s["scores"]["identity"]
            assert neutral["error"] == s["scores"]["original"]["error"]
            if s["observations"]["measured"]:
                assert neutral["absolute_change_mg_l"]["maximum"] == 0.0
        row["pool_clock_change"] = {}
        for site, s in item["sites"].items():
            if not s["observations"]["measured"]:
                continue
            prior = previous[day]["sites"][site]["scores"]["long"]["error"]["all"]
            current = s["scores"]["long"]["error"]["all"]
            assert prior["n"] == current["n"]
            row["pool_clock_change"][site] = {
                k: current[k] - prior[k] for k in ("mae", "rmse")
            }

        def delta(m, item=item):
            return math.fsum(
                float(x["to117_kg"]) for x in item["flux"][m]["full"]["node"].values()
            )

        row["gross_to117_change_kg"] = {k: delta(k) - delta("original") for k in CASES}
    return out


def compare(runs, obs, out):
    older = json.loads(OLDER.read_bytes())
    data = {d: compare216.evaluate_date(d, runs, obs, CASES) for d in DATES}
    audit_data = audit(data, older)
    metrics = score(data)
    for m, r in metrics.items():
        h = [a["sites"]["HOL"]["scores"][m]["error"]["all"] for a in data.values()]
        e = r["errors"]["all"]
        print(
            m,
            "HOL",
            *[round(s["rmse"], 6) for s in h],
            "M,R",
            *[round(a[b], 7) for a in (e, r["other_four"]) for b in ("mae", "rmse")],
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
    compare(*map(Path, sys.argv[1:4]))
