"""Numerical checks for the six fixed clocks and the separate development work."""

import json
import math
from hashlib import sha256
from pathlib import Path
from statistics import mean

DEV = ("oct03", "oct18", "nov02")
NEW = ("aug19", "sep03", "nov19")
CUTS = {"nominal": 0, "strict": 1, "six": 24, "day": 96}


def read(name):
    return json.loads(Path(name + ".json").read_text())


def key(r):
    return r["case"], r["index"], r["band"]


def identity():
    n = 0
    for k in (
        "launches",
        "meter",
        "hydro",
        "transfer",
        "mechanism",
        "development",
        "collinsville",
        "transition",
        "late",
        "turn",
        "turns",
    ):
        for line in Path(k + ".sha256").read_text().splitlines():
            digest, name = line.split("  ")
            assert Path(name).name == name
            assert (
                sha256(Path(name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                == digest
            ), name
            n += 1
    print(n, "sealed source, plan and dependency checks passed.")
    receipt = read("launches")
    m, a = read("meter"), read("hydro")
    assert m["denied"] == 18 and a["denied"] == 12
    assert set(m["cases"]) == set(a["cases"]) == set(DEV + NEW)
    windows = {}
    for c in DEV + NEW:
        v = receipt["receipts"][c]
        windows[c] = set(range(v["issue"] + 900, v["issue"] + 900 * v["n"] + 1, 900))
        assert v["n"] == (1328 if c == "nov19" else 1344)
        assert v["n"] == v["hours"] * 4 and v["omitted_five_minute_rows"] == v["n"] * 3
        for cut, steps in CUTS.items():
            x, y = m["cases"][c][cut], a["cases"][c][cut]
            assert x["end"] == y["end"] == v["issue"] - 900 * steps < min(windows[c])
            assert x["train"] == y["train"]
            assert x["metadata"]["eligible"] == y["metadata"]["eligible"]
            assert all(len(bytes.fromhex(r["predictions"])) == 32 for r in (x, y))
            if steps == 0:
                assert x["train"] == v["train"]
    print("No target overlap. Prior targets reused by later training (quarter hours).")
    for c, t in windows.items():
        assert all(not t.intersection(u) for d, u in windows.items() if c != d)
        end = receipt["receipts"][c]["issue"]
        training = set(range(end - 604800, end + 1, 900))
        overlaps = {d: len(training & u) for d, u in windows.items() if training & u}
        assert overlaps == receipt["earlier_target_rows_in_training"][c]
        print(c, len(t), overlaps)


def groups(rows):
    return {
        "all": rows,
        "other": [x for x in rows if not 2 <= x["index"] < 10],
        "eight": [x for x in rows if 2 <= x["index"] < 10],
        "seven": [x for x in rows if x["index"] in (2, 3, 4, 5, 6, 8, 9)],
        "strict": [x for x in rows if x["index"] in (2, 3, 6, 8, 9)],
        "port": [x for x in rows if x["index"] == 5],
        "CSE": [x for x in rows if x["index"] == 6],
    }


def report(name, rows, region, arms=None, baseline="fade", small=False):
    for band in ("whole", "five", "week2", "d14"):
        raw = [r for r in rows if r["case"] in region and r["band"] == band]
        paired = [r for r in raw if "archive" in r["rms"]]
        if not paired:
            continue
        if name in ("transfer", "development"):
            complete = [r for r in paired if "point" in r["rms"]]
            print(
                "SUPPORT", name, region[0], band, len(raw), len(paired), len(complete)
            )
        for g, part in groups(paired).items():
            if (
                not part
                or small
                and g not in ("all", "other", "seven", "strict", "CSE")
            ):
                continue
            if g in ("seven", "strict") and region == DEV and band != "d14":
                assert all("qual" in x for x in part)
            if region == NEW:
                assert all("qual" not in x for x in part)
            for tag in arms or sorted(set.union(*(set(r["rms"]) for r in part))):
                subset = [r for r in part if tag in r["rms"]]
                if not subset:
                    continue
                error = [r["rms"][tag] for r in subset]
                assert all(math.isfinite(e) and e >= 0 for e in error)
                reference = [r["rms"][baseline] for r in subset]
                q = all("qual" in r for r in subset)
                previous = sum(x < r["rms"][baseline] for x, r in zip(error, subset))
                held = sum(x < r["rms"]["archive"] for x, r in zip(error, subset))
                qual = sum(x < r["qual"] for x, r in zip(error, subset)) if q else "-"
                over = sum(x > 1.05 * y for x, y in zip(error, reference))
                print(
                    name,
                    band,
                    g,
                    tag,
                    len(subset),
                    round(mean(error), 3),
                    round(mean(reference), 3),
                    previous,
                    held,
                    qual,
                    over,
                )


def delays(rows):
    z = read("cutoff")
    lookup = {key(r): r for r in rows}
    allrows = []
    for entry in z["rows"]:
        r = dict(zip(z["header"].split(), entry, strict=True))
        source = lookup[key(r)]
        assert source["n"] == r["n"]
        if "archive" in source["rms"]:
            allrows.append(r)
    assert len(z["rows"]) == 3 * len(rows)
    for r in lookup.values():
        if "archive" not in r["rms"]:
            continue
        allrows.append({**r, **r["rms"], "cut": "nominal"})
    print(
        "Cutoff sensitivity. Archive mask count, fits, RMS main and fade. Complete meter-only fits with recent hold, main, point, recent and mean25 RMS, point wins vs recent, exact sample count."
    )
    for label, windows in (("development", DEV), ("transfer", NEW)):
        for cut in CUTS:
            for band in ("whole", "five", "week2", "d14"):
                chosen = [
                    r
                    for r in allrows
                    if r["case"] in windows and r["cut"] == cut and r["band"] == band
                ]
                fit = [
                    r
                    for r in chosen
                    if all(r.get(k) is not None for k in ("point", "recent", "mean25"))
                ]
                assert fit and chosen
                print(
                    "delay",
                    label,
                    cut,
                    band,
                    len(chosen),
                    sum(r["fit"] for r in chosen),
                    *(round(mean(r[k] for r in chosen), 2) for k in ("main", "fade")),
                    len(fit),
                    *(
                        round(mean(r[k] for r in fit), 2)
                        for k in ("main", "point", "recent", "mean25")
                    ),
                    sum(r["point"] < r["recent"] for r in fit),
                    sum(r.get("exact") is not None for r in chosen),
                )


def totals(rows):
    print("All qualifying sites, then same hold and fitted meter subset.")
    print(
        "Counts, number of target readings, unique sites, then RMS and signed bias in order base fade main half archive point. Dashes mark unavailable matches."
    )
    holds = read("transfer")["holds"]
    for campaign, startset in [("train", DEV), ("new", NEW)] + [
        (c, (c,)) for c in DEV + NEW
    ]:
        samples = [r for r in rows if r["case"] in startset and r["band"] == "whole"]
        archived = [v for v in samples if "archive" in v["rms"]]
        fitted = [v for v in archived if "point" in v["rms"]]
        for k, site in [("complete", samples), ("common", archived), ("meter", fitted)]:
            numbers = [
                round(mean(r[category][tag] for r in site), 2)
                if all(tag in x[category] for x in site)
                else "-"
                for category in ["rms", "bias"]
                for tag in ["base", "fade", "main", "half", "archive", "point"]
            ]
            print(
                "TOTAL",
                campaign,
                k,
                len(site),
                sum(r["n"] for r in site),
                len({r["index"] for r in site}),
                *numbers,
            )
        if len(startset) == 1:
            print("CONTROL", campaign, holds[campaign])

        def delta(r):
            return r["rms"]["main"] - r["rms"]["fade"]

        print(
            "MATCH",
            campaign,
            "wins ties losses >5% worse, >5% better, archive wins",
            sum(delta(r) < 0 for r in archived),
            sum(delta(r) == 0 for r in archived),
            sum(delta(r) > 0 for r in archived),
            sum(delta(r) > 0.05 * r["rms"]["fade"] for r in archived),
            sum(delta(r) < -0.05 * r["rms"]["fade"] for r in archived),
            sum(r["rms"]["archive"] < r["rms"]["main"] for r in archived),
        )
        for v in sorted(archived, key=delta, reverse=True):
            if v["index"] in (5, 6) or delta(v) > 0.05 * v["rms"]["fade"]:
                print(
                    "CHANGE",
                    campaign,
                    v["case"],
                    v["station"],
                    v["n"],
                    *[
                        round(v["rms"][tag], 2)
                        for tag in ("base", "fade", "main", "half", "archive")
                    ],
                    round(delta(v), 2),
                )
    print(
        "Daily count equals all cases with at least 24 matching readings and an archived hold."
    )


def checks():
    identity()
    print(
        "Case groups include only eligible band support. Columns are case group, band, sensor group, method, count, RMS, baseline RMS, wins vs baseline, hold and QUAL, cases >5% worse vs baseline."
    )
    print(
        "Direct transfer baseline = fade, additional development baseline = frozen control. Hyphen = no comparator."
    )
    raw = read("transfer")["rows"]
    allkeys = {key(x): x for x in raw}
    assert len(allkeys) == len(raw)
    for r in raw:
        assert r["n"] >= 24
        assert "qual" not in r or r["case"] in DEV and r["band"] != "d14"
        assert r["fit"] == ("point" in r["rms"])
    report("development", raw, DEV)
    report("transfer", raw, NEW)
    for c in NEW:
        report(
            c,
            raw,
            (c,),
            ["main", "fade", "archive", "base", "ramp", "point"],
            small=True,
        )
    for study in ("development", "late", "turns"):
        data = read(study)["rows"]
        assert {key(x) for x in data} == {k for k in allkeys if k[0] in DEV}
        for r in data:
            other = allkeys[key(r)]
            assert r["station"] == other["station"] and r["n"] == other["n"]
            assert r.get("qual") == other.get("qual")
            assert abs(r["rms"]["control"] - other["rms"]["main"]) <= 0.0001
        report("trials_" + study, data, DEV, baseline="control", small=True)
    delays(raw)
    totals(raw)
    print(
        "Diagnostic CSE errors. Turns relative to corrected forecast, predicted sweeps use later positive minutes."
    )
    for c, d in read("collinsville").items():
        assert c in DEV
        for site, item in d["stations"].items():
            for band, scores in item["scores"].items():
                q = scores["main"]
                v = allkeys[c, item["index"], band]
                assert q["n"] == v["n"] == sum(p["n"] for p in q["blocks"])
                assert math.isclose(
                    q["rms"] ** 2, q["block"] ** 2 + q["fast"] ** 2, rel_tol=1.0e-10
                )
                assert abs(q["rms"] - v["rms"]["main"]) < 0.0001
                if site == "CSE":
                    sweep = q["sweep"]
                    print(
                        c,
                        band,
                        q["n"],
                        round(q["rms"], 2),
                        round(q["bias"], 2),
                        round(q["slow"], 4),
                        sweep["minutes"],
                        round(sweep["zero"] - sweep["best"], 2),
                    )
    print(
        "Per-issue, per-day common station summaries. Later 14th day limited to 20 hours on Nov 19."
    )
    for r in read("daybook")["rows"]:
        assert r["hours"] == (20 if r["case"] == "nov19" and r["day"] == 14 else 24)
        if r["group"] == "all":
            print(
                "day",
                r["case"],
                r["day"],
                r["sites"],
                r["readings"],
                *(
                    round(r["rms"][tag], 2)
                    for tag in ("base", "fade", "main", "archive")
                ),
            )


if __name__ == "__main__":
    checks()
