"""Verify early-clock and rolling-interval evidence independently of original arrays."""

import hashlib
import json
from statistics import fmean

from audit41 import against, line, m, raw, table


def pair(r):
    return r["case"], r["station"], r["band"]


def avg_gain(rows, k, ctrl):
    delta = [(float(r[ctrl]) - float(r[k])) for r in rows]
    gaps = []
    for dim in ("case", "station"):
        for id_ in {r[dim] for r in rows}:
            kept = [d for d, r in zip(delta, rows) if r[dim] != id_]
            if kept:
                gaps.append(fmean(kept))
    i = min(range(len(delta)), key=delta.__getitem__)
    j = max(range(len(delta)), key=delta.__getitem__)
    return (
        round(min(gaps), 2),
        round(max(gaps), 2),
        *pair(rows[i])[:2],
        round(delta[i], 2),
        *pair(rows[j])[:2],
        round(delta[j], 2),
    )


def compare(cases):
    original = {pair(r): r for r in table("scores")}
    data = table("joined")
    new = ["joined", "quarter", "both", "mean", "departure"]
    baseline = ["hold", "direct", "smooth", "lag", "invert", "last", "echo", "guard"]
    additional = ["mix_" + k for k in ("smooth", "lag", "guard", *new)]
    keep = []
    assert len(data) == len({(*pair(r), r["cut"]) for r in data}) == 13 * 43 * 6
    support = json.loads(raw("join.json"))
    times = json.loads(raw("earlier.json"))
    for c in cases:
        t = times[c]
        assert cases[c]["issue"] - t["issue"] == 7 * 86400
        print(
            "prior",
            c,
            t["launch"],
            t["verify_last"],
            len(support[c + "-week"]["meter"]),
        )
    for r in data:
        if r["cut"] == "actual":
            old = original[pair(r)]
            for k in ["n", "slots", *baseline, "mix_smooth", "mix_lag"]:
                assert r[k] == old[k]
            r.update(qual=old["qual"], core=old["core"])
        if int(r["n"]) < 0.80 * int(r["slots"]) or r["eligible"] != "1":
            continue
        keep.append(r)
    print("Station columns", *baseline, *new)
    print("Mixed columns", *additional)
    for cut in ("actual", "week"):
        for group in ("early", "calendar", "recent"):
            for band in (
                ("whole", "five", "week2", "d14")
                if cut == "actual"
                else ("week", "five")
            ):
                front = [cut, group, band]
                rows = [
                    r
                    for r in keep
                    if r["cut"] == cut
                    and cases[r["case"]]["group"] == group
                    and r["band"] == band
                ]
                port = [r for r in rows if r["station"] == "PCT"]
                line(["station", *front], rows, baseline + new)
                line(["port", *front], port, baseline + new)
                if band in ("week", "whole", "five"):
                    for ctrl in ("smooth", "lag", "hold"):
                        against(front, rows, new, ctrl)
                    if len(rows) > 1:
                        print("omit", *front, *avg_gain(rows, "joined", "smooth"))
                if cut != "actual" or group != "recent":
                    continue
                line(["mixed", *front], rows, additional)
                line(["mixed_port", *front], port, additional)
                against(front, rows, additional[1:], "mix_smooth")
                print("mixed_omit", *front, *avg_gain(rows, "mix_joined", "mix_smooth"))
                for groupq in ("seven", "core"):
                    qual = [
                        r
                        for r in rows
                        if r["qual"] and (groupq == "seven" or r["core"] == "1")
                    ]
                    line(
                        ["QUAL", band, groupq],
                        qual,
                        ["hold", "qual", "joined", *additional],
                    )
                    against([band, groupq], qual, ["joined", *additional], "qual")
    for mode in ("actual", "week"):
        q = [
            v
            for k, obj in support.items()
            if k.endswith("-" + mode)
            for v in obj["meter"].values()
        ]
        print(
            "jumps",
            mode,
            len(q),
            sum(x[1] for x in q),
            max(x[2] for x in q),
            max(x[3] for x in q),
        )


def precision(rows, key):
    low = []
    high = []
    width = []
    score = []
    for r in rows:
        lo, hi = (int(r[key + "_" + k]) for k in ("low", "high"))
        n = int(r["n"])
        assert 0 <= lo + hi <= n
        low.append(100 * lo / n)
        high.append(100 * hi / n)
        width.append(float(r[key + "_width"]))
        score.append(float(r[key + "_score"]))
    return round(100 - fmean(low) - fmean(high), 2), m(low), m(high), m(width), m(score)


def rolling(cases):
    earlier = json.loads(raw("sequential.json"))
    for c, d in earlier.items():
        assert d["latest"] <= d["cutoff"] == cases[c]["issue"] - 86400
        assert d["eligible"] == sorted(
            (k for k, r in cases.items() if r["issue"] + 900 * r["n"] <= d["cutoff"]),
            key=lambda k: cases[k]["issue"],
        )
        print("eligible", c, d["latest"], d["cutoff"], *d["eligible"])

    def index(r):
        return r["case"], r["station"], r["day"], r["n"]

    fixed = {index(r): r for r in table("bands") if r["point"] == "smooth"}
    rows = table("reliability")
    assert fixed.keys() == {index(r) for r in rows} and len(rows) == len(fixed)
    arms = ("frozen", "slow", "weekly", "daily", "four", "fourday", "short", "ten")
    for r in rows:
        value = fixed[index(r)]
        for src, dest in (("weekly", "frozen"), ("daily", "slow")):
            for field in ("low", "high", "width", "score"):
                r[dest + "_" + field] = value[src + "_" + field]
    print("Calibration columns", *arms)
    for group in ("calendar", "recent"):
        for station in ("all", "PCT"):
            for b in ("all", "five", "last"):
                q = [
                    r
                    for r in rows
                    if cases[r["case"]]["group"] == group
                    and station in ("all", r["station"])
                    and (
                        b == "all"
                        or (int(r["day"]) <= 5 if b == "five" else int(r["day"]) == 14)
                    )
                ]
                if q:
                    print(
                        "range",
                        group,
                        station,
                        b,
                        len(q),
                        *[precision(q, k) for k in arms],
                    )


if __name__ == "__main__":
    for h in ("join", "seq", "measure"):
        for row in raw(h + ".sha256").decode().splitlines():
            sha, name = row.split()
            assert hashlib.sha256(raw(name)).hexdigest() == sha
    group = json.loads(raw("inputs.json"))["cases"]
    compare(group)
    rolling(group)
