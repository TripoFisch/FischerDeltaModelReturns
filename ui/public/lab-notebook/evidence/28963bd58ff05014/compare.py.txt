"""Compute matched comparisons from individual error sums, no raw inputs required."""

import hashlib
import json
import sys
from collections import defaultdict
from math import sqrt
from pathlib import Path

references = ("last", "short", "fortnight24", "slow")
labels = ("hold", "one", "two", "water")


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def digest(name):
    raw = Path(name).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def verify():
    text = Path("frozen.sha256").read_text()
    for line in text.splitlines():
        h, f = line.split("  ", 1)
        assert Path(f).name == f and digest(f) == h
    return digest("frozen.sha256")


def cut(x):
    return round(x, 7)


def sums(cards, method, subset="all", clock="primary"):
    counts = 0
    terms = 0.0
    for test in cards:
        row = test["tests"][clock]
        if clock != "primary":
            if "pair" not in row:
                continue
            q = row["pair"][method]
        else:
            q = row["errors"][method]
            if subset != "all":
                q = q[subset]
        counts += q["n"]
        terms += q["sse"]
    if not counts:
        return None, None
    return counts, sqrt(terms / counts)


def parts(cards, field):
    groups = defaultdict(list)
    for case in cards:
        groups[case[field]].append(case)
    return groups


def table(cards, methods, subset="all", clock="primary"):
    count = None
    out = {}
    for m in methods:
        n, error = sums(cards, m, subset, clock)
        if count is not None:
            assert count == n
        count = n
        out[m] = cut(error) if error is not None else None
    return {"count": count, "rmse": out}


def exposures(cards, methods):
    result = {}
    for method in methods:
        errors = {}
        for quantity in ("hot", "cold", "above24"):
            s = 0.0
            for case in cards:
                q = case["tests"]["primary"]
                s += abs(
                    q["errors"][method]["degree"][quantity] - q["targets"][quantity]
                )
            errors[quantity] = cut(s)
        result[method] = errors
    return result


def metrics(cards, methods):
    dates = sorted(parts(cards, "date"))
    clocks = list(cards[0]["tests"])
    by_site = parts(cards, "site")
    groups = parts(cards, "group")
    seasons = parts(cards, "season")
    totals = table(cards, methods)
    report = {
        "totals": totals,
        "week2": table(cards, methods, "week2"),
        "last": table(cards, methods, "lastday"),
        "station": {k: table(v, methods) for k, v in by_site.items()},
        "family": {k: table(v, methods) for k, v in groups.items()},
        "season": {k: table(v, methods) for k, v in seasons.items()},
        "family_period": {
            k + "_" + s: table(part, methods)
            for k, g in groups.items()
            for s, part in parts(g, "season").items()
        },
        "family_period_late": {
            k + "_" + s: table(part, methods, "week2")
            for k, g in groups.items()
            for s, part in parts(g, "season").items()
        },
        "calendar": {
            k: table([t for t in cards if t["date"] == k], methods) for k in dates
        },
        "exposures": exposures(cards, methods),
        "omit": {
            k: table([t for t in cards if t["date"] != k], methods) for k in dates
        },
        "perturb": {k: table(cards, methods, "all", k) for k in clocks},
    }
    pairs = {}
    for m in methods:
        mv = {}
        for a in references:
            if a == m:
                continue

            def delta(q, base=a, method=m):
                return cut(q["rmse"][method] - q["rmse"][base])

            issues = {}
            for t in cards:
                e = t["tests"]["primary"]["errors"]
                issues[t["date"] + "_" + t["site"]] = cut(e[m]["rmse"] - e[a]["rmse"])
            parts_won = sum(x < 0 for x in issues.values())
            worst = max(issues, key=issues.get)
            late_worst = max(
                t["tests"]["primary"]["errors"][m]["week2"]["rmse"]
                - t["tests"]["primary"]["errors"][a]["week2"]["rmse"]
                for t in cards
            )
            degree = {
                k: cut(x - report["exposures"][a][k])
                for k, x in report["exposures"][m].items()
            }
            summary = {
                k: max(delta(x) for x in report[k].values())
                for k in (
                    "station",
                    "family",
                    "season",
                    "family_period",
                    "family_period_late",
                    "omit",
                    "perturb",
                )
            }
            checks = {
                "pooled": delta(totals) < 0,
                "second_week": delta(report["week2"]) < 0,
                "slices": summary["family_period"] < 0
                and summary["family_period_late"] < 0,
                "weather_clock": summary["perturb"] < 0,
                "omit": summary["omit"] < 0,
                "issues": max(issues.values()) <= 0.1 and late_worst <= 0.1,
                "dose": max(degree.values()) <= 0,
            }
            mv[a] = {
                "delta": delta(totals),
                "wins": parts_won,
                "worst": worst,
                "loss": issues[worst],
                "max_week2": cut(late_worst),
                "max_delta": summary,
                "exposure_change": degree,
                "checks": checks,
            }
        if m not in references:
            mv["passed"] = all(
                all(
                    mv[a]["checks"][k]
                    for k in (
                        "pooled",
                        "second_week",
                        "slices",
                        "weather_clock",
                        "omit",
                    )
                )
                for a in references[1:]
            ) and all(mv["short"]["checks"].values())
        pairs[m] = mv
    report["pairs"] = pairs
    report["sites_issues"] = len(cards)
    return report


def compute():
    q = read("runs")
    assert q["identity"] == verify()
    assert len(q["records"]) == 32
    eligible = []
    for case in q["records"].values():
        for test in case["tests"].values():
            if test["support"]["eligible"]:
                c = test["checks"]
                assert c["hidden_C"] == 0.0 and c["energy_C"] < 1.0e-8
        if "errors" in case["tests"]["primary"]:
            eligible.append(case)
    paired = [c for c in eligible if c["date"].endswith("2900")]
    assert len(eligible) == 30 and len(paired) == 15

    def names(cases):
        return sorted(
            set.intersection(*(set(t["tests"]["primary"]["errors"]) for t in cases))
        )

    return {
        "identity": digest("runs.json"),
        "complete": metrics(eligible, names(eligible)),
        "second": metrics(paired, names(paired)),
    }


def main():
    r = compute()
    if sys.argv[1:] == ["--record"]:
        with Path("comparison.json").open("x") as f:
            f.write(json.dumps(r, indent=1, allow_nan=False) + "\n")
    else:
        assert not sys.argv[1:] and read("comparison") == r
    for k in ("complete", "second"):
        t = r[k]
        print(k, t["sites_issues"], "issues", t["totals"]["count"], "samples")
        print("Pooled RMSE", t["totals"]["rmse"])
        print("Passed", [m for m, v in t["pairs"].items() if v.get("passed")])


if __name__ == "__main__":
    main()
