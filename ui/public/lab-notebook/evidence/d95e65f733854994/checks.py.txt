"""Standalone checks and reported aggregates. Read only the completed reports."""
from pathlib import Path
import json
import statistics
import sys


def load(folder, label):
    return json.loads((folder/(label+".json")).read_bytes())


def currents(folder):
    pressure, front, banks = [load(folder, k) for k in ("pressure", "front", "banks")]
    assert set(pressure) == set(front) == set(banks)
    for site, scopes in pressure.items():
        for width, calculation in scopes.items():
            assert calculation["section"]["transport_residual_m2s"] < 1.e-9
            b = banks[site][width]
            p = b["plan"]
            assert p["spacing_pass"] and not p["flagged"]
            assert p["transport_m2s"] < 1.e-9 and p["density_kg_m2"] < 1.e-9
            old = front[site][width]
            if "scores" in old:
                assert b["replicated"]
                for origin in old["section"]["peaks"].values():
                    for check in origin.values():
                        assert check["transport_m2s"] < 1.e-9 and check["density_kg_m2"] < 1.e-9
                        assert not check["flag"]
            else:
                assert p["strict"] and len(p["share"]) == 3
                assert abs(old["section"]["deep_minus_shallow_m"]) < p["width_m"]*.1
            for record in (calculation, old if "scores" in old else b):
                scores = record["scores"]
                trials = [method for origin in ("raw", "sturgeon")
                          for method in scores[origin].values()]
                for phase in trials[0]:
                    assert len({trial[phase]["n"] for trial in trials}) == 1
                    for trial in trials:
                        assert ("rmse" in trial[phase]) == (trial[phase]["n"] >= 24)


def forecasts(folder):
    h = load(folder, "horizon")
    g = load(folder, "gauges")
    d = load(folder, "delta")
    b = load(folder, "bounds")
    assert len(g["gauges"]) == len(b["usgs"]) == 13
    assert len(d["stations"]) == 38
    for site, row in h.items():
        assert len(row["issues"]) == 42
        for issue in row["issues"]:
            if "rejection" in issue:
                continue
            assert issue["latest_reading"] < issue["issue"]
            assert issue["latest_receipt"] <= issue["issue"]
            assert issue["transport_residual"] < 1.e-9
        for source in row["current"].values():
            assert len({m["total"]["n"] for m in source.values()}) == 1
            assert all(sum(d["n"] for d in m["days"]) == m["total"]["n"]
                       for m in source.values())
        assert g["pressure_unique"][site]["harmonics"]["n"] <= row["pressure"]["week"]["both"]["total"]["n"]

    for gauge in g["gauges"].values():
        assert len(gauge["issues"]) == 42
        for issue in gauge["issues"]:
            if "rejection" not in issue:
                assert issue["latest_observation"] < issue["time"]
                assert issue["latest_receipt"] <= issue["time"]
        for variable in ("conductance", "temperature"):
            assert len({m["unique"]["n"] for m in gauge[variable].values()}) == 1

    for label in ("asof", "season"):
        for key, results in b["cdec"].items():
            if label not in results:
                continue
            old = d["stations"][key][label]
            new = results[label]
            assert old["scores"]["last"] == new["scores"]["last"]
            assert new["audit"]["withheld"] == 0
            assert new["scores"]["weighted"]["negative"] == 0
            for item in old["used"]:
                assert item["latest_input"] < item["issue"]
                if label == "asof":
                    assert item["latest_fetch"] <= item["issue"]
    return g, d, b


def rollup(label, rows):
    print(label, len(rows))
    for method in ("last", "week", "harmonics", "recentered", "control", "ratio",
                   "recent_ratio", "exact_ratio", "weighted", "blocked"):
        if method not in rows[0]:
            continue
        vals = [row[method]["unique"]["rmse"] for row in rows]
        change = [100*(v/r["last"]["unique"]["rmse"]-1) for v, r in zip(vals, rows)]
        print(method, round(statistics.mean(vals), 3), sum(d < 0 for d in change),
              round(statistics.median(change), 2), sum(d > 5 for d in change))


def main(folder):
    currents(folder)
    g, d, b = forecasts(folder)
    print("Matched samples, receipts and closure checked")
    for variable in ("conductance", "temperature"):
        rollup(variable, [v[variable] for v in g["gauges"].values()])
    for label, n in (("asof", 1), ("season", 1), ("season", 6)):
        cases = [dict(v[label]["scores"], **b["cdec"][k][label]["scores"])
                 for k, v in d["stations"].items() if len(v.get(label, {}).get("used", [])) >= n]
        rollup(label+" at least "+str(n), cases)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
