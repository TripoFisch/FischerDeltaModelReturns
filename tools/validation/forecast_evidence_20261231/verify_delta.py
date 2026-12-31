"""Recalculate the Delta comparison from the released station rows, without access to private inputs."""
import csv
from datetime import datetime
from pathlib import Path
import json
from math import isclose
from statistics import median

ROOT = Path(__file__).resolve().parent
PARAMETERS = {"Flow": "discharge", "Salinity": "salinity", "Conductivity": "specific_conductance"}


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    summary = read("daily.csv")
    stations = read("stations.csv")
    result = json.loads((ROOT / "delta.json").read_bytes())
    assert result["cutoff"] == 1798675200
    cards = {m["parameter"]: m for m in result["regions"]["sf-bay-delta"]}
    assert len(summary) == 42 and len(stations) == 420
    assert {(r["quantity"], int(r["day"])) for r in summary} == {
        (q, d) for q in PARAMETERS for d in range(1, 15)}
    issues, counts = {}, {"DSM2": 0, "hold": 0}
    for row in summary:
        q, d = row["quantity"], int(row["day"])
        selection = [r for r in stations if r["quantity"] == q and int(r["day"]) == d]
        card = cards[PARAMETERS[q]]["days"][d - 1]
        assert len(selection) == len({(r["source"], r["site_id"]) for r in selection})
        assert len(selection) == int(row["stations"]) == card["stations"]
        assert median(float(r["sturgeon_rmse"]) for r in selection) == card["error"]
        for test in ("DSM2", "hold"):
            a = test + "_"
            wins = ties = 0
            for r in selection:
                dates = tuple(r[a + "issues_utc"].split(" | "))
                assert len(set(dates)) == len(dates) == int(r[a + "starts"])
                assert all(datetime.fromisoformat(t).timestamp() + 14 * 86400 <= result["cutoff"] for t in dates)
                key = test, q, r["source"], r["site_id"]
                assert issues.setdefault(key, dates) == dates
                gap = float(r[a + "sturgeon_rmse"]) - float(r[a + "comparator_rmse"])
                assert isclose(gap, float(r[a + "gap"]), abs_tol=1e-12)
                wins += gap < 0
                ties += gap == 0
            for field in ("pairs", "observed_site_times"):
                assert sum(int(r[a + field]) for r in selection) == int(row[a + field])
            counts[test] += int(row[a + "pairs"])
            ours = median(float(r[a + "sturgeon_rmse"]) for r in selection)
            other = median(float(r[a + "comparator_rmse"]) for r in selection)
            assert ours == float(row[a + "sturgeon_rmse"]) == card[test]["ours"]
            assert other == float(row[a + "comparator_rmse"]) == card[test]["theirs"]
            assert wins == int(row[a + "wins"]) == card[test]["wins"]
            assert ties == int(row[a + "ties"]) == card[test]["ties"]
            assert len(selection) - wins - ties == int(row[a + "losses"])
    assert counts == {"DSM2": 28209, "hold": 27855}
    print("42 Delta daily summaries and 420 station rows verified", counts)


if __name__ == "__main__":
    main()
