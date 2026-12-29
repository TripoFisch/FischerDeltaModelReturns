"""Rebuild the study tables from the compact evidence, using only Python."""

import hashlib
import json
import statistics
from pathlib import Path


def read(k):
    return json.loads(Path(k + ".json").read_text(encoding="utf-8"))


def avg(values):
    return statistics.fmean(values)


def val(values):
    return round(avg(values), 2)


def numbers(rows, keys):
    return [val(r["rms"][k] for r in rows) for k in keys]


def win(rows, k, base, eps=0):
    return sum(r["rms"][k] < (1 - eps) * r["rms"][base] for r in rows)


def bigger(rows, k, base):
    return sum(r["rms"][k] > 1.05 * r["rms"][base] for r in rows)


def compare(rows, keys, targets):
    for k in keys:
        print(
            k,
            val(r["rms"][k] for r in rows),
            *(str(win(rows, k, t)) + "/" + str(bigger(rows, k, t)) for t in targets),
        )


def signed():
    n = 0
    for receipt in sorted(Path(".").glob("*.sha256")):
        for line in receipt.read_text().splitlines():
            check, f = line.split("  ")
            assert Path(f).name == f
            data = Path(f).read_bytes().replace(b"\r\n", b"\n")
            assert hashlib.sha256(data).hexdigest() == check, f
            n += 1
    print("Verified checksums", n)


def include(s, band, g, primary=True, full=True):
    return [
        r
        for r in s
        if r["case"] in g
        and r["band"] == band
        and (not primary or r["dense"])
        and (not full or r["full"])
    ]


def main():
    signed()
    cases = read("archive")["cases"]
    stations = read("archive")["stations"]
    fit = read("fitted")
    assert fit["denied"] == 3 * len(cases) == 39
    dates = sorted(cases, key=lambda c: cases[c]["issue"])
    groups = {
        k: [c for c in dates if cases[c]["group"] == k]
        for k in ("early", "calendar", "recent")
    }
    assert list(map(len, groups.values())) == [4, 3, 6]
    paired = read("paired")
    s = paired["rows"]
    print("Replicated:", paired["validation"])
    print(
        "Support",
        len(cases),
        len(stations),
        len(s),
        sum(r.get("historical", False) for r in s),
        len(read("sensitivity")["rows"]),
    )
    fields = [
        "hold",
        "mean",
        "basic",
        "direct",
        "wide",
        "compound",
        "fade",
        "slow",
        "cut",
        "half",
        "quick",
        "reverse",
        "span",
        "retained",
        "turn",
        "other",
        "test2",
        "test3",
        "phase",
        "median",
        "misplaced",
        "local",
        "level",
        "persistent",
    ]
    refs = ["wide", "compound", "hold", "fade"]
    print("Whole-period mean RMS by case. Fields", *fields[:8])
    for c in dates:
        f = fit["cases"][c]["full"]["sites"]
        block = include(s, "whole", [c])
        print(
            c,
            "inputs-outputs",
            sum(d["strict"] for d in f),
            len(block),
            "period21/28",
            *[sum(d.get(k, False) for d in f) for k in ("long21", "long28")],
            "rms",
            numbers(block, fields[:8]) if block else None,
            "fade-better",
            *[win(block, "fade", i) for i in refs[:-1]],
        )
    bands = ["whole", "five", "next", "week2", "d14"]
    for k, g in groups.items():
        for b in bands:
            rows = include(s, b, g)
            print("Methods", k, b, len(rows), "wins/losses above 5% vs", *refs)
            compare(rows, fields, refs)
    for date in dates:
        for b in ("whole", "five"):
            q = [r for r in include(s, b, [date], False, False) if r["index"] == 5]
            if q:
                r = q[0]
                print(
                    "Port",
                    date,
                    b,
                    r["n"],
                    r["dense"],
                    r["hourly"],
                    r["full"],
                    *[
                        f"{k}={v:.1f}"
                        for k, v in r["rms"].items()
                        if k
                        in (
                            "hold",
                            "wide",
                            "compound",
                            "fade",
                            "slow",
                            "phase",
                            "direct",
                            "persistent",
                            "base",
                            "qual",
                            "archive",
                            "point",
                        )
                    ],
                )
    validate(s, cases, groups, fit)
    omits(s, groups, stations)
    stresses(s, fit, groups)
    intervals(groups, cases, fit)
    broader(s, groups, stations, fit)
    withdrawal(s, cases, stations)
    extra(s, groups, stations)
    handover(s, groups, stations)


def handover(s, groups, stations):
    ix = {(r["case"], r["index"], r["band"]): r for r in s}
    clocks = read("clock")
    signals = read("split")
    assert len(clocks) == 13 and len(signals) == 6
    for k in ("smooth", "gradual", "jump"):
        z = [
            (v, c, stations[i])
            for c, x in clocks.items()
            for i, v in enumerate(x["switches"][k]["transition"])
            if v is not None
        ]
        print(
            "Switch",
            k,
            "weight",
            max(x["switches"][k]["peak"] for x in clocks.values()),
            "median",
            statistics.median(v for v, c, i in z),
            "max",
            max(z),
        )
    out = read("handover")["rows"]
    for group, g in groups.items():
        for kind in ("clock", "split"):
            if kind == "split" and group != "recent":
                continue
            cases = []
            for tag, c, j, b, n, rms in out:
                if c not in g or tag != kind:
                    continue
                r = ix[c, j, b]
                assert r["n"] == n
                if b == "five":
                    assert abs(rms["smooth"] - rms["normal"]) < 1.0e-4
                cases.append({**r, "rms": {**r["rms"], **rms}})
            for b in ("whole", "five", "next", "week2", "d14"):
                rows = include(cases, b, g, False)
                for label, v in (
                    ("all", rows),
                    ("port", [r for r in rows if r["index"] == 5]),
                    ("qual", [r for r in rows if "qual" in r["rms"]]),
                ):
                    if not v:
                        continue
                    keys = [
                        "hold",
                        "normal",
                        "direct",
                        "smooth",
                        "jump",
                        "gradual",
                        "equal",
                        "wrong",
                    ]
                    comparisons = ["hold", "normal", "direct"]
                    if label == "qual":
                        keys.append("qual")
                        comparisons.append("qual")
                    print(
                        "Handoff",
                        group,
                        kind,
                        b,
                        label,
                        len(v),
                        numbers(v, keys),
                        *[
                            str(win(v, "smooth", k)) + "/" + str(bigger(v, "smooth", k))
                            for k in comparisons
                        ],
                    )
                if b != "whole":
                    continue
                for baseline in ("normal", "direct"):
                    for key in ("case", "index"):
                        differences = []
                        for left in sorted({r[key] for r in rows}):
                            z = val(
                                r["rms"]["smooth"] - r["rms"][baseline]
                                for r in rows
                                if r[key] != left
                            )
                            differences.append(
                                (z, stations[left] if key == "index" else left)
                            )
                        print(
                            "Handoff omissions",
                            group,
                            kind,
                            baseline,
                            key,
                            len(differences),
                            sum(v[0] < 0 for v in differences),
                            min(differences),
                            max(differences),
                        )


def omits(s, groups, stations):
    for group, g in groups.items():
        for b in ("whole", "five"):
            rows = include(s, b, g)
            print(
                "Distribution",
                group,
                b,
                "fade compared with hold, wide, compound, direct",
            )
            for k in ("hold", "wide", "compound", "direct"):
                diffs = []
                for r in rows:
                    p = r["rms"]
                    diffs.append((p["fade"] - p[k], r["case"], stations[r["index"]]))
                print(
                    "delta",
                    k,
                    round(statistics.median(d[0] for d in diffs), 3),
                    "best",
                    min(diffs),
                    "worst",
                    max(diffs),
                )
                for name, key in [("start", "case"), ("gauge", "index")]:
                    groupset = {r[key] for r in rows}
                    changes = []
                    for left in sorted(groupset):
                        kept = [r for r in rows if r[key] != left]
                        if not kept:
                            continue
                        z = val(r["rms"]["fade"] - r["rms"][k] for r in kept)
                        changes.append((z, stations[left] if key == "index" else left))
                    print(
                        "omission",
                        name,
                        k,
                        len(changes),
                        sum(z[0] < 0 for z in changes),
                        min(changes),
                        max(changes),
                    )
            grouping = {
                "port": [r for r in rows if r["index"] == 5],
                "focal": [r for r in rows if r["index"] in [2, 3, 4, 6, 7, 8, 9]],
                "outside": [r for r in rows if r["index"] not in range(2, 10)],
            }
            for month in sorted({c[5:7] for c in g if c.startswith("20")}):
                grouping[month] = [r for r in rows if r["case"][5:7] == month]
            for c in g:
                grouping[c] = [r for r in rows if r["case"] == c]
            for label, setrows in grouping.items():
                if setrows:
                    print(
                        "Group",
                        group,
                        b,
                        label,
                        len(setrows),
                        numbers(
                            setrows,
                            [
                                "hold",
                                "wide",
                                "compound",
                                "direct",
                                "fade",
                                "span",
                                "retained",
                            ],
                        ),
                        win(setrows, "fade", "hold"),
                        win(setrows, "fade", "wide"),
                    )


def stresses(s, fit, groups):
    sens = read("sensitivity")
    index = {(r["case"], r["index"], r["band"]): r for r in s}
    for group, dates in groups.items():
        for b in ("whole", "five"):
            base = include(s, b, dates)
            ts = [fit["cases"][r["case"]]["full"]["sites"][r["index"]] for r in base]
            print(
                "Decisions",
                group,
                b,
                len(base),
                *[
                    sum(p.get(k, False) for p in ts)
                    for k in ("suppress", "turned", "supported")
                ],
                sum(p["tests"] == 2 for p in ts),
                "max-offset-step",
                round(max(abs(p["offset"] - p["matched"]) for p in ts), 2),
            )
            for cut in ["omit", "six", "day", "low", "high", "last", "utc7", "vintage"]:
                pairs = []
                for c, j, band, n, k, *test in sens["rows"]:
                    if c not in dates or band != b or cut != k:
                        continue
                    r = index[c, j, b]
                    if r["dense"]:
                        assert r["n"] == n and r["full"]
                        pairs.append((r, {"rms": dict(zip(sens["columns"][5:], test))}))
                if not pairs:
                    continue
                orig, changed = zip(*pairs)
                if cut == "vintage":
                    assert all(a["rms"]["fade"] == x["rms"]["fade"] for a, x in pairs)
                print(
                    "Challenge",
                    group,
                    b,
                    cut,
                    len(pairs),
                    numbers(orig, ["fade"]),
                    numbers(
                        changed,
                        [
                            "hold",
                            "wide",
                            "compound",
                            "fade",
                            "span",
                            "retained",
                            "turn",
                            "test2",
                            "test3",
                            "phase",
                        ],
                    ),
                    win(changed, "fade", "hold"),
                )


def intervals(groups, cases, fit):
    doc = read("intervals")
    bounds = read("limits")
    assert list(bounds["dates"]) == groups["early"]
    assert len(bounds["rows"]) == 112
    assert len({tuple(r[:3]) for r in doc["rows"]}) == len(doc["rows"])
    days = {}
    for c, j, d, n, *tests in doc["rows"]:
        assert n >= 0.8 * min(96, cases[c]["n"] - 96 * (d - 1))
        assert fit["cases"][c]["full"]["sites"][j]["strict"]
        for a, b, width, score in tests:
            assert a + b <= n and score >= width >= 0
        days[c, j, d] = [n, tests]

    def line(s):
        n = len(s)
        if not n:
            return []
        stats = []
        for i, label in enumerate(doc["columns"][4:]):
            lo, hi, width, score = zip(
                *[
                    (r[i][0] / w * 100, r[i][1] / w * 100, r[i][2], r[i][3])
                    for w, r in s
                ]
            )
            stats.append(
                [
                    val([100 - avg(lo) - avg(hi)]),
                    val(lo),
                    val(hi),
                    val(width),
                    val(score),
                ]
            )
        return stats

    print(
        "Interval entries are %, below %, above %, width and interval score",
        *doc["columns"][4:],
    )
    for group, dates in groups.items():
        for focus in ("region", "port"):
            for b, start, stop in (
                ("whole", 1, 14),
                ("five", 1, 5),
                ("next", 6, 14),
                ("d14", 14, 14),
            ):
                block = [
                    v
                    for (c, j, d), v in days.items()
                    if c in dates
                    and start <= d <= stop
                    and (focus == "region" or j == 5)
                ]
                print("Interval", group, focus, b, len(block), *line(block))
        for c in dates:
            block = [v for (q, j, d), v in days.items() if c == q]
            print("Daily calibration", c, len(block), *line(block)[:2])


def broader(s, groups, stations, fit):
    ix = {(r["case"], r["index"], r["band"]): r for r in s}
    expanded = read("expanded")
    assert expanded["controls"] == 917
    assert len(ix) == len(expanded["rows"])
    for c, j, b, n, data in expanded["rows"]:
        r = ix[c, j, b]
        assert r["n"] == n
        r["added"] = data
    agree = ["agree", "unscaled", "reverse", "shift", "steady", "balanced", "median"]
    for k, g in groups.items():
        for b in ("whole", "five", "week2", "d14"):
            rows = include(s, b, g)
            for r in rows:
                r["rms"].update({a: r["added"][a] for a in agree})
            print("Agreement", k, b, len(rows), "wins/losses vs long fade hold")
            compare(rows, agree, ["wide", "fade", "hold"])
            for label in ("dense", "hourly"):
                marked = [r for r in include(s, b, g, False) if label in r["added"]]
                mixed = [{"rms": {**r["rms"], **r["added"]}} for r in marked]
                alternatives = [label + v for v in ("", "_simple", "_still", "_half")]
                print(
                    "Extension",
                    k,
                    b,
                    label,
                    len(marked),
                    sum(not r[label] for r in marked),
                    numbers(mixed, ["hold", "direct", *alternatives]),
                    win(mixed, label, "direct"),
                    win(mixed, label, "hold"),
                )
    trans = groups["recent"]
    for b in ("whole", "five", "week2", "d14"):
        for strict in (True, False):
            possible = include(s, b, trans, False, strict)
            for label in ("dense", "hourly"):
                hy = [
                    label + "_" + v
                    for v in (
                        "feed",
                        "partial",
                        "reverse",
                        "level",
                        "tide",
                        "mean",
                        "median",
                    )
                ]
                modes = {
                    "transition": [r for r in possible if r[label]],
                    "including-fallback": [r for r in possible if label in r["added"]],
                }
                for name, records in modes.items():
                    eligible = [r for r in records if "archive" in r["rms"]]
                    for tag, rows in [
                        ("all", eligible),
                        ("qual", [r for r in eligible if "qual" in r["rms"]]),
                        ("core", [r for r in eligible if r.get("core")]),
                        ("pct", [r for r in eligible if r["index"] == 5]),
                    ]:
                        if not rows:
                            continue
                        mixed = [{"rms": {**r["rms"], **r["added"]}} for r in rows]
                        keys = [
                            "hold",
                            "archive",
                            "base",
                            "hydro",
                            "direct",
                            label,
                            *hy,
                        ]
                        if tag in ("core", "qual"):
                            keys += ["qual"]
                        print(
                            "Hydraulic",
                            b,
                            "80" if strict else "24",
                            label,
                            name,
                            tag,
                            len(rows),
                            numbers(mixed, keys),
                            "wins vs held raw hydro",
                            *[win(mixed, label, x) for x in ("hold", "base", "hydro")],
                            "qual wins",
                            win(mixed, label, "qual") if "qual" in keys else None,
                        )
                        if not (
                            strict and name == "including-fallback" and label == "dense"
                        ):
                            continue
                        print(
                            "Relative", b, tag, "wins and losses vs hold raw fade gauge"
                        )
                        compare(mixed, hy, ["hold", "base", "hydro", label])
                        if tag == "all":
                            for h in hy:
                                pairs = [
                                    (
                                        round(u["rms"][h] - u["rms"]["hydro"], 2),
                                        r["case"],
                                        stations[r["index"]],
                                    )
                                    for u, r in zip(mixed, rows)
                                ]
                                print("Hydro extremes", b, h, min(pairs), max(pairs))
    for c in trans:
        rr = [r for r in include(s, "whole", [c], False, False) if r["index"] == 5]
        if rr:
            r = rr[0]
            print(
                "Chicago",
                c,
                r["n"],
                r["full"],
                r["dense"],
                {
                    k: round(v, 2)
                    for k, v in {**r["rms"], **r["added"]}.items()
                    if k
                    in [
                        "archive",
                        "direct",
                        "base",
                        "hydro",
                        "dense",
                        "dense_mean",
                        "dense_level",
                        "dense_feed",
                        "dense_median",
                        "wide",
                        "fade",
                        "qual",
                    ]
                },
            )
    cond = read("conditional")["cases"]
    print(
        "Hydraulic negative clips",
        {
            k: sum(sum(v["stats"]["clips"][k]) for v in cond.values())
            for k in cond[trans[0]]["stats"]["clips"]
        },
    )
    print(
        "Archived solver hold comparison",
        sum(r.get("same_hold", False) for r in s),
        sum("same_hold" in r for r in s),
    )


def withdrawal(s, cases, stations):
    wr = read("withdrawal")
    removed = read("removed")
    assert removed["checked"] == 892
    ix = {(r["case"], r["index"], r["band"]): r for r in s}
    vals = {}
    for c, j, b, n, tag, score in removed["rows"]:
        assert n == ix[c, j, b]["n"]
        vals.setdefault(tag, {})[c, j, b] = score
    for c, f in wr.items():
        assert sum(f["per_station"]) == cases[c]["overlap"]["borrowed"]
        if sum(f["per_station"]):
            print(
                "Previous coverage retained at",
                c,
                {stations[j]: n for j, n in enumerate(f["per_station"]) if n},
            )
    for b in ("whole", "five"):
        for label in ("dense", "hourly"):
            for strict in (False, True):

                def active(tag, b=b, label=label, strict=strict):
                    return {
                        k: r
                        for k, r in vals[tag].items()
                        if k[-1] == b and label in r and (not strict or ix[k]["full"])
                    }

                a = active("asStored")
                for tag in ("latest", "seven", "p0", "p1", "p2", "p3"):
                    q = active(tag)
                    shared = sorted(a.keys() & q.keys())
                    if not shared:
                        continue
                    print(
                        "Withdrawal",
                        b,
                        label,
                        "80" if strict else "24",
                        tag,
                        len(a),
                        len(q),
                        len(shared),
                        val(a[k][label] for k in shared),
                        val(q[k][label] for k in shared),
                        val(q[k]["hold"] for k in shared),
                        sum(q[k][label] < a[k][label] for k in shared),
                    )
                    if tag == "latest":
                        print(
                            "Removed",
                            b,
                            label,
                            strict,
                            [
                                (c, stations[j])
                                for c, j, h in sorted(a.keys() - q.keys())
                            ],
                        )
                        for region, ids in [
                            ("port", {5}),
                            ("mallard", {11}),
                            ("core", {2, 3, 6, 8, 9}),
                        ]:
                            z = [k for k in shared if k[0] == "nov19" and k[1] in ids]
                            if z:
                                print(
                                    "Latest",
                                    b,
                                    label,
                                    strict,
                                    region,
                                    len(z),
                                    val(a[k][label] for k in z),
                                    val(q[k][label] for k in z),
                                )


def validate(s, cases, groups, fit):
    for c, z in cases.items():
        assert len(z["count"]) == 43
        assert z["n"] == (1328 if c == "nov19" else 1344)
        tests = fit["cases"][c]
        assert tests["full"]["cutoff"] == z["issue"]
        assert len(tests) == (9 if c in groups["recent"] else 8)
        for k, q in tests.items():
            assert (
                q["cutoff"]
                == z["issue"]
                - 900 * {"six": 24, "day": 96, "omit": 1}.get(k, 0)
                + q["shift"]
            )
            assert len(q["hash"]) == 64
        if c in groups["recent"]:
            assert not z["overlap"]["different"]
    for r in s:
        c, j, n = r["case"], r["index"], r["n"]
        assert n >= 24 and 0 <= j < 43
        q = fit["cases"][c]["full"]["sites"][j]
        assert r["dense"] == q["strict"] and r["hourly"] == q["relaxed"]
        if r["band"] == "whole":
            assert n == cases[c]["count"][j]
            assert r["full"] == (n >= 0.8 * cases[c]["n"])
        if "fade" in r["rms"]:
            assert r["dense"] or r["hourly"]
        if "qual" in r["rms"]:
            assert (
                c in ("oct03", "oct18", "nov02")
                and j in [2, 3, 4, 5, 6, 8, 9]
                and r["core"] == (j in [2, 3, 6, 8, 9])
            )
    cases26 = [cases[c] for c in groups["recent"]]
    print(
        "Overlaps",
        sum(c["overlap"]["repeated"] for c in cases26),
        sum(c["overlap"]["borrowed"] for c in cases26),
    )
    print(
        "Calibration counts",
        sum(r["sources"]["flags"]["clear"] for r in cases.values() if "sources" in r),
        sum(
            r["sources"]["flags"]["not_positive"]
            for r in cases.values()
            if "sources" in r
        ),
    )


def mixture(s, groups, stations):
    mix = read("mixture")
    assert mix["checked"] == 494
    ix = {(r["case"], r["index"], r["band"]): r for r in s}
    rows = []
    for c, j, b, n, p, terms in mix["rows"]:
        ref = ix[c, j, b]
        assert ref["n"] == n
        if "newmix" in p:
            assert p["newmix"] == ref["added"]["dense_mean"]
            for k in ("gauge", "hydraulic", "newmix"):
                u, v = terms[k]
                assert abs((u * u + v * v) ** 0.5 - p[k]) < 0.0001
            assert (
                abs(
                    (p["gauge"] ** 2 + p["hydraulic"] ** 2) / 2.0
                    - terms["bonus"]
                    - p["newmix"] ** 2
                )
                < 0.1
            )
        assert ref["added"]["hydro"] == p["hydraulic"]
        rows.append({**ref, "rms": {**ref["rms"], **p}, "terms": terms})
    primary = [
        "hold",
        "archive",
        "base",
        "hydraulic",
        "prior",
        "previous",
        "gauge",
        "weekly",
        "newmix",
        "combined",
        "three",
    ]
    dates = groups["recent"]
    for b in ("whole", "five", "week2", "d14"):
        for strict in (True, False):
            supported = [
                r
                for r in include(rows, b, dates, False, strict)
                if "archive" in r["rms"]
            ]
            mixed = [
                r for r in supported if "newmix" in r["rms"] and "previous" in r["rms"]
            ]
            period = "80" if strict else "24"
            print(
                "All",
                b,
                period,
                len(supported),
                numbers(
                    supported, ["archive", "base", "hydraulic", "formerly", "fallback"]
                ),
                win(supported, "fallback", "hydraulic"),
                win(supported, "fallback", "formerly"),
            )
            groupset = {
                "all": mixed,
                "port": [r for r in mixed if r["index"] == 5],
                "qual": [r for r in mixed if "qual" in r["rms"]],
                "core": [r for r in mixed if r.get("core")],
                "other": [r for r in mixed if r["case"] in ("aug19", "sep03", "nov19")],
                "initial": [
                    r for r in mixed if r["case"] in ("oct03", "oct18", "nov02")
                ],
            }
            groupset.update({c: [r for r in mixed if r["case"] == c] for c in dates})
            for name, sample in groupset.items():
                if not sample:
                    continue
                ext = ["qual"] if name in ("qual", "core") else []
                print(
                    "Mix",
                    b,
                    period,
                    name,
                    len(sample),
                    numbers(sample, primary + ext),
                    *[
                        str(win(sample, "newmix", k))
                        + "/"
                        + str(bigger(sample, "newmix", k))
                        for k in ["hydraulic", "previous", "weekly", "hold", *ext]
                    ],
                )
            if strict and b in ("whole", "five"):
                for comp in ("hydraulic", "previous", "weekly", "gauge"):
                    for key in ("case", "index"):
                        changes = []
                        for left in sorted({r[key] for r in mixed}):
                            z = val(
                                r["rms"]["newmix"] - r["rms"][comp]
                                for r in mixed
                                if r[key] != left
                            )
                            changes.append(
                                (z, stations[left] if key == "index" else left)
                            )
                        print(
                            "Mixed omissions",
                            b,
                            comp,
                            key,
                            len(changes),
                            sum(v[0] < 0 for v in changes),
                            min(changes),
                            max(changes),
                        )
                print(
                    "Average absolute bias and varying RMS",
                    b,
                    *[
                        (
                            k,
                            val(abs(r["terms"][k][0]) for r in mixed),
                            val(r["terms"][k][1] for r in mixed),
                        )
                        for k in ("hydraulic", "gauge", "newmix")
                    ],
                    "opposite bias",
                    sum(
                        r["terms"]["hydraulic"][0] * r["terms"]["gauge"][0] < 0
                        for r in mixed
                    ),
                    len(mixed),
                )
    for r in rows:
        if (
            r["index"] == 5
            and r["band"] in ("whole", "five")
            and "previous" in r["rms"]
            and "newmix" in r["rms"]
        ):
            print("Port prior", r["case"], r["band"], numbers([r], primary))


def spreads(groups):
    base = read("intervals")
    doc = read("coverage")
    assert len(doc["rows"]) == len(base["rows"])
    assert all(x[:5] == y[:5] for x, y in zip(base["rows"], doc["rows"]))
    assert read("scales")["denied"] == 39
    for k, g in groups.items():
        for b, lo, hi in (("whole", 1, 14), ("five", 1, 5), ("next", 6, 14)):
            for tag in ["region", "port", *g]:
                block = [
                    (n, q)
                    for c, j, d, n, *q in doc["rows"]
                    if c in g
                    and lo <= d <= hi
                    and (tag == "region" or (tag == "port" and j == 5) or tag == c)
                ]
                if not block:
                    continue
                values = []
                for i, name in enumerate(doc["columns"][4:]):
                    lower, upper, width, score = zip(
                        *[
                            (v[i][0] / n * 100, v[i][1] / n * 100, v[i][2], v[i][3])
                            for n, v in block
                        ]
                    )
                    values.append(
                        [
                            round(100 - avg(lower) - avg(upper), 2),
                            val(lower),
                            val(upper),
                            val(width),
                            val(score),
                        ]
                    )
                print("Scale", k, b, tag, len(block), *values)


def extra(s, groups, stations):
    for g in groups.values():
        for b in ("whole", "five"):
            for x in [r for r in include(s, b, g) if r["index"] == 5]:
                row = read("fitted")["cases"][x["case"]]["full"]["sites"][5]
                print(
                    "Port turn",
                    x["case"],
                    b,
                    row["suppress"],
                    row["turned"],
                    row["tests"],
                    numbers(
                        [x],
                        ["fade", "span", "retained", "turn", "phase", "test2", "test3"],
                    ),
                )
            for r in include(s, b, g):
                assert "dense" in r["added"]
        for c in g:
            core = include(s, "whole", [c])
            print(
                "Full group",
                c,
                len(core),
                sum(r["n"] for r in core),
                win(core, "fade", "compound"),
                win(core, "fade", "hold"),
            )
    mixture(s, groups, stations)
    spreads(groups)


if __name__ == "__main__":
    main()
