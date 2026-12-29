"""Audit code seals, common station masks and all principal score summaries."""

import json
import math
from hashlib import sha256
from pathlib import Path
from statistics import mean


def read(k):
    return json.loads(Path(k + ".json").read_text())


def seals():
    count = 0
    for k in [
        "partition",
        "travel",
        "intrusion",
        "uncertainty",
        "admittance",
        "memory",
        "routes",
        "paths",
        "propagation",
        "flushing",
        "resilience",
    ]:
        for line in Path(k + ".sha256").read_text().splitlines():
            expected, name = line.split("  ")
            assert Path(name).name == name
            value = Path(name).read_bytes().replace(b"\r\n", b"\n")
            assert sha256(value).hexdigest() == expected, name
            count += 1
    print(count, "source, plan and dependency seals confirmed")
    geom = read("paths")
    assert geom["checked"] == 129 and geom["max_m"] < 1.0e-6
    print("Path checks", geom["checked"], "maximum difference in m", geom["max_m"])


def profiles():
    print("Profile experiments, support and equal-issue means in µS/cm.")
    base = read("travel")["cases"]
    previous = read("travel-predictions")
    for name in ("travel", "intrusion", "uncertainty"):
        a = read(name)["cases"]
        receipts = read(name + "-predictions")
        assert len(a) == 7 and set(a) == set(base) == set(receipts)
        for k, item in a.items():
            assert receipts[k]["train"] == previous[k]["train"]
            assert len(bytes.fromhex(receipts[k]["predictions"])) == 32
            for key, g in item.items():
                if key == "context":
                    continue
                assert g["daily"] == base[k][key]["daily"]
                assert g["adequate"] == (min(g["n_train"], g["n_target"]) >= 0.8 * 1344)
                for tag, x in g["scores"].items():
                    assert x["n"] == sum(g["daily"]) == g["n_target"]
                    ss = sum(n * e * e for n, e in zip(g["daily"], x["daily"]) if n)
                    assert math.isclose(ss / x["n"], x["rms"] ** 2, rel_tol=1.0e-9)
        if name == "uncertainty":
            print(
                "Van Sickle challenge: delayed or adjusted control / tidal / inverted / first / no lag, scaled to original units"
            )
            for k, v in a.items():
                for tag, info in receipts[k]["checks"].items():
                    if not info["eligible"]:
                        continue
                    assert k.endswith("CM31")
                    values = v["lower"]["scores"]
                    assert values[tag + "_control"] == values[tag + "_dummy"]
                    print(
                        k,
                        tag,
                        *(
                            round(values[tag + "_" + field]["rms"], 2)
                            for field in (
                                "control",
                                "travel",
                                "reverse",
                                "first",
                                "instant",
                            )
                        ),
                    )
            continue
        print(
            "study field arm n full first5 week2 lastday wins/ties/losses vs local trend"
        )
        for key in ("lower", "upper", "delta"):
            sites = [k for k, w in a.items() if key in w and w[key]["adequate"]]
            common = set.intersection(*(set(a[k][key]["scores"]) for k in sites))
            for tag in sorted(common):
                scores = [a[k][key]["scores"][tag] for k in sites]
                changes = [
                    x["rms"] - base[k][key]["scores"]["prior"]["rms"]
                    for x, k in zip(scores, sites)
                ]
                values = [
                    mean(x[f] for x in scores) for f in ("rms", "first5", "week2")
                ]
                values.append(mean(x["daily"][-1] for x in scores))
                print(
                    name,
                    key,
                    tag,
                    len(sites),
                    *(round(x, 2) for x in values),
                    sum(d < -1.0e-6 for d in changes),
                    sum(abs(d) <= 1.0e-6 for d in changes),
                    sum(d > 1.0e-6 for d in changes),
                )


def groups(rows):
    matched = [x for x in rows if "qual" in x]
    return {
        "all": rows,
        "other": [x for x in rows if not 2 <= x["index"] < 10],
        "eight": [x for x in rows if 2 <= x["index"] < 10],
        "matched": matched,
        "strict": [x for x in matched if x["strict"]],
        "port": [x for x in rows if x["index"] == 5],
    }


def rowkey(row):
    return (row["case"], row["index"], row["band"])


def regional():
    truth = {rowkey(r): r for r in read("partition")["rows"]}
    stamps = read("partition-predictions")
    print(
        "Region. Mean of RMS for paired launches. W against base/fade/hold/QUAL. Count >5% worse vs fade. Whole band also reports mean within-block RMS and absolute launch bias."
    )
    for name in ("partition", "admittance", "memory", "propagation", "flushing"):
        rows = read(name)["rows"]
        receipt = read(name + "-predictions")
        for c, x in receipt.items():
            assert x["train"] == stamps[c]["train"] and x["field"] == stamps[c]["field"]
            assert len(bytes.fromhex(x["predictions"])) == 32
        assert set(map(rowkey, rows)) == set(truth)
        for r in rows:
            q = truth[rowkey(r)]
            for label in ("station", "n", "strict", "qual"):
                assert q.get(label) == r.get(label)
            for tag in q["rms"]:
                assert q["rms"][tag] == r["rms"][tag]
        for band in ("whole", "five", "week2", "d14"):
            eligible = [r for r in rows if r["band"] == band]
            paired = [r for r in eligible if "held" in r["rms"]]
            if name == "partition":
                print("support", band, len(eligible), len(paired))
            for group, part in groups(paired).items():
                if not part:
                    continue
                qual = all("qual" in r for r in part)
                if name == "partition" and qual:
                    print(
                        band,
                        group,
                        "QUAL",
                        len(part),
                        round(mean(r["qual"] for r in part), 3),
                    )
                for tag in part[0]["rms"]:
                    if name != "partition" and tag in truth[rowkey(part[0])]["rms"]:
                        continue
                    x = [r["rms"][tag] for r in part]
                    assert all(0 <= s < 1.0e6 for s in x)
                    wins = [
                        sum(v < r["rms"][field] for r, v in zip(part, x))
                        for field in ("base", "fade", "held")
                    ]
                    wins.append(
                        sum(v < r["qual"] for r, v in zip(part, x)) if qual else "-"
                    )
                    worse = sum(v > 1.05 * r["rms"]["fade"] for r, v in zip(part, x))
                    extra = []
                    if band == "whole" and tag != "ramp":
                        extra = [
                            round(mean(r["within"][tag] for r in part), 3),
                            round(mean(abs(r["bias"][tag]) for r in part), 3),
                        ]
                    print(
                        name,
                        band,
                        group,
                        tag,
                        len(x),
                        round(mean(x), 3),
                        *wins,
                        worse,
                        *extra,
                    )
    print(
        "All original 14-day matches by start (replay, prior fade, ramp, new, reference, margin)."
    )
    for r in rows:
        if "qual" not in r or r["band"] != "whole":
            continue
        print(
            r["case"],
            r["station"],
            *(round(r["rms"][x], 2) for x in ("base", "fade", "ramp", "internal_head")),
            round(r["qual"], 2),
            round(r["qual"] - r["rms"]["internal_head"], 2),
        )
    return {rowkey(r): r for r in rows}


def sensitivity(reg):
    z = read("resilience")
    checks = read("resilience-predictions")
    assert len(z["daily"]) == 42
    rows = [dict(zip(z["header"].split(), q, strict=True)) for q in z["rows"]]
    for row in rows:
        record = reg[rowkey(row)]
        assert row["count"] == record["n"]
        if row["sensitivity"] == "nominal":
            assert abs(row["main"] - record["rms"]["internal_head"]) < 0.0001
        if not row["sensitivity"].startswith("target") and "qual" in record:
            row.update(qual=record["qual"], strict=record["strict"])
    for data in checks.values():
        for key, v in data.items():
            assert v["end"] == data["nominal"]["end"] - 3600 * {
                "six": 6,
                "day": 24,
            }.get(key, 0)
    print(
        "Challenges. Group count / fit / error / W against matched hold, fade, QUAL / >5% losses vs matched fade."
    )
    for tag in ("nominal", "six", "day", "down", "up", "target97", "target103"):
        for band in ("whole", "five", "week2", "d14"):
            chosen = [
                r
                for r in rows
                if r["sensitivity"] == tag
                and r["band"] == band
                and r["held"] is not None
            ]
            for g, part in groups(chosen).items():
                if not part:
                    continue
                for arm in (
                    ("main", "floor", "capped", "signal", "flat")
                    if tag == "nominal"
                    else ("main",)
                ):
                    x = [r[arm] for r in part]
                    wins = [sum(r[arm] < r[q] for r in part) for q in ("held", "fade")]
                    wins.append(
                        sum(r[arm] < r["qual"] for r in part)
                        if all("qual" in r for r in part)
                        else "-"
                    )
                    print(
                        "sensitivity",
                        tag,
                        band,
                        g,
                        arm,
                        len(x),
                        sum(r["fit"] for r in part),
                        round(mean(x), 2),
                        *wins,
                        sum(r[arm] > 1.05 * r["fade"] for r in part),
                    )

    print(
        "For comparison with QUAL a held reading is unnecessary. Keep every originally matched site, even when the exact last sample was missing."
    )
    print(
        "Calendar, horizon, group, method, count, fits, mean RMS, wins vs fade and QUAL, smallest margin vs QUAL."
    )
    for tag in ("nominal", "six", "day", "down", "up", "target97", "target103"):
        for band in ("whole", "five", "week2", "d14"):
            full = [
                r
                for r in rows
                if r["sensitivity"] == tag
                and r["band"] == band
                and "held" in reg[rowkey(r)]["rms"]
            ]
            for group, part in groups(full).items():
                if not part:
                    continue
                for arm in (
                    ("main", "floor", "capped", "signal", "flat")
                    if tag == "nominal"
                    else ("main",)
                ):
                    if all("qual" in r for r in part):
                        margins = [r["qual"] - r[arm] for r in part]
                        qual = sum(v > 0 for v in margins)
                        minimum = round(min(margins), 2)
                    else:
                        qual = minimum = "-"
                    print(
                        "complete",
                        tag,
                        band,
                        group,
                        arm,
                        len(part),
                        sum(r["fit"] for r in part),
                        round(mean(r[arm] for r in part), 2),
                        sum(r[arm] < r["fade"] for r in part),
                        qual,
                        minimum,
                    )
    print(
        "Complete nominal paired cases that lost versus QUAL, including shorter horizons"
    )
    for r in rows:
        if r["sensitivity"] == "nominal" and "qual" in r and r["main"] >= r["qual"]:
            print(r["band"], r["case"], reg[rowkey(r)]["station"], r["main"], r["qual"])


if __name__ == "__main__":
    seals()
    profiles()
    sensitivity(regional())
