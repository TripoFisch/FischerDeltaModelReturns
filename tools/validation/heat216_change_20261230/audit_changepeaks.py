"""Verify eligibility and peak dates, then compare group averages using matched stations."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from point_stats import (
    CLUSTERS,
    ROOT,
    close,
    contrast,
    difference,
    group_stats,
    load,
    read,
)

METHODS = ("hold", "physical", "pair", "serial_mean", "water")
SCORES = ("coincident", "magnitude", "sign", "timing", "within")


def verify(folder):
    raw = read(folder, "changepeaks")
    reference = load(ROOT / "changeforcing.json")
    for d, a in raw["issues"].items():
        for site, row in a["sites"].items():
            fixed = row["0"]["event"]
            for h, pack in row.items():
                records = reference["issues"][d]["sites"][site][h]
                for b, v in pack["reference"].items():
                    target = records[b]
                    assert v[0] == target[0] and len(v) == 5
                    assert all(
                        abs(v[j] - target[k]) < 1e-8
                        for j, k in enumerate((4, 6, 7, 8), 1)
                    )
                e = pack["event"]
                assert (e is None) == (fixed is None)
                if not e:
                    continue
                assert all(
                    e[f] == fixed[f]
                    for f in ("support", "observed_day", "type", "largest")
                )
                occupied = {r[0] for r in e["support"]}
                assert 7 <= len(occupied) == len(e["support"]) <= 13
                assert all(
                    2 <= d0 <= 14 and 18 <= nh <= 24 and nh <= n <= 4 * nh
                    for d0, nh, n in e["support"]
                )
                assert sum(v[2] for v in e["support"]) <= records["changes"][0]
                assert e["type"] in (-1, 0, 1) and e["observed_day"] in occupied
                assert e["magnitude"][0] == e["coincident"][0] == e["largest"]
                assert all(x in occupied for x in e["predicted_day"])
                assert e["timing"] == [
                    abs(e["observed_day"] - v) for v in e["predicted_day"]
                ]
                assert e["within"] == [int(v <= 1) for v in e["timing"]]
                assert all(v in (0, 1) for v in e["sign"])
                for m in SCORES:
                    assert len(e[m]) == (4 if m in ("timing", "within") else 5)
                    assert all(v >= 0 and math.isfinite(v) for v in e[m])
    return raw


def grouped(raw, h, b, threshold):
    methods = METHODS[1:] if b in ("timing", "within") else METHODS
    x = {"methods": methods, "issues": {}}
    for day, rec in raw["issues"].items():
        table = {}
        for name, v in rec["sites"].items():
            event = v[h]["event"]
            if event and event["largest"] >= threshold:
                table[name.removeprefix("cdec:")] = {b: [1, *event[b]]}
        x["issues"][day] = {"scores": table}
    return x


def inspect(folder):
    raw = verify(folder)
    out = {}
    passes = True
    for h in ("0", "4"):
        out[h] = {}
        for group in CLUSTERS:
            out[h][group] = {}
            for key, t in (("all", 0), ("half", 0.5)):
                details = out[h][group][key] = {}
                for b in SCORES:
                    x = grouped(raw, h, b, t)
                    r = group_stats(x, group, b)
                    assert len(r["launch"]) >= 2 and len(r["site"]) >= 2
                    details[b] = v = {k: r[k] for k in ("n", "mean", "site", "launch")}
                    v["paired"] = {
                        k: difference(r, "serial_mean", k) for k in ("physical", "pair")
                    }
                    if b in ("timing", "coincident", "magnitude"):
                        v["contrast"] = contrast(r, "serial_mean", "physical", "pair")
                        if group != "fixed":
                            passes &= v["contrast"]["mean"] < 0
                assert len({v["n"] for v in details.values()}) == 1
    out["consistent"] = passes
    return out


if __name__ == "__main__":
    close("changepeaks", inspect)
