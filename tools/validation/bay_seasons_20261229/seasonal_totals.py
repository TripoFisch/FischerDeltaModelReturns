"""Apply frozen multi-station, seasonal, support and temperature tests."""

from pathlib import Path

import numpy as np

from seasonal_inputs import SEASON, SITES, lock, put, read
from seasonal_models import ATMOS, BASE, MEMORY, SIMPLE, SPATIAL, STRESSES, WEATHER
from seasonal_score import f

ALL = (*SIMPLE, BASE, *MEMORY, *SPATIAL, *ATMOS)


def records(docs):
    items = []
    for doc in docs:
        for date, issue in doc["issues"].items():
            for site in SITES:
                items.append((SEASON[doc["year"]], date, site, issue["scenarios"]))
    return items


def pool(rows):
    if not rows:
        return {}
    n = sum(r["n"] for r in rows)
    if not n:
        return {}
    sse = sum(r["sse"] for r in rows)
    return {
        "n": n,
        "issues_sites": len(rows),
        "rmse": f(np.sqrt(sse / n)),
        "mae": f(sum(r["mae"] * r["n"] for r in rows) / n),
        "bias": f(sum(r["bias"] * r["n"] for r in rows) / n),
        "equal_rmse": f(np.sqrt(np.mean([r["rmse"] ** 2 for r in rows]))),
    }


def summary(data, model, stress="primary"):
    pairs = [
        (a, b, c, d[stress]["sites"][c])
        for a, b, c, d in data
        if model in d[stress]["sites"][c].get("methods", {})
    ]
    stats = [x["methods"][model] for _, _, _, x in pairs]
    row = pool(stats)
    if not row:
        return {}
    row["late"] = pool([r["late"] for r in stats])
    row["members"] = [date + "_" + s for _, date, s, _ in pairs]
    if stress == "primary":
        for key in ("first", "middle", "low", "high"):
            row[key] = pool([r[key] for r in stats])
        row["rmse_daily_mean"] = f(
            np.sqrt(sum(r["mean_sse"] for r in stats) / row["n"])
        )
        row["rmse_within_day"] = f(
            np.sqrt(sum(r["within_sse"] for r in stats) / row["n"])
        )
        row["abs_degree_error"] = {
            key: f(
                sum(
                    abs(
                        v["methods"][model]["degree_hours"][key]
                        - v["degree_hours"][key]
                    )
                    for _, _, _, v in pairs
                )
            )
            for key in ("cold", "hot", "above24")
        }
    return row


def comp(data, name, control, stress="primary", restrict=None):
    parts = []
    for item in data:
        _, date, s, cases = item
        m = cases[stress]["sites"][s].get("methods", {})
        if (
            name in m
            and control in m
            and (restrict is None or date + "_" + s in restrict)
        ):
            parts.append(item)
    if not parts:
        return {}
    a = summary(parts, name, stress)
    b = summary(parts, control, stress)
    assert a["n"] == b["n"] and a["members"] == b["members"]
    increase = {
        date + "_" + s: f(
            q[stress]["sites"][s]["methods"][name]["rmse"]
            - q[stress]["sites"][s]["methods"][control]["rmse"]
        )
        for _, date, s, q in parts
    }
    return {
        "n": a["n"],
        "tested": len(parts),
        "delta": f(a["rmse"] - b["rmse"]),
        "late": f(a["late"]["rmse"] - b["late"]["rmse"]),
        "wins": sum(x < 0.0 for x in increase.values()),
        "worst": max(increase.values()),
        "members": a["members"],
    }


def counterpart(data, name, control):
    by = {}
    for _, date, s, issues in data:
        m = issues["primary"]["contrast"]["methods"]
        if name in m and control in m:
            by[date] = (m[name], m[control])
    if not by:
        return {}
    row = pool([r[0] for r in by.values()])
    check = pool([r[1] for r in by.values()])
    return {
        "issues": list(by),
        "rmse": row["rmse"],
        "control": check["rmse"],
        "delta": f(row["rmse"] - check["rmse"]),
    }


def paired(data, name, control):
    def same(key):
        r = comp(data, name, control, key)
        if not r:
            return {}
        before = comp(data, name, control, restrict=r["members"])
        if before:
            r["primary_common"] = before["delta"]
        return r

    seasons = {}
    overall = comp(data, name, control)
    if not overall:
        return {}
    for key in SEASON.values():
        selected = [r for r in data if r[0] == key]
        seasons[key] = {
            "paired": comp(selected, name, control),
            "contrast": counterpart(selected, name, control),
        }
    bysite = {s: comp([r for r in data if r[2] == s], name, control) for s in SITES}
    leave_one_out = {
        date: comp([r for r in data if r[1] != date], name, control)
        for date in sorted({r[1] for r in data})
    }
    stress = {key: same(key) for key in STRESSES if key != "primary"}
    return {
        "overall": overall,
        "by_season": seasons,
        "by_site": bysite,
        "skip_date": leave_one_out,
        "stress": stress,
    }


def main():
    docs = [read("autumn"), read("spring")]
    assert all(v["frozen"] == lock("hypotheses.sha256") for v in docs)
    data = records(docs)
    assert len(data) == 8
    keys = {"pooled": data}
    for k in (*SEASON.values(), *SITES):
        keys[k] = [r for r in data if k in r[:3]]
    totals = {k: {name: summary(v, name) for name in ALL} for k, v in keys.items()}
    complete = {k: totals["pooled"][k] for k in SIMPLE if totals["pooled"][k]}
    best = min(complete, key=lambda x: complete[x]["rmse"]) if complete else None
    pairs = (
        [(BASE, k) for k in SIMPLE]
        + [(m, BASE) for m in (*MEMORY, *SPATIAL, *ATMOS)]
        + [(m, WEATHER) for m in ATMOS if m != WEATHER]
        + [(m, "same48") for m in SPATIAL[1:]]
    )
    if best:
        pairs.extend(
            [(WEATHER, best), ("drift", best), ("pair", best), ("exchange", best)]
        )
    comparison = {a + "-" + b: paired(data, a, b) for a, b in pairs}
    checks = [
        d["checks"]
        for doc in docs
        for entry in doc["issues"].values()
        for d in entry["scenarios"].values()
    ]
    assert len(checks) == 40
    audit = {
        "traces": sum(v["traces"] for v in checks),
        "max_change": max(v["max_change"] for v in checks),
        "paired": sum(v["paired"]["eligible"] for v in checks),
    }
    result = {
        "identity": lock("report.sha256"),
        "sign": "candidate minus control RMSE in degrees C",
        "best_simple": best,
        "totals": totals,
        "audit": audit,
        "comparisons": comparison,
    }
    put(Path("report.json"), result)
    print("support", audit, "simple", best)
    for name in ALL:
        print(
            name, *[totals[k][name].get("rmse") for k in ("pooled", "autumn", "spring")]
        )


if __name__ == "__main__":
    main()
