"""Reproduce the gap and interval group comparisons from the public evidence."""

import hashlib
import json
from statistics import fmean

from audit41 import against, line, raw, table


def gaps(cases):
    old = {(r["case"], r["cut"], r["station"], r["band"]): r for r in table("joined")}
    scores = {(r["case"], r["station"], r["band"]): r for r in table("scores")}
    rows = table("gaps")
    tests = ("joined", "two", "six", "tri", "wave")
    for r in rows:
        ref = old[r["case"], r["cut"], r["station"], r["band"]]
        assert abs(float(ref["joined"]) - float(r["joined"])) <= 1e-5
        assert int(ref["n"]) >= 0.8 * int(ref["slots"])
        r.update(
            {
                k: ref[k]
                for k in ("hold", "smooth", "lag", "guard", "mean", "mix_smooth")
            }
        )
        if r["mix_joined"]:
            assert abs(float(r["mix_joined"]) - float(ref["mix_joined"])) <= 1e-5
            z = scores[r["case"], r["station"], r["band"]]
            r.update(qual=z["qual"], core=z["core"])
    print("Extra correction peak changes in order", *tests)
    jump = table("jumps")
    for cut in ("actual", "week"):
        for stress in ("0", "1"):
            part = [r for r in jump if r["cut"] == cut and r["stress"] == stress]
            for metric in ("edge", "peak"):
                top = []
                for k in tests:
                    v = max(
                        (float(r[k + "_" + metric]), r["case"], r["station"])
                        for r in part
                    )
                    top.append(v)
                print("step", cut, stress, metric, *top)
        for group in ("early", "calendar", "recent"):
            for b in ("five", "week" if cut == "week" else "whole"):
                q = [
                    r
                    for r in rows
                    if r["cut"] == cut
                    and r["band"] == b
                    and cases[r["case"]]["group"] == group
                ]
                label = (cut, group, b)
                cols = ["hold", "smooth", "lag", "guard", "mean", *tests]
                line(["normal", *label], q, cols)
                line(["port", *label], [r for r in q if r["station"] == "PCT"], cols)
                against(label, q, tests, "smooth")
                line(["stress", *label], q, ["stress_" + k for k in tests])
                if cut == "actual" and group == "recent":
                    fields = ["mix_" + k for k in tests]
                    line(["hydro", b], q, ["mix_smooth", *fields])
                    for name in ("seven", "core"):
                        y = [
                            r
                            for r in q
                            if r["qual"] and (name == "seven" or r["core"] == "1")
                        ]
                        line(["QUAL", b, name], y, ["qual", "mix_smooth", *fields])
                        against([b, name], y, fields, "qual")


def regime(cases):
    def report(arr, s):
        vals = [
            fmean(float(r[s + "_" + k]) for r in arr for _ in range(int(r["n"])))
            for k in ("low", "high", "width", "score")
        ]
        return (round(100 - vals[0] - vals[1], 2), *[round(x, 2) for x in vals])

    rows = table("groups")
    ref = table("reliability")
    assert sum(int(q["n"]) for q in rows) == len(ref)
    groups = json.loads(raw("regime.json"))
    print(
        "Small-group fallbacks",
        sum(a["fallback"] for a in groups.values()),
        sum(a["opportunities"] for a in groups.values()),
    )
    print("Intervals in order clip mean swing both pool log")
    for group in ("calendar", "recent"):
        for band in ("all", "d14", "five"):
            for sub in ("all", "low", "high", "port"):

                def test(q, sub=sub):
                    return {
                        "all": True,
                        "port": q["focus"] == "1",
                        "low": q["level"] == "0",
                        "high": q["level"] == "1",
                    }[sub]

                data = [
                    r
                    for r in rows
                    if cases[r["case"]]["group"] == group
                    and test(r)
                    and band in ("all", r["band"])
                ]
                if data:
                    print(
                        "interval",
                        group,
                        band,
                        sub,
                        sum(int(r["n"]) for r in data),
                        *[
                            report(data, k)
                            for k in ("clip", "mean", "swing", "both", "pool", "log")
                        ],
                    )


if __name__ == "__main__":
    for h in ("gaps", "group", "check"):
        for row in raw(h + ".sha256").decode().splitlines():
            sha, name = row.split()
            assert hashlib.sha256(raw(name)).hexdigest() == sha
    cases = json.loads(raw("inputs.json"))["cases"]
    gaps(cases)
    regime(cases)
