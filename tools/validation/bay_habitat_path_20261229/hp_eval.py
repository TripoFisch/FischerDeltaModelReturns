"""Choose on 2024 and use exactly the same issuance and support on 2026."""

from __future__ import annotations

import sys

import numpy as np

import hp_measures as measures
import hp_risk as risk
from hp_models import NEW, SETS, agency, point, residuals
from hp_sources import SITES, read, save, source


def ranking(s, h, u):
    a = {
        k: [s["paired"][k]["all"]["rmse"], h["paired"][k]["hourly"]["rmse"]]
        for k in NEW
    }
    b = {k: u[k]["level"]["all"]["all"]["score"] for k in SETS if k != "intact"}
    return {
        "heat": min(a, key=lambda k: (a[k], k)),
        "range": min(b, key=lambda k: (b[k], k)),
        "heat_scores": a,
        "range_scores": b,
    }


def alarm(candidate, ref):
    if not candidate or not ref or not ref["observed"]:
        return None
    assert candidate["n"] == ref["n"]
    return (
        candidate["miss"] <= ref["miss"]
        and candidate["false"] <= ref["false"]
        and candidate["brier"] <= ref["brier"]
    )


def gates(s, h, joint, u):
    heat = {}
    for k in NEW:
        mask = {}
        for lead in ("all", "day14"):
            a = s["all"][k][lead]
            b = s["all"]["branch"][lead]
            mask[lead] = all(a[n] < b[n] for n in ("rmse", "mae"))
            mask["losses_" + lead] = [
                site
                for site in SITES
                if s[site][k][lead]["rmse"] > 1.05 * s[site]["branch"][lead]["rmse"]
            ]
        mask["warm"] = alarm(
            s["all"][k]["crossings"]["warm"]["daily"],
            s["all"]["branch"]["crossings"]["warm"]["daily"],
        )
        mask["six"] = alarm(
            h["all"][k]["warm"]["six"], h["all"]["branch"]["warm"]["six"]
        )
        for site, screen in (("GRL25", "warm"), ("BND25", "cold")):
            for level in ("low", "high"):
                a = joint[site][k][level]
                b = joint[site]["branch"][level]
                mask[site + "_" + level] = alarm(a[screen]["daily"], b[screen]["daily"])
        heat[k] = mask
    band = {}
    for k in SETS:
        if k == "intact":
            continue
        box = {}
        for label in ("all", "day14"):
            a = u[k]["level"]["all"][label]
            b = u["intact"]["level"]["all"][label]
            box[label] = {
                "score": a["score"] <= b["score"],
                "crps": a["crps"] <= b["crps"],
                "coverage": abs(a["coverage"] - 0.8) <= abs(b["coverage"] - 0.8),
            }
        for site in SITES:
            a = u[k]["prob"][site]["warm"]["daily"]
            b = u["intact"]["prob"][site]["warm"]["daily"]
            box[site] = alarm(a, b)
        band[k] = box
    return {"point": heat, "range": band}


def assess(y):
    fit, _, past, log = source(2023)
    lib = residuals(fit, past)
    f, raw, z, audit = source(y)
    dates = np.asarray(audit["issues"])
    assert max(log["issues"]) + 14 * 86400 < min(dates)
    p, h = point(f)
    # The target dictionary is absent from every forecast argument.
    issued = agency(f, raw)
    score, valid = measures.scores(z, p)
    hourly = measures.cycles(z, h, valid)
    combined = measures.coupled(f, z, p, valid)
    store = measures.issued(issued, z)
    ranges = risk.scores(lib, f, z, valid)
    sensors = risk.sensors(f, z, valid, dates)
    gate = gates(score, hourly, combined, ranges)
    tag = "-" + str(y)
    audit.update(
        {
            "prior": log,
            "trajectories": {k: len(q[0]) for k, q in zip(SITES, lib, strict=True)},
        }
    )
    for name, item in (
        ("support", audit),
        ("temperature", score),
        ("hourly", hourly),
        ("joint", combined),
        ("issued", store),
        ("bounds", ranges),
        ("sensors", sensors),
        ("gate", gate),
    ):
        save(name + tag, item)
    if y == 2024:
        save("selection", ranking(score, hourly, ranges))
    choice = read("selection")
    print(
        y,
        choice["heat"],
        choice["range"],
        score["paired"][choice["heat"]]["all"],
        gate["point"][choice["heat"]],
    )


if __name__ == "__main__":
    from hp_lock import check, selected

    year = int(sys.argv[1])
    assert year in (2024, 2026)
    if year == 2024:
        check()
    else:
        selected()
    assess(year)
