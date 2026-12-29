"""Independent audit of the archived forecasts and public error tables."""

import json
import math
import statistics
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from statistics import mean

BANDS = {"first": 96, "five": 480, "whole": 1344, "week2": 672, "d14": 96}


def read(k):
    return json.loads(Path(k + ".json").read_bytes())


def identity():
    n = 0
    for label in (
        "catalog",
        "freeze",
        "review",
        "metrics",
        "front",
        "compare",
        "follow",
        "horizon",
        "decisions",
    ):
        for record in Path(label + ".sha256").read_text().splitlines():
            h, name = record.split("  ")
            assert (
                Path(name).name == name
                and sha256(Path(name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                == h
            )
            n += 1
    catalog = read("catalog")
    seals = read("freeze")
    assert seals["denied"] == 24 and len(catalog["cases"]) == 8
    assert catalog["stations"] == read("review")["stations"]
    dates = {
        c: set(range(z["end"] + 900, z["end"] + 1344 * 900 + 1, 900))
        for c, z in catalog["cases"].items()
    }
    assert len(set.union(*dates.values())) == 8 * 1344
    for c, g in catalog["cases"].items():
        start = g["end"]
        assert datetime.fromisoformat(g["last"]).timestamp() == start + 1344 * 900
        first = datetime.fromisoformat(g["first"]).timestamp()
        assert start - first == 15 * 86400
        train = set(range(int(first), start + 1, 900))
        assert {k: len(v & train) for k, v in dates.items() if v & train} == g[
            "earlier_targets"
        ]
        for cut, m in seals["cases"][c].items():
            shifted = start - (3600 if cut == "utc7" else 0)
            assert m["last"] == shifted - 900 * {"strict": 1, "six": 24, "day": 96}.get(
                cut, 0
            )
            assert m["first"] == shifted + 900 > m["last"] and len(m["hash"]) == 64
    print(
        n,
        "sealed components verified. Eight disjoint verification windows, 96 forecast receipts and 24 denied reads.",
    )
    print(
        "Each complete window has 1,344 possible readings per station. No protected years."
    )
    for c, g in catalog["cases"].items():
        doc = seals["cases"][c]["full"]["sites"]
        print(
            "LAUNCH", c, sum(x["accepted"] for x in doc), "PCT", doc[5], "MAL", doc[11]
        )
    return catalog, seals


def avg(v):
    return round(mean(v), 3)


def metric(rows, label, ref):
    part = [r for r in rows if all(k in r for k in (label, ref, "hold"))]
    if not part:
        return []
    diff = [r[label] - r[ref] for r in part]
    return [
        len(part),
        *(avg([r[k] for r in part]) for k in (label, ref, "hold")),
        sum(v < 0 for v in diff),
        sum(r[label] < r["hold"] for r in part),
        sum(r[label] > 1.05 * r[ref] for r in part),
        round(statistics.median(diff), 3),
    ]


def subset(rows):
    return {
        "all": rows,
        "PCT": [r for r in rows if r["index"] == 5],
        "MAL": [r for r in rows if r["index"] == 11],
        "outer": [r for r in rows if r["index"] < 2 or r["index"] >= 10],
        "seven": [r for r in rows if r["index"] in (2, 3, 4, 5, 6, 8, 9)],
        "dense": [r for r in rows if r["n"] >= 0.9 * BANDS[r["band"]]],
        "spread": [r for r in rows if r["hours"] >= 0.8 * BANDS[r["band"]] / 4.0],
    }


def tables(core, catalog):
    print(
        "Nominal method against paired reference. Count, RMS method, control, hold, wins over control and hold, losses over 5%, median difference."
    )
    aliases = {
        k: "basic"
        for k in [
            "hold",
            "mean",
            "tied",
            "basic",
            "product",
            "square",
            "cross",
            "productCenter",
            "basicCenter",
            "long",
        ]
    }
    aliases.update({k: "tied" for k in ("uniform", "move", "wrong")})
    aliases.update(longProduct="long")
    aliases.update(
        {
            k: "travel"
            for k in [
                "background",
                "fade",
                "travel",
                "compound",
                "center",
                "combined",
                "steady",
                "robust",
                "oneDay",
            ]
        }
    )
    dates = catalog["cases"]
    classes = {
        "all": list(dates),
        "earlier": [c for c in dates if dates[c]["kind"] == "prior"],
        "later": [c for c in dates if dates[c]["kind"] == "original"],
    }
    classes.update(
        {year: [c for c in dates if c.startswith(year)] for year in ("2017", "2018")}
    )
    for name, cases in classes.items():
        for band in BANDS:
            group = [r for r in core if r["issue"] in cases and r["band"] == band]
            if name == "all":
                print(
                    "SUPPORT",
                    band,
                    len(group),
                    sum(r["n"] for r in group),
                    sum("background" in r["rms"] for r in group),
                    sum("long" in r["rms"] for r in group),
                )
            if name != "all" and band not in ("whole", "five"):
                continue
            for sub, cut in subset(group).items():
                if name != "all" and sub != "all":
                    continue
                for method, ref in aliases.items():
                    vals = metric([r["rms"] for r in cut], method, ref)
                    if vals:
                        print(name, band, sub, method, ref, *vals)
    for c in dates:
        for band in ("whole", "five"):
            subset1 = [r for r in core if r["band"] == band and r["issue"] == c]
            for group, regs in subset(subset1).items():
                if group not in ("all", "PCT", "MAL") or not regs:
                    continue
                print(
                    "START",
                    c,
                    band,
                    group,
                    "basic→product",
                    metric([r["rms"] for r in regs], "product", "basic"),
                    "travel→combined",
                    metric([r["rms"] for r in regs], "combined", "travel"),
                )
    for band in ("whole", "five"):
        for name, ref in (
            ("product", "basic"),
            ("combined", "travel"),
            ("uniform", "tied"),
        ):
            group = [v for v in core if v["band"] == band and name in v["rms"]]
            for by in ("issue", "index"):
                pairs = [
                    [v["rms"][name] - v["rms"][ref] for v in group if v[by] != key]
                    for key in {v[by] for v in group}
                ]
                print(
                    "OMIT",
                    band,
                    name,
                    by,
                    min(avg(z) for z in pairs),
                    max(avg(z) for z in pairs),
                )
            differences = sorted(
                [
                    (
                        round(v["rms"][name] - v["rms"][ref], 2),
                        v["issue"],
                        catalog["stations"][v["index"]],
                    )
                    for v in group
                ]
            )
            print("RANGE", band, name, differences[:2], differences[-2:])


def sensitivity(core):
    print(
        "Delay and scale sensitivity over each shared treatment mask, then the four simultaneous hourly phases."
    )
    for part in ("variations", "hourly"):
        data = read(part)
        observed = {}
        for values in data["rows"]:
            row = dict(zip(data["header"], values, strict=True))
            key = row["issue"], row["index"], row["band"]
            if key in core:
                assert row["n"] == core[key]["n"]
            by = observed.setdefault(row["cut"], {})
            assert key not in by
            by[key] = {k: x for k, x in row.items() if x is not None}
        for band in ("whole", "five"):
            for cut, d in observed.items():
                group = [r for x, r in d.items() if x[2] == band]
                methods = [
                    ("product", "basic"),
                    ("tied", "basic"),
                    ("productCenter", "product"),
                ]
                if part == "variations":
                    methods = [
                        ("product", "basic"),
                        ("combined", "travel"),
                        ("uniform", "tied"),
                    ]
                for method, ref in methods:
                    result = metric(group, method, ref)
                    if result:
                        print("STRESS", cut, band, method, ref, *result)
            if part == "hourly":
                common = [
                    r
                    for key, r in core.items()
                    if key[2] == band and all(key in d for d in observed.values())
                ]
                print(
                    "Four phase matches for each dense station. Columns are phase, count, RMS on hold, mean, basic, product, residual center, product wins vs hold and basic."
                )
                for name, sel in subset(common).items():
                    if name not in ("all", "MAL", "PCT"):
                        continue
                    for tag in ("dense", *observed.keys()):
                        if tag == "dense":
                            p = [r["rms"] for r in sel]
                        else:
                            p = [
                                observed[tag][r["issue"], r["index"], band] for r in sel
                            ]
                        if not p:
                            continue
                        print(
                            "CLOCK",
                            band,
                            name,
                            tag,
                            len(p),
                            *(
                                avg([r[k] for r in p])
                                for k in (
                                    "hold",
                                    "mean",
                                    "basic",
                                    "product",
                                    "productCenter",
                                )
                            ),
                            sum(r["product"] < r["hold"] for r in p),
                            sum(r["product"] < r["basic"] for r in p),
                        )


def follow(core, catalog):
    controls = read("comparison")
    print(
        "Earlier method comparisons",
        len(controls["rows"]),
        "plus excluded",
        len(controls["excluded"]),
    )
    prior = []
    for c, j, b, v in controls["rows"]:
        seen = core[c, j, b]["rms"]
        for name in ("hold", "mean"):
            assert abs(seen[name] - v[name]) <= 0.0001
        prior.append({"issue": c, "index": j, "band": b, "rms": {**seen, **v}})
    for band in ("whole", "five", "week2", "d14"):
        for label in ("both", "2017", "2018"):
            q = [
                r["rms"]
                for r in prior
                if r["band"] == band
                and (label == "both" or r["issue"].startswith(label))
            ]
            for ref in ("normal", "normalfull", "four"):
                for tag in ("product", "longProduct", "tied", "compound", "combined"):
                    r = metric(q, tag, ref)
                    if r:
                        print("OLD", band, label, tag, ref, *r)
    previous = read("front")
    assert previous["denied"] == 32
    m = read("changes")
    motions = {}
    for c, j, band, n, r in m["rows"]:
        old = core[c, j, band]
        assert n == old["n"] and all(r[k] == old["rms"][k] for k in ("hold", "product"))
        motions[c, j, band] = dict(**old)
        motions[c, j, band]["rms"] = r
    assert motions.keys() == core.keys()
    for band in ("whole", "five", "week2", "d14"):
        full = [r for r in motions.values() if r["band"] == band]
        groups = subset(full)
        groups.update(
            {
                year: [v for v in full if v["issue"].startswith(year)]
                for year in ("2017", "2018")
            }
        )
        for key in ("all", "outer", "2017", "2018", "PCT", "MAL"):
            group = groups[key]
            for tag in (
                "traveling",
                "limited",
                "attenuate",
                "late",
                "agree",
                "reverse",
                "local",
                "rate",
                "fall",
            ):
                values = [r["rms"] for r in group]
                z = metric(values, tag, "product")
                if z:
                    print("FRONT", band, key, tag, *z)
            if key != "all":
                continue
            for tag in ("traveling", "agree", "attenuate"):
                averages = []
                for c in catalog["cases"]:
                    sample = [r["rms"] for r in group if r["issue"] != c]
                    averages.append(avg([r[tag] - r["product"] for r in sample]))
                print("WITHOUT", band, tag, min(averages), max(averages))
        for r in groups["PCT"]:
            print(
                "ATPORT",
                band,
                r["issue"],
                *[
                    round(r["rms"][k], 2)
                    for k in (
                        "hold",
                        "product",
                        "traveling",
                        "attenuate",
                        "limited",
                        "late",
                        "agree",
                        "reverse",
                        "rate",
                    )
                ],
            )
    sensitivity = read("front-delay")
    delay = {}
    for raw in sensitivity["rows"]:
        r = dict(zip(sensitivity["header"], raw, strict=True))
        delay.setdefault((r["band"], r["cut"]), []).append(r)
    for (b, c), part in delay.items():
        for tag in ("traveling", "agree", "limited", "fall"):
            print("LAG", b, c, tag, *metric(part, tag, "product"))


def extra(core):
    delays = read("variations")
    print("Impact of separate level and product corrections on the same background.")
    groups = {}
    for raw in delays["rows"]:
        r = dict(zip(delays["header"], raw, strict=True))
        groups.setdefault((r["cut"], r["band"]), []).append(
            {k: v for k, v in r.items() if v is not None}
        )
    for (cut, band), g in groups.items():
        print("RESTORE", band, cut, *metric(g, "compound", "travel"))
    for band in ("whole", "five", "week2", "d14"):
        matched = [
            v for v in core.values() if v["band"] == band and "compound" in v["rms"]
        ]
        for tag in (
            "basic",
            "product",
            "longProduct",
            "tied",
            "mean",
            "fade",
            "compound",
            "travel",
            "combined",
        ):
            print(
                "COMMON", band, tag, *metric([v["rms"] for v in matched], tag, "travel")
            )
        for ref in ("issue", "index"):
            diff = []
            for omit in {v[ref] for v in matched}:
                trials = [r["rms"] for r in matched if r[ref] != omit]
                diff.append(avg([r["compound"] - r["travel"] for r in trials]))
            print("REMOVE", band, ref, min(diff), max(diff))


def balance(core, catalog, seals):
    global_vars = read("hourly")
    blocks = {}
    for r in global_vars["rows"]:
        d = dict(zip(global_vars["header"], r, strict=True))
        if d["band"] == "whole":
            blocks.setdefault((d["issue"], d["index"]), {})[d["cut"]] = d
    density = lambda c, j: seals["cases"][c]["full"]["sites"][j]["closing"] >= 75
    full = {(c, j) for c, j, b in core if b == "whole"}
    matched = {k for k in full if len(blocks.get(k, {})) == 4}
    strict = {k for k in full if density(*k)}
    print(
        "Sparse coverage. Original, passing 75, matched phases, matched passing 75, extra, not in earlier 75"
    )
    print(
        "COUNT",
        len(full),
        len(strict),
        len(matched),
        len(matched & strict),
        len(matched - strict),
        len(matched - full),
    )
    for tag in ("phase0", "phase1", "phase2", "phase3"):
        take = {k for k, v in blocks.items() if tag in v}
        assert all(r[tag]["n"] >= 24 for k, r in blocks.items() if k in take)
        print(
            "COVERAGE",
            tag,
            len(take),
            "recovered with sparse rules",
            len(take - strict),
        )
        group = [blocks[k][tag] for k in sorted(matched & strict)]
        print("CLOSED", tag, *metric(group, "product", "basic"))
    print(
        "CLOSED original",
        *metric(
            [core[c, j, "whole"]["rms"] for c, j in sorted(strict & matched)],
            "product",
            "basic",
        ),
    )
    ex = {}
    for c, j, b, value in read("comparison")["rows"]:
        assert value["n"] >= BANDS[b] * 0.8
        ex.setdefault(b, []).append(value["n"])
    for b, count in ex.items():
        print("OLD-SUPPORT", b, len(count), sum(count), min(count))
    front = read("changes")
    for band in ("five", "whole"):
        cases = [(c, j, v) for c, j, b, n, v in front["rows"] if b == band and j != 5]
        for key in ("traveling", "limited", "reverse"):
            z = sorted(
                [
                    (round(v[key] - v["product"], 3), c, catalog["stations"][j])
                    for c, j, v in cases
                ]
            )
            print("FRONT-EXTREMES", band, key, "beyond Port Chicago", z[:3], z[-3:])
    for c, z in read("cycles").items():
        h = z["PCT"]
        if h["motion"]:
            print(
                "PATH",
                c,
                h["motion"].get("neighbor"),
                "level,rate,previous and successive 25h averages",
                round(h["motion"]["level"], 2),
                round(h["motion"]["rate"], 2),
                h["previous"][-1][-1],
                [r[1] for r in h["targets"]],
            )
    # Recover sums of squared errors to rounding precision. The smaller
    # band is a strict subset with exactly the same measurement mask.
    tails = []
    for (c, j, b), v in core.items():
        if b != "whole" or (c, j, "five") not in core:
            continue
        row = core[c, j, "five"]
        if v["n"] - row["n"] < 24:
            continue
        q = {}
        for key, rms in v["rms"].items():
            ss = (rms**2 * v["n"] - row["rms"][key] ** 2 * row["n"]) / (
                v["n"] - row["n"]
            )
            q[key] = math.sqrt(max(ss, 0))
        tails.append(q)
    for t, ref in (
        ("product", "basic"),
        ("compound", "travel"),
        ("combined", "travel"),
        ("longProduct", "long"),
    ):
        print("DAYS6-14", t, ref, *metric(tails, t, ref))
    for band in ("five", "whole"):
        for tag in ("compound", "product"):
            rows = {
                (c, j): r["rms"]
                for (c, j, b), r in core.items()
                if b == band and tag in r["rms"]
            }
            bins = {}
            data = read("variations")
            for line in data["rows"]:
                r = dict(zip(data["header"], line, strict=True))
                if r["band"] == band and r[tag] is not None:
                    bins.setdefault(r["cut"], {})[r["issue"], r["index"]] = r
            shared = sorted(set(rows).intersection(*bins.values()))
            copy = {"full": rows, **bins}
            for cut, store in copy.items():
                print(
                    "COMMONDELAY",
                    band,
                    tag,
                    cut,
                    *metric(
                        [store[k] for k in shared],
                        tag,
                        "travel" if tag == "compound" else "basic",
                    ),
                )


def horizon(core):
    control = {(c, j, b): x for c, j, b, x in read("comparison")["rows"]}
    trial = {(c, j, b): x for c, j, b, n, x in read("handoff")["rows"]}
    assert control.keys() == trial.keys()
    for (c, j, b), v in trial.items():
        assert abs(v["wide"] - control[c, j, b]["normalfull"]) < 0.0001
        assert v["compound"] == core[c, j, b]["rms"]["compound"]
        if b == "five":
            assert v["cut"] == v["compound"] == v["slow"]
        if b in ("week2", "d14"):
            assert v["cut"] == v["wide"]
    for band in ("whole", "five", "week2", "d14"):
        q = {(c, j): v for (c, j, b), v in trial.items() if b == band}
        for name in ["both", "2017", "2018", *sorted({c for c, j in q})]:
            vals = [
                v for (c, j), v in q.items() if name == "both" or c.startswith(name)
            ]
            for tag in ("compound", "fade", "slow", "cut", "half", "quick", "reverse"):
                print("BLEND", band, name, tag, *metric(vals, tag, "wide"))
        if band == "whole":
            for tag in ("fade", "slow", "cut", "half", "quick", "reverse"):
                for ref in ("compound", "wide"):
                    for index in (0, 1):
                        drops = [
                            avg(
                                [
                                    v[tag] - v[ref]
                                    for k, v in q.items()
                                    if k[index] != omit
                                ]
                            )
                            for omit in {k[index] for k in q}
                        ]
                        print(
                            "DROP",
                            tag,
                            ref,
                            ("issue", "site")[index],
                            min(drops),
                            max(drops),
                        )
    sites = read("catalog")["stations"]
    for tag in ("fade", "cut", "half"):
        gains = sorted(
            (round(v[tag] - v["wide"], 2), c, sites[j])
            for (c, j, b), v in trial.items()
            if b == "whole"
        )
        print("DIFFERENCE", tag, gains[:3], gains[-3:])


def main():
    catalog, seals = identity()
    dat = read("review")
    rows = dat["rows"]
    core = {(v["issue"], v["index"], v["band"]): v for v in rows}
    assert len(rows) == len(core)
    assert sum(v["band"] == "whole" for v in rows) + len(dat["gaps"]) == 43 * 8
    for v in rows:
        assert 24 <= v["n"] <= BANDS[v["band"]]
        assert v["hours"] <= v["n"] <= 4 * v["hours"]
        x = v["rms"]
        assert all(math.isfinite(z) and z >= 0 for z in x.values())
        assert all(z in x for z in ("product", "tied", "basic", "hold", "mean"))
    for c, j, band, values in read("bias")["rows"]:
        for k, b in values.items():
            assert abs(b) <= core[c, j, band]["rms"][k] + 0.00001
    print(
        "Earlier nominal support with median reporting interval of 45 to 60 minutes",
        sum(
            1
            for c in seals["cases"].values()
            for r in c["full"]["sites"]
            if r["accepted"] and r["median"] is not None and 45 <= r["median"] <= 60
        ),
    )
    tables(rows, catalog)
    sensitivity(core)
    follow(core, catalog)
    extra(core)
    balance(core, catalog, seals)
    horizon(core)


if __name__ == "__main__":
    main()
