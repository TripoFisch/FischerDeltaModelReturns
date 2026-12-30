"""Summarise only common support. Each station is reported separately."""
from math import sqrt
import json
import sys
from pathlib import Path


def combine(series, band):
    rows = [v[band] for v in series if v[band]["n"]]
    if not rows:
        return {"n": 0}
    common = set.intersection(*(set(r["models"]) for r in rows))
    n = sum(r["n"] for r in rows)
    totals = {}
    for name in sorted(common):
        stats = [v["models"][name] for v in rows]
        totals[name] = {
            "rmse": sqrt(sum(v["sse"] for v in stats) / n),
            "mae": sum(v["absolute"] for v in stats) / n,
            "bias": sum(v["bias"] * r["n"] for r, v in zip(rows, stats)) / n,
            "wrong": sum(v["wrong"] for v in stats) if stats[0]["wrong"] is not None else None,
        }
    return {"n": n, "methods": totals}


def pooled(data):
    run = list(data["cases"].values())
    results = {}
    for quantity in ("discharge", "gage_height"):
        results[quantity] = {}
        for station in run[0][quantity]:
            rows = [case[quantity][station] for case in run]
            for r in rows:
                assert r["week1"]["n"] + r["week2"]["n"] == r["all"]["n"]
                for name, stat in r["all"]["models"].items():
                    sse = sum(r[w]["models"].get(name, {}).get("sse", 0.) for w in ("week1", "week2"))
                    assert abs(sse - stat["sse"]) <= 1.e-10 * max(1., sse)
            result = {"supported_dates": [k for k, v in data["cases"].items() if v[quantity][station]["covered"]]}
            for mode in ("supported", "all"):
                selected = rows if mode == "all" else [r for r in rows if r["covered"]]
                result[mode] = {w: combine(selected, w) for w in ("all", "week1", "week2")}
            results[quantity][station] = result
    return results


def show(results):
    for quantity, sites in results.items():
        print(quantity, "station dates n | base shear DSM2 earlier hold receipt | change %")
        for site, info in sites.items():
            row = info["supported"]["all"]
            if not row["n"]:
                print(site, "thin", info["all"]["all"]["n"])
                continue
            m = row["methods"]
            print(site, len(info["supported_dates"]), row["n"],
                  *[round(m[n]["rmse"], 5) if n in m else "-"
                    for n in ("base", "shear", "dsm", "earlier", "hold", "received")],
                  round((m["shear"]["rmse"] / m["base"]["rmse"] - 1) * 100, 3))


if __name__ == "__main__":
    result = pooled(json.loads(Path(sys.argv[1]).read_text()))
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    show(result)
