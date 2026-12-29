"""Check the sealed inputs and recalculate reported station and issue results offline."""

import json
import math
from hashlib import sha256
from pathlib import Path
from statistics import mean

PAIRED = ("oct03", "oct18", "nov02")
OTHER = ("aug19", "sep03", "nov19")
ALL = PAIRED + OTHER
CUT = {"nominal": 0, "strict": 1, "six": 24, "day": 96, "low": 0, "high": 0}


def read(name):
    return json.loads(Path(name + ".json").read_text())


def rounded(z):
    return "-" if z is None else round(z, 3)


def checks():
    n = 0
    older = {"launches.json", "meter.json", "hydro.json"}
    for name in (
        "registration",
        "discharge",
        "filtering",
        "forecast",
        "observed",
        "scores",
        "further",
        "probes",
        "suite",
    ):
        for line in Path(name + ".sha256").read_text().splitlines():
            digest, fn = line.split("  ")
            assert Path(fn).name == fn
            path = Path(fn)
            if fn in older and not path.exists():
                path = Path("../bay_depth_test_20261229") / fn
            assert (
                sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
            ), fn
            n += 1
    print(n, "sealed dependencies and score checks passed.")
    q = read("discharge")
    alt = read("filtering")
    g, w = read("gauge"), read("hydraulic")
    assert g["denied"] == 18 and w["denied"] == 12
    print(
        "Discharge change over 72h, units m3/s. Earlier, recent, delta, weighted delta, no Dutch, Godin three, 25-hour three and strict four delta."
    )
    for c in ALL:
        for cut, lag in CUT.items():
            early = q["history"][c]["nominal"]["clear"]["recent"]["through"]
            metadata = w["forecasts"][c][cut]
            assert early - lag * 900 == metadata["end"]
            assert metadata["scale"] == {"low": 0.97, "high": 1.03}.get(cut, 1.0)
            if cut in ("low", "high"):
                continue
            assert early - lag * 900 == g["forecasts"][c][cut]["end"]
            raw = q["history"][c][cut]
            a, b = raw["clear"]["early"], raw["clear"]["recent"]
            assert (
                b["through"] - a["through"] == 72 * 3600
                and b["through"] == metadata["end"]
            )
            for row in (a, b):
                valid = all(val is not None for val in row["stations"])
                assert (row["net"] is not None) == valid
                if valid:
                    assert math.isclose(row["net"], sum(row["stations"]))
            delta = alt[c][cut]["change"]
            print(
                "Q",
                c,
                cut,
                rounded(a["net"]),
                rounded(b["net"]),
                rounded(raw["clear"]["change"]),
                *(
                    rounded(delta.get(k))
                    for k in (
                        "renormalized",
                        "three",
                        "godin_three",
                        "completed_25",
                        "four_filter",
                    )
                ),
            )
        panel = w["forecasts"][c]["nominal"]["metadata"]
        info = next((x for x in panel["edges"] if x["index"] == 5), None)
        if info:
            route = info["route"]
            if route["volume"]:
                assert math.isclose(
                    route["volume"],
                    sum(k["length"] * k["width"] * k["depth"] for k in route["parts"]),
                )
            print(
                "ROUTE",
                c,
                route["target"],
                route["upstream"],
                rounded(route["volume"]),
                rounded(info["shift"]),
                rounded(info["fraction"]),
                "low/high offsets and recent changes",
                *[rounded(k) for k in panel["port"]["gap"] + panel["port"]["change"]],
            )
        print(
            "FLOW",
            c,
            "subsequent 72h means",
            *[rounded(v["net"]) for v in read("sequence")[c]["post_72h"]],
        )


def groups(rows):
    return {
        "all": rows,
        "others": [r for r in rows if not 2 <= r["index"] < 10],
        "eight": [r for r in rows if 2 <= r["index"] < 10],
        "seven": [r for r in rows if r["index"] in (2, 3, 4, 5, 6, 8, 9)],
        "strict": [r for r in rows if r["index"] in (2, 3, 6, 8, 9)],
        "PCT": [r for r in rows if r["index"] == 5],
    }


def summary(xs, baseline="main"):
    assert baseline in xs[0]
    return rounded(mean(r[baseline] for r in xs))


def describe(rows):
    header = "Case group, band, locations, method, count, RMS, earlier RMS, wins over earlier, cases >5% worse, wins over archive, QUAL wins and QUAL mean when matched"
    print(header)
    print(
        "Earlier RMS is the frozen travel method except for meter-only variants, where it is point."
    )
    for tag, dates in (("six", ALL), ("matched", PAIRED), ("other", OTHER)):
        for band in ("whole", "five", "week2", "d14"):
            raw = [r for r in rows if r["case"] in dates and r["band"] == band]
            pairs = [r for r in raw if "archive" in r["rms"]]
            print(
                "SUPPORT",
                tag,
                band,
                len(raw),
                len(pairs),
                sum("point" in r["rms"] for r in pairs),
                sum(r["n"] for r in pairs),
            )
            for group, sample in groups(pairs).items():
                arms = sorted({k for r in sample for k in r["rms"]})
                for method in arms:
                    ref = (
                        "point"
                        if method in {"moving", "opposite", "uniform"}
                        else "main"
                    )
                    part = [r for r in sample if method in r["rms"] and ref in r["rms"]]
                    if not part:
                        continue
                    x = [r["rms"] for r in part]
                    include = all("qual" in r for r in part)
                    win = (
                        sum(r["rms"][method] < r["qual"] for r in part)
                        if include
                        else "-"
                    )
                    qual = rounded(mean(r["qual"] for r in part)) if include else "-"
                    print(
                        tag,
                        band,
                        group,
                        method,
                        len(part),
                        summary(x, method),
                        summary(x, ref),
                        sum(q[method] < q[ref] for q in x),
                        sum(q[method] > q[ref] * 1.05 for q in x),
                        sum(q[method] < q["archive"] for q in x),
                        win,
                        qual,
                    )
    for c in ALL:
        full = [
            r
            for r in rows
            if r["case"] == c and r["band"] == "whole" and "archive" in r["rms"]
        ]
        part = [r["rms"] for r in full]
        arms = [
            "base",
            "fade",
            "half",
            "main",
            "product",
            "pulse",
            "slow",
            "fast",
            "wrong",
            "retained",
            "through",
            "earlier",
            "arrival",
            "front",
            "split",
            "split5",
            "splitDay",
            "splitUniform",
            "splitNoTide",
            "splitShrink",
            "splitOpposite",
            "splitDiverge",
        ]
        print("Regional and Port full", *arms)
        print("REGION", c, *(summary(part, k) for k in arms))
        site = next(r for r in full if r["index"] == 5)
        print("PORT", c, site["n"], *(rounded(site["rms"][k]) for k in arms))


def challenge(lookup):
    data = read("challenge")
    restored = []
    for raw in data["rows"]:
        r = dict(zip(data["header"], raw, strict=True))
        prior = lookup[r["case"], r["index"], r["band"]]
        if "archive" in prior["rms"]:
            restored.append(r)
    print(
        "Earlier clocks or scales. RMS over all matched stations, then at Port Chicago. Meter-only RMS and recent hold where available."
    )
    for cut in CUT:
        if cut == "nominal":
            continue
        for band in ("whole", "five", "week2"):
            rows = [r for r in restored if r["cut"] == cut and r["band"] == band]
            local = [r for r in rows if r["index"] == 5]
            for group, part in (("all", rows), ("port", local)):
                tags = data["header"][4:-4]
                print(
                    "Methods",
                    *tags,
                    "meter pairs, point moving recent mean25, wins vs recent",
                )
                pts = [
                    v
                    for v in part
                    if v["moving"] is not None and v["recent"] is not None
                ]
                print(
                    "DELAY",
                    cut,
                    band,
                    group,
                    len(part),
                    *(summary(part, k) for k in tags),
                    len(pts),
                    *(
                        [summary(pts, k) for k in data["header"][-4:]]
                        + [sum(x["moving"] < x["recent"] for x in pts)]
                        if pts
                        else ["-"]
                    ),
                )


def verify_more(rows):
    extra = read("probes")
    reports = read("further")
    assert reports["denied"] == 12
    assert len(rows) == len(extra["rows"])
    for row, v in zip(rows, extra["rows"], strict=True):
        assert all(row[k] == v[k] for k in ("case", "index", "band"))
        assert row["rms"]["product"] == v["rms"]["product"]
        row["rms"].update(v["rms"])
    for c in ALL:
        info = reports["records"][c]["nominal"]["summary"]
        actions = info["hourly"]["actions"]
        print(
            "SPACING",
            c,
            "Mallard",
            info["hourly"]["evidence"].get("11"),
            "hourly sites and changed estimates",
            actions["hours20"]["extra"],
            actions["hours20"]["changed"],
        )
        print(
            "CLOCK",
            c,
            "Port site before and donor-only after",
            actions["reference"]["routes"].get("5"),
            actions["donors"]["routes"].get("5"),
            "Port offsets",
            info["port"],
        )
        for group in ("donors", "hours20", "hours23", "hours25"):
            impacted = actions[group]["changed"]
            print("IMPACT", c, group, impacted)
        for row in rows:
            if row["case"] == c and row["band"] == "whole" and row["index"] == 5:
                values = row["rms"]
                print(
                    "PCT",
                    c,
                    "main product square cross productFade midpoint medians supported equal earlier hourlyFlow",
                    *[
                        rounded(values[k])
                        for k in (
                            "main",
                            "product",
                            "square",
                            "cross",
                            "productFade",
                            "midpoint",
                            "medians",
                            "supported",
                            "equal",
                            "earlier",
                            "hourlyFlow",
                        )
                    ],
                )
    z = read("disturb")
    records = {(v["case"], v["index"], v["band"]): v for v in rows}
    delayed = []
    for values in z["rows"]:
        r = dict(zip(z["header"], values, strict=True))
        if "archive" in records[r["case"], r["index"], r["band"]]["rms"]:
            delayed.append(r)
    for cut in CUT:
        if cut == "nominal":
            continue
        for band in ("whole", "five", "week2"):
            chosen = [v for v in delayed if v["cut"] == cut and v["band"] == band]
            for tag, part in (
                ("all", chosen),
                ("port", [v for v in chosen if v["index"] == 5]),
            ):
                print(
                    "EXTRA",
                    cut,
                    band,
                    tag,
                    len(part),
                    *[(k, summary(part, k)) for k in z["header"][4:]],
                )
    for k in (
        "product",
        "midpoint",
        "medians",
        "supported",
        "equal",
        "pulse",
        "moving",
        "split",
    ):
        ref = "point" if k == "moving" else "main"
        sample = [
            r
            for r in rows
            if r["band"] == "whole" and "archive" in r["rms"] and k in r["rms"]
        ]
        changes = sorted(
            (r["rms"][k] - r["rms"][ref], r["case"], r["index"]) for r in sample
        )
        print(
            "EXTREMES",
            k,
            "strongest negative and positive changes",
            changes[0],
            changes[-1],
        )
        if k == "product":
            for r in sample:
                if r["rms"][k] > 1.05 * r["rms"][ref]:
                    print("ADVERSE", r["case"], r["index"], r["rms"][ref], r["rms"][k])
    nominal = [r for r in rows if r["band"] == "whole" and "archive" in r["rms"]]
    for c in ALL:
        subset = [v["rms"] for v in nominal if v["case"] == c]
        print(
            "MAIN",
            c,
            len(subset),
            "travel product square cross midpoint medians supported equal",
            *[
                summary(subset, k)
                for k in (
                    "main",
                    "product",
                    "square",
                    "cross",
                    "midpoint",
                    "medians",
                    "supported",
                    "equal",
                )
            ],
        )


def main():
    checks()
    rows = read("paired")["rows"]
    lookup = {(k["case"], k["index"], k["band"]): k for k in rows}
    assert len(lookup) == len(rows)
    for r in rows:
        assert r["n"] >= 24 and all(
            math.isfinite(z) and z >= 0 for z in r["rms"].values()
        )
        if "qual" in r:
            assert r["case"] in PAIRED and r["band"] != "d14"
    verify_more(rows)
    describe(rows)
    challenge(lookup)


if __name__ == "__main__":
    main()
