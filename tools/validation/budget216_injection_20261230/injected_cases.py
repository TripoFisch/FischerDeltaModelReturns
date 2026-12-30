"""In-memory disturbance sensitivity on the frozen admission panels."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from challenge_point import (
    OPPORTUNITIES,
    PERTURB,
    SCREENS,
    changed,
    clean_check,
    scheduled,
)
from frontier import panels
from phase_projection import group
from receipts import save
from warning_clock import LATENCIES, RULES, choose, merge

REF = Path(__file__).resolve().parents[1] / "budget216_flags_20261230" / "results.json"


def assess(p, d):
    natural = clean_check(d)
    ids = scheduled(p, d.front)
    clean = d.value[ids]
    eligible = {**d.eligible, "relative": d.eligible["motion"]}
    ordinary = {
        k: {"eligible": int(eligible[k].sum()), "warnings": int(natural[k].sum())}
        for k in SCREENS
    }
    out = {
        "planned": len(OPPORTUNITIES),
        "available": len(ids),
        "negative": int(np.sum(clean < 0)),
        "zero": int(np.sum(clean == 0)),
        "ordinary": ordinary,
        "injection": {},
    }
    for case, multiplier in PERTURB.items():
        current = multiplier * d.value
        flags = changed(d, current)
        delta = abs(current[ids] - clean)
        row = {}
        for subset, use in (("nonzero", delta > 0), ("five", delta >= 5.0)):
            result = {"n": int(use.sum())}
            for k in SCREENS:
                fired = flags[k][ids] & use
                result[k] = {
                    "eligible": int(np.sum(eligible[k][ids] & use)),
                    "caught": int(fired.sum()),
                    "new": int(np.sum(fired & ~natural[k][ids])),
                    "already": int(np.sum(use & natural[k][ids])),
                }
            row[subset] = result
        out["injection"][case] = row
    return out


def grade(rules):
    answer = {}
    for k in SCREENS:
        by = {}
        for c, item in rules.items():
            tested = {}
            for g, r in item["group"].items():
                result = {}
                for criterion in ("tenfold", "zero"):
                    d = r["injection"][criterion]["five"]
                    result[criterion] = {
                        "n": d["n"],
                        "rate": d[k]["caught"] / d["n"] if d["n"] else None,
                    }
                tested[g] = result
            rates = [
                v["rate"]
                for z in tested.values()
                for v in z.values()
                if v["rate"] is not None
            ]
            good = []
            busy = []
            for s, r in item["site"].items():
                if s != "11303500":
                    row = [r["injection"][m]["five"] for m in ("tenfold", "zero")]
                    if all(d["n"] and d[k]["caught"] >= 0.8 * d["n"] for d in row):
                        good.append(s)
                a = r["ordinary"][k]
                if a["eligible"] >= 100 and a["warnings"] >= 0.01 * a["eligible"]:
                    busy.append(s)
            by[c] = {
                "groups": tested,
                "above_80": len(good),
                "burden": busy,
                "screen_pass": bool(rates)
                and min(rates) >= 0.9
                and len(good) >= 3
                and not busy,
            }
        answer[k] = {"clock": by, "pass": all(v["screen_pass"] for v in by.values())}
    return answer


def study(path):
    reference = json.loads(REF.read_bytes())["clocks"]
    bank = list(panels(path))
    out = {}
    for name, delay in LATENCIES.items():
        by = {}
        families = {}
        for p in bank:
            copy = p.x.copy()
            d = choose(p, delay)
            row = assess(p, d)
            if not np.array_equal(p.x, copy, equal_nan=True):
                raise ValueError("Measurement changed")
            by.setdefault(p.site, []).append(row)
            families.setdefault(group(p), []).append(row)
        sites = {s: merge(v) for s, v in by.items()}
        for u, q in sites.items():
            for k in RULES:
                src = reference[name]["stations"][u]["flags"][k]
                if q["ordinary"][k] != {
                    "eligible": src["eligible"],
                    "warnings": src["raised"],
                }:
                    raise ValueError("Existing warnings changed")
        out[name] = {
            "site": sites,
            "group": {g: merge(v) for g, v in families.items()},
            "all": merge(list(sites.values())),
        }
    return {"clocks": out, "gates": grade(out)}


if __name__ == "__main__":
    result = study(sys.argv[1])
    save(result, sys.argv[2])
    for c, z in result["clocks"].items():
        r = z["all"]
        print(c, r["planned"], r["available"], r["zero"], r["ordinary"])
        for k, y in r["injection"].items():
            print(
                k,
                [
                    (t["n"], [t[w]["caught"] for w in SCREENS])
                    for t in (y["nonzero"], y["five"])
                ],
            )
        for k, row in result["gates"].items():
            g = row["clock"][c]
            print(
                k,
                row["pass"],
                g["above_80"],
                g["burden"],
                [
                    (
                        family,
                        [
                            (v["n"], None if v["rate"] is None else round(v["rate"], 3))
                            for v in rate.values()
                        ],
                    )
                    for family, rate in g["groups"].items()
                ],
            )
