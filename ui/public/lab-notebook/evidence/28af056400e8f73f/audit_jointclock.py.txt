"""Verify every delayed donor and the matched fresh and delayed point controls."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import GROUPS, ROLL, ROOT, at, avg, sample
from records import finish, load

REF = load(ROOT / "jointlag.json")


def verify(raw):
    methods = raw["methods"]
    assert methods == ["channel", "hold", "rolling", "joint", "volume"]
    assert (
        raw["archive"] == REF["archive"]
        and raw["issues"].keys() == REF["issues"].keys()
    )
    assert (
        raw["omit"][0] == "all"
        and sorted(raw["omit"][1:]) == GROUPS["earlier"]["sites"]
    )
    removed = []
    counts = {}
    for d, q in raw["issues"].items():
        before = REF["issues"][d]
        assert (
            q["issue"] == before["issue"]
            and q["receipt"] == before["receipt"]
            and q["sites"].keys() == before["sites"].keys()
        )
        for s, r in q["sites"].items():
            if r is None:
                removed.append([d, s])
                continue
            prior = before["sites"][s]["scores"]["band"]["all"]
            assert r["n"] == prior[0] and abs(r["channel"] - prior[1]) < 1e-8
            reference = dict(zip(REF["methods"], prior[1:], strict=True))
            key = s.removeprefix("cdec:")
            for h in ["0", "4"]:
                stamps = q["dates"][h]
                cutoff = q["issue"] - 3600 * int(h)
                assert (
                    max(stamps.values()) <= cutoff
                    and min(stamps.values()) >= cutoff - 3600
                )
                note = r["notes"][h]
                assert cutoff - 14400 <= note["last"] <= cutoff
                row = r["scores"][h]
                assert len(row) == 8
                if h == "0":
                    assert abs(reference["hold"] - row[0]) < 1e-9
                    for j, k in enumerate(methods[2:]):
                        assert abs(reference[k] - row[1][j]) < 1e-8
                if key in ROLL["issues"][d]["scores"]:
                    assert (
                        abs(
                            at(ROLL, d, key, "all", "hold4" if h == "4" else "hold")
                            - row[0]
                        )
                        < 1e-8
                    )
                    for i, item in enumerate(raw["omit"], 1):
                        method = ("daily" if item == "all" else "without_" + item) + h
                        assert abs(at(ROLL, d, key, "all", method) - row[i][0]) < 1e-8
                assert all(0 <= n <= 6 for n in note["donors"].values())
                ctr = counts.setdefault(h, {"joint": 0, "volume": 0, "fallback": 0})
                for k in note["cycle_fallback"]:
                    ctr[k] += 1
                ctr["fallback"] += sum(n < 3 for n in note["donors"].values())
    return removed, counts


def work(raw, group, h):
    members = (
        {"cdec:" + s for s in GROUPS[group]["sites"]} if group in GROUPS else {group}
    )
    methods = raw["methods"]
    runs = {}
    for d, q in raw["issues"].items():
        sites = {s: r for s, r in q["sites"].items() if s in members and r is not None}
        if sites:
            runs[d] = sites
    tests = {}
    for i, k in enumerate(raw["omit"], 1):
        by_date = {
            d: avg(
                [
                    dict(
                        zip(
                            methods,
                            [r["channel"], r["scores"][h][0], *r["scores"][h][i]],
                            strict=True,
                        )
                    )
                    for r in sites.values()
                ]
            )
            for d, sites in runs.items()
        }
        mean = avg(list(by_date.values()))
        tests[k] = {"mean": mean, "wins": {}, "gain": {}}
        for m in methods[3:]:
            tests[k]["wins"][m] = sum(
                y[m] < min(y["channel"], y["hold"]) for y in by_date.values()
            )
            tests[k]["gain"][m] = mean[m] - mean["rolling"]
            if k == "all":
                tests[k][m] = sample([z[m] - z["rolling"] for z in by_date.values()])
    result = {}
    for m in methods[3:]:
        best = tests["all"]
        gates = {
            "omitted": max(z["gain"][m] for z in tests.values()) < 0,
            "wins": best["wins"][m] >= 5,
            "range": len(runs) == 7 and best[m]["central_95"][1] < 0,
        }
        result[m] = {
            "worst": max(z["gain"][m] for z in tests.values()),
            "gates": gates,
            "pass": all(gates.values()),
        }
    return {
        "n": sum(r["n"] for q in runs.values() for r in q.values()),
        "tests": tests,
        "decisions": result,
    }


def inspect(folder):
    raw = load(folder / "jointclock.json")
    omissions, counts = verify(raw)
    return {
        "missing": omissions,
        "fallback": counts,
        "clocks": {
            h: {
                g: work(raw, g, h)
                for g in ("earlier", "additional", "fixed", "cdec:OBI")
            }
            for h in ("0", "4")
        },
    }


if __name__ == "__main__":
    finish("jointclock", inspect)
