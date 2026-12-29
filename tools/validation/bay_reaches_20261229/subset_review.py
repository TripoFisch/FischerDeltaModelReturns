"""Audit deliberately restricted pilots. Score only starts actually simulated."""

import sys, json, os, contextlib
from unittest.mock import patch
import numpy as np
import region_review as r
from execution import execute
from sherman import HERE, SCR, save


def short(label, cases, arms, control):
    group = ["prior", *arms]
    with patch.object(r, "CASES", cases):
        ec = r.observed(arms)
        q = r.discharge(arms, True)
        r.csv_rows(label + "-ec", ec)
        r.csv_rows(label + "-q", q)
        out = {}
        for a in arms:
            row = out[a] = {}
            for k, x in (("salt", ec), ("flow", q)):
                valid = [v for v in x if v["n"] >= 24]
                data = [v for v in valid if v["band"] == "whole"]
                row[k] = r.compare(data, a, control, k == "salt")
                row[k + "_vetoes"] = sum(v[a] > 1.05 * v[control] for v in valid)
                row[k + "_max"] = max(v[a] / v[control] - 1 for v in valid)
            row["dsj"] = [
                [v[control], v[a]]
                for v in ec
                if v["site"].startswith("Dutch Slough") and v["band"] == "whole"
            ]
            row["inventory"] = []
            for c in cases:
                with r.read(c, a) as p, r.read(c, control) as ref:
                    gap = abs(p["y"] - ref["y"])
                row["inventory"].append(dict(case=c, avg=gap.mean(), peak=gap.max()))
            print(
                a,
                row["salt_vetoes"],
                row["flow_vetoes"],
                row["dsj"],
                row["inventory"][0],
            )
        save(label + "-pilot.json", out)
        if len(cases) == 5:
            r.summarize(label, arms, True, control)
    with patch.dict(os.environ, CASES=" ".join(cases)):
        execute(label, arms)
    lagoon = {
        c: {
            a: json.loads((HERE / (c + "-" + a + "-lagoon.json")).read_text())
            for a in arms
            if (HERE / (c + "-" + a + "-lagoon.json")).exists()
        }
        for c in cases
    }
    if any(lagoon.values()):
        save(label + "-lagoon.json", lagoon)


if __name__ == "__main__":
    label, days, control, *arms = sys.argv[1:]
    short(label, days.split(","), arms, control)
