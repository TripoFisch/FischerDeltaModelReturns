"""Verify archived temperatures independently, then quantify transfer losses."""

import numpy as np

from heat_core import ALL, BUDGET, CONTROLS, EXCHANGE
from pier_sources import ST, lock, read, save, sha
from thermal_score import TESTS


def evidence(doc):
    inputs = []
    hidden = 0
    largest = 0.0
    budget = 0.0
    for date, sites in doc["results"].items():
        member = doc["archive"][date]
        path = ST / "lab" / member["file"]
        assert sha(path) == member["sha256"]
        with np.load(path, allow_pickle=False) as data:
            assert data["order"].tolist() == list(ALL)
            for site, scenarios in sites.items():
                for test in TESTS:
                    window = scenarios[test]
                    if not window["support"]["eligible"]:
                        continue
                    check = window["checks"]
                    assert check["hidden_C"] == 0.0
                    hidden += check["traces"]
                    budget = max(budget, check["max_budget_C"])
                item = scenarios["primary"]
                if not item["support"]["score"]:
                    continue
                y = data[site + "_observed"]
                p = data[site + "_forecast"]
                hours = data[site + "_hours"]
                assert (
                    np.all(np.diff(hours) > 0) and min(hours) >= 0 and max(hours) < 336
                )
                keep = np.isfinite(y)
                day = 96
                assert y.shape == (14 * day,)
                for index, name in enumerate(ALL):
                    ref = item["errors"][name]
                    assert keep.sum() == ref["n"]
                    for when, k in (
                        (keep, ref),
                        (keep & (hours >= 168), ref["week2"]),
                        (keep & (hours >= 312), ref["lastday"]),
                    ):
                        diff = p[index, when] - y[when]
                        assert len(diff) == k["n"]
                        if not len(diff):
                            continue
                        values = {
                            "sse": (diff**2).sum(),
                            "rmse": np.sqrt(np.mean(diff**2)),
                            "mae": abs(diff).mean(),
                            "bias": diff.mean(),
                        }
                        largest = max(
                            largest, max(abs(v - k[key]) for key, v in values.items())
                        )
                    low, high = item["limits"]
                    hot = 0.25 * np.maximum(p[index, keep] - high, 0.0).sum()
                    cold = 0.25 * np.maximum(low - p[index, keep], 0.0).sum()
                    assert (
                        abs(cold - ref["degree"]["cold"]) < 1.0e-6
                        and abs(hot - ref["degree"]["hot"]) < 1.0e-6
                    )
                inputs.append((date, site, item))
    assert largest < 1.0e-6 and budget < 1.0e-8
    return inputs, {
        "traces": hidden,
        "largest_error": largest,
        "largest_heat_imbalance_C": budget,
    }


def gates(doc, items, name, ref):
    totals = doc["totals"]

    def gap(x):
        assert x[name]["n"] == x[ref]["n"]
        return x[name]["rmse"] - x[ref]["rmse"]

    deltas = {}
    for date, site, item in items:
        a = item["errors"]
        deltas[date + "_" + site] = {
            "rmse": gap(a),
            "late": a[name]["week2"]["rmse"] - a[ref]["week2"]["rmse"],
        }
    sites = {s for _, s, _ in items}
    years = {date[:4] for date, _, _ in items}
    stress = {t: gap(totals[t]) for t in TESTS}
    drop = {d: gap(v) for d, v in totals["leave_out"].items()}
    per_site = {s: gap(totals[s]) for s in sorted(sites)}
    season = {y: gap(totals[y]) for y in sorted(years)}
    later = {y: gap(totals[y + "_week2"]) for y in sorted(years)}
    exposure = {
        t: totals["primary"][name]["degree"][t] - totals["primary"][ref]["degree"][t]
        for t in ("hot", "cold", "above24")
    }
    tests = {
        "all_sites": max(per_site.values()) < 0,
        "all_seasons": max(season.values()) < 0,
        "positive": stress["primary"] < 0,
        "per_issue": max(i["rmse"] for i in deltas.values()) <= 0.1,
        "late_guard": max(later.values()) <= 0.1,
        "late_each_issue": max(i["late"] for i in deltas.values()) <= 0.1,
        "late_gain": max(later.values()) < 0,
        "survives_date": max(drop.values()) < 0,
        "clocks": max(stress.values()) < 0,
        "exposure": max(exposure.values()) <= 0.0,
    }
    return {
        "model": name,
        "reference": ref,
        "individual": deltas,
        "wins": sum(i["rmse"] < 0 for i in deltas.values()),
        "by_site": per_site,
        "season": season,
        "week2_by_season": later,
        "omit": drop,
        "stresses": stress,
        "degree_hour_change": exposure,
        "checks": tests,
        "all": all(tests.values()),
    }


def combined(first, second):
    totals = {}
    for method in ALL:
        rows = [doc["totals"]["primary"][method] for doc in (first, second)]
        n = sum(r["n"] for r in rows)
        totals[method] = {
            "n": n,
            "rmse": float(np.sqrt(sum(r["n"] * r["rmse"] ** 2 for r in rows) / n)),
            "equal_family_rmse": float(
                np.sqrt(np.mean([r["rmse"] ** 2 for r in rows]))
            ),
        }
    return totals


def main():
    docs = {name: read(name) for name in ("development", "transfer")}
    result = {
        "identity": lock("audit"),
        "combined": combined(*docs.values()),
        "units": "candidate minus control in degrees C, negative is smaller",
    }
    for stage, doc in docs.items():
        items, proof = evidence(doc)
        all_scores = doc["totals"]["primary"]
        best = min(CONTROLS, key=lambda k: all_scores[k]["rmse"])
        assert best == doc["winners"]["controls"] == doc["plan"]["controls"]
        comparisons = {
            method: gates(doc, items, method, best) for method in BUDGET + EXCHANGE
        }
        comparisons["renew-slab"] = gates(doc, items, "renew", "slab")
        result[stage] = {"validation": proof, "checks": comparisons}
        print(stage, proof, flush=True)
        for which in ("slab", "renew", "slow", "blend"):
            c = comparisons[which]
            print(
                which,
                c["wins"],
                max(v["rmse"] for v in c["individual"].values()),
                [k for k, v in c["checks"].items() if not v],
            )
    save("audit.json", result)


if __name__ == "__main__":
    main()
