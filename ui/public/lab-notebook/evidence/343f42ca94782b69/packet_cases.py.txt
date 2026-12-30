"""How the first packet changes coverage of a one-reading warning."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from challenge_point import scheduled
from frontier import STEP, panels, sequence
from phase_projection import group
from receipts import save
from river_review import SLOTS, ReviewStream
from warning_clock import merge

MINUTES = (15, 60, 180)
FACTORS = {"tenfold": 10.0, "zero": 0.0}
REF = (
    Path(__file__).resolve().parents[1]
    / "budget216_innovation_20261230"
    / "results.json"
)


def packet(stamp, minutes):
    duration = minutes * 60
    return ((stamp + STEP + duration - 1) // duration) * duration


def report(p, index, end, when, factor=1.0, length=0):
    a = np.arange(max(0, end - SLOTS + 1), end + 1)
    support = a[np.isfinite(p.x[a])]
    batch = [
        (
            int(p.stamp(i)),
            float(p.x[i]) * (factor if index <= i < index + length else 1.0),
        )
        for i in support
    ]
    out = ReviewStream().accept(int(when), batch)
    if out.measured_at != p.stamp(end):
        raise ArithmeticError("Latest record")
    return out


def first_packet(p, idx, minutes):
    t = int(p.stamp(idx))
    when = packet(t, minutes)
    if when > p.end:
        return {"events": 1, "skipped": 1}
    stop = (when - STEP - p.base) // STEP
    latest = int(idx + np.flatnonzero(np.isfinite(p.x[idx : stop + 1]))[-1])
    if packet(int(p.stamp(latest)), minutes) != when:
        raise ArithmeticError("Outside receipt")
    reviewed = report(p, idx, idx, when)
    normal = report(p, idx, latest, when)
    now = normal.status == "review"
    was = reviewed.status == "review"
    row = {
        "events": 1,
        "available": 1,
        "latest": int(idx == latest),
        "delay_seconds": when - t,
        "latest_age_seconds": normal.age_seconds,
        "natural": int(now),
        "initial_natural": int(was),
    }
    for label, scale in FACTORS.items():
        eligible = abs((scale - 1) * p.x[idx]) >= 5.0
        alert = reviewed.check(scale * p.x[idx])
        item = {
            "n": int(eligible),
            "audit": int(eligible and alert),
            "audit_new": int(eligible and alert and not was),
        }
        for name, width in (("single", 1), ("sustained", 12)):
            altered = report(p, idx, latest, when, scale, width)
            visible = (
                latest < idx + width and abs(altered.reading - normal.reading) >= 5.0
            )
            on = altered.status == "review"
            item[name] = {
                "distinct": int(eligible and visible),
                "review": int(eligible and on),
                "detected": int(eligible and visible and on and not now),
                "older_warning": int(eligible and not visible and on and not now),
            }
        row[label] = item
    return row


def study(path):
    ref = json.loads(REF.read_bytes())["clock"]["uniform_15m"]
    cases = {str(h): defaultdict(list) for h in MINUTES}
    for p in panels(path):
        z = sequence(p, STEP)
        for j in scheduled(p, z):
            for h in MINUTES:
                cases[str(h)][group(p)].append(first_packet(p, int(z.index[j]), h))
    result = {}
    for h, by in cases.items():
        family = {k: merge(v) for k, v in by.items()}
        pool = merge(list(family.values()))
        result[h] = {"group": family, "all": pool}
    for k, row in result["15"]["group"].items():
        original = ref["group"][k]
        if row["available"] != original["trials"] or row["latest"] != row["available"]:
            raise ValueError("Schedule")
        for label in FACTORS:
            old = original[label]["five"]
            now = row[label]
            if (
                old["both"] != now["audit"]
                or old["n"] != now["n"]
                or now["audit_new"] != now["single"]["detected"]
            ):
                raise ValueError("Detection changed")
    gates = {}
    for label in FACTORS:
        y = {k: r["all"][label] for k, r in result.items()}
        gates[label] = all(
            v["audit_new"] >= 0.9 * v["n"]
            and (h == "15" or v["audit_new"] - v["single"]["detected"] >= 0.1 * v["n"])
            for h, v in y.items()
        )
    return {"clocks": result, "checks": gates}


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print(obj["checks"])
    for h, z in obj["clocks"].items():
        print(h, z["all"])
