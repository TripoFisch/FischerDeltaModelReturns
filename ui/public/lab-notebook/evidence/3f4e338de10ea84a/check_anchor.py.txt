"""Independent comparisons between new cycle levels and the previous controls."""

import json
from statistics import mean

from check_imports import HERE, METHODS

VARIANTS = ("latest", "robust", "daily")


def average(rows):
    return {k: mean(r["errors"][k]["rmse"] for r in rows) for k in METHODS + VARIANTS}


def summarize(records):
    out = {}
    for window in ("all", "first", "second", "dense"):
        dates = {}
        band = window if window != "dense" else "all"
        for d, case in records.items():
            hours = (case["end"] - case["issue"]) / 3600.0
            group = {
                k: v["scores"][band]
                for k, v in case["inputs"].items()
                if band in v["scores"] and (window != "dense" or v["n"] >= 0.75 * hours)
            }
            if group:
                dates[d] = group
        names = sorted({s for v in dates.values() for s in v})
        sites = {s: average([v[s] for v in dates.values() if s in v]) for s in names}
        starts = {d: average(list(v.values())) for d, v in dates.items()}
        summary = {k: mean(r[k] for r in starts.values()) for k in METHODS + VARIANTS}
        gates = {}
        for m in VARIANTS:
            gains = {d: min(r["constant"], r["last"]) - r[m] for d, r in starts.items()}
            wins = sum(v > 0 for v in gains.values())
            ratios = {s: r[m] / min(r["constant"], r["last"]) for s, r in sites.items()}
            omit = {
                d: min(
                    mean(v[k] - v[m] for day, v in starts.items() if day != d) for k in ("constant", "last")
                )
                for d in starts
            }
            ok = (
                wins >= 5
                and summary[m] < min(summary["constant"], summary["last"])
                and max(ratios.values()) <= 1.05
                and min(omit.values()) > 0
            )
            gates[m] = {"wins": wins, "ratios": ratios, "omissions": omit, "passed": ok}
        out[window] = {
            "summary": summary,
            "dates": starts,
            "sites": sites,
            "pairs": sum(map(len, dates.values())),
            "checks": gates,
        }
    return out


def verify(data):
    original = json.loads((HERE / "imports.json").read_bytes())
    for day, v in data["records"].items():
        for key, item in v["inputs"].items():
            reference = original["records"][day]["inputs"][key]
            for field in reference:
                if field != "scores":
                    assert item[field] == reference[field]
            assert set(item["scores"]) == set(reference["scores"])
            for band, score in item["scores"].items():
                old = reference["scores"][band]
                assert score["n"] == old["n"] and score["m3"] == old["m3"]
                for m in METHODS:
                    assert score["errors"][m] == old["errors"][m]
                for m in VARIANTS:
                    err = score["errors"][m]
                    assert abs(err["bias"]) <= err["rmse"] + 1e-10 < 90
                    if not item["applied"][m]:
                        assert err == old["errors"]["constant"]
    assert summarize(data["records"]) == data["summary"]
    for band in ("all", "first", "second"):
        for m in METHODS:
            assert data["summary"][band]["summary"][m] == original["summary"][band]["mean"][m]


if __name__ == "__main__":
    d = json.loads((HERE / "anchor.json").read_bytes())
    verify(d)
    print("Mean errors", d["summary"]["all"]["summary"])
    print("Follow up", [m for m, v in d["summary"]["all"]["checks"].items() if v["passed"]])
