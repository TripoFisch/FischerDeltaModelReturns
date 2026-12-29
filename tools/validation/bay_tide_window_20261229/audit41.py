"""Recalculate cited summaries from public tables. Python standard library only."""

import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from statistics import fmean


def raw(path):
    return Path(path).read_bytes().replace(b"\r\n", b"\n")


def table(path):
    rows = list(csv.DictReader(io.StringIO(raw(path + ".csv").decode())))
    return rows


def values(rows, field):
    return [float(r[field]) for r in rows]


def m(v):
    return round(fmean(v), 2)


def line(label, rows, fields):
    if rows:
        print(*label, len(rows), *[m(values(rows, f)) for f in fields])


def win(rows, k, ctrl):
    x, y = values(rows, k), values(rows, ctrl)
    better = sum(a < b - 0.00001 for a, b in zip(x, y))
    worse = sum(a > b + 0.00001 for a, b in zip(x, y))
    large = sum(a > 1.05 * b for a, b in zip(x, y))
    return f"{better}/{worse}/{large}"


def against(label, rows, keys, ctrl):
    if rows:
        print("vs", ctrl, *label, *[win(rows, k, ctrl) for k in keys])


def residual(rows, k):
    x = values(rows, k)
    return (
        m([abs(v) * 15 for v in x]),
        m([v * 15 for v in x]),
        m([100.0 * (abs(v) <= 4) for v in x]),
        m([100.0 * (abs(v) == 8) for v in x]),
    )


def timing(rows, cases):
    cols = list(rows[0])[6:]
    okay = [r for r in rows if r["status"] == "timed"]
    assert all(max(abs(int(r[k])) for k in cols) <= 8 for r in okay)
    print("Timing groups", dict(Counter(r["status"] for r in rows)))
    print("Block metrics in method order", *cols)
    for group in ("early", "calendar", "recent"):
        for horizon in (480, 1344):
            for name in ("all", "PCT"):
                block = [
                    r
                    for r in rows
                    if cases[r["case"]]["group"] == group
                    and int(r["end"]) <= horizon
                    and name in ("all", r["station"])
                ]
                good = [r for r in block if r["status"] == "timed"]
                if not good:
                    continue
                print(
                    "timed",
                    group,
                    horizon,
                    name,
                    len(good),
                    "/",
                    len(block),
                    *[residual(good, k)[0] for k in cols],
                )
                if horizon == 1344:
                    print(
                        "details",
                        group,
                        name,
                        *[f"{k}{residual(good, k)}" for k in cols[:3] + cols[6:7]],
                    )


def intervals(rows, cases):
    def trial(guesses, code):
        def val(k):
            return values(guesses, code + "_" + k)

        n = values(guesses, "n")
        low = 100 * fmean(a / b for a, b in zip(val("low"), n))
        high = 100 * fmean(a / b for a, b in zip(val("high"), n))
        assert low >= 0 and high >= 0 and low + high <= 100.000001
        return (
            round(100 - low - high, 2),
            round(low, 2),
            round(high, 2),
            m(val("width")),
            m(val("score")),
        )

    assert len({(r["case"], r["station"], r["day"], r["point"]) for r in rows}) == len(
        rows
    )
    print(
        "Coverage, low misses, high misses, width, score for weekly daily root pooled"
    )
    for group in ("calendar", "recent"):
        for name in ("all", "PCT"):
            for point in ("smooth", "hold"):
                src = [
                    r
                    for r in rows
                    if cases[r["case"]]["group"] == group
                    and name in ("all", r["station"])
                    and r["point"] == point
                ]
                for cut in ("all", "five", "d14"):
                    a = [
                        r
                        for r in src
                        if cut == "all"
                        or (
                            int(r["day"]) <= 5 if cut == "five" else int(r["day"]) == 14
                        )
                    ]
                    if a:
                        print(
                            "band",
                            group,
                            name,
                            point,
                            cut,
                            len(a),
                            *[
                                trial(a, k)
                                for k in ("weekly", "daily", "root", "pooled")
                            ],
                        )


def main():
    for h in ("point", "bounds", "labels"):
        for row in raw(h + ".sha256").decode().splitlines():
            sha, name = row.split()
            assert hashlib.sha256(raw(name)).hexdigest() == sha
    source = json.loads(raw("inputs.json"))
    cases = source["cases"]
    meters = json.loads(raw("sealed.json"))
    scores = table("scores")
    assert len(cases) == 13 and len(scores) == 13 * 43 * 4
    assert len({(r["case"], r["station"], r["band"]) for r in scores}) == len(scores)
    keep = []
    for r in scores:
        n = int(r["n"])
        assert 0 <= n <= int(r["slots"]) and r["station"] in source["stations"]
        assert bool(int(r["supported"])) == (
            r["station"] in meters[r["case"]]["meters"]
        )
        if n >= int(r["slots"]) * 0.8 and r["supported"] == "1":
            keep.append(r)
    print(
        "Counts",
        len(scores),
        len(keep),
        len([r for r in scores if r["supported"] == "0"]),
    )
    station = list(scores[0])[6:19]
    model = [
        "hold",
        "replay",
        "mix_hydro",
        "mix_smooth",
        "mix_gauge",
        "mix_quarter",
        "mix_model",
        "mix_echo",
        "mix_lag",
    ]
    print("Gauge fields", *station)
    print("Model fields", *model)
    print("Counts are wins, losses, losses over 5 percent")
    for group in ("early", "calendar", "recent"):
        part = [r for r in keep if cases[r["case"]]["group"] == group]
        for b in ("whole", "five", "week2", "d14"):
            block = [r for r in part if r["band"] == b]
            for name in ("all", "PCT"):
                rows = [r for r in block if name in ("all", r["station"])]
                line(["station", group, b, name], rows, station)
                if name == "all" and b in ("whole", "five"):
                    against([group, b], rows, station[3:], "smooth")
                    against([group, b], rows, station[2:], "hold")
                if group == "recent":
                    line(["model", b, name], rows, model)
                    if name == "all" and b in ("whole", "five"):
                        against(["mixed", b], rows, model[4:], "mix_smooth")
            if group == "recent":
                for label in ("seven", "five"):
                    rows = [
                        r
                        for r in block
                        if r["qual"] and (label == "seven" or r["core"] == "1")
                    ]
                    line(
                        ["QUAL", b, label],
                        rows,
                        model + ["smooth", "echo", "lag", "qual"],
                    )
                    against(
                        ["QUAL", b, label],
                        rows,
                        model[3:] + ["smooth", "echo", "lag"],
                        "qual",
                    )
    for r in scores:
        if r["station"] == "PCT" and r["band"] in ("whole", "five") and r["smooth"]:
            print(
                "Port",
                r["case"],
                r["band"],
                r["n"],
                r in keep,
                *[
                    r[k] or "-"
                    for k in (
                        "hold",
                        "smooth",
                        "echo",
                        "lag",
                        "mix_smooth",
                        "mix_gauge",
                        "mix_model",
                        "qual",
                    )
                ],
            )
    timing(table("timing"), cases)
    intervals(table("bands"), cases)


if __name__ == "__main__":
    main()
