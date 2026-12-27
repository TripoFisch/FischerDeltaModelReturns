"""Reproduce both thermal screening decisions from the paired summaries."""
import json
from pathlib import Path
from statistics import fmean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from passage import PERIODS  # noqa: E402


def agreement(matrix):
    n = sum(map(sum, matrix))
    return sum(row[i] for i, row in enumerate(matrix)) / n


def group(rows, water, minimum=4):
    if not rows:
        return dict(n=0, passed=False)
    candidate = "residual" if water else "thermal"
    controls = ("calendar", "held") if water else ("calendar", "held", "recent")
    arms = (*controls, candidate)

    def compare(items):
        return {arm: fmean(r[arm]["rmse"] for r in items) for arm in arms}

    daily = [compare([r["daily"][i] for r in rows]) for i in range(14)]
    bands = {b: compare([r["bands"][b] for r in rows]) for b in ("1-3", "4-7", "8-14")}
    halves = {k: compare([r["within_run"][k] for r in rows]) for k in ("first", "last")}
    result = dict(n=len(rows), starts=sum(r["starts"] for r in rows), daily=daily, bands=bands, halves=halves)
    passed = len(rows) >= minimum
    for block in ("1-3", "8-14"):
        v = bands[block]
        passed &= v[candidate] <= .95 * min(v[k] for k in controls)
    if water:
        accuracy = {k: fmean(agreement(r["whole"][k]["matrix"]) for r in rows) for k in arms}
        result["agreement"] = accuracy
        # Summarize each observed band separately. Each cell is a forecast
        # and target pair, so dates can occur more than once.
        by_band = {}
        for k in arms:
            matrices = [r["whole"][k]["matrix"] for r in rows]
            by_band[k] = [(sum(m[i][i] for m in matrices), sum(sum(m[i]) for m in matrices))
                          for i in range(len(matrices[0]))]
        result["recall"] = by_band
        passed &= accuracy[candidate] >= max(accuracy[k] for k in controls) - .02
        passed &= all(r[candidate] <= 1.05 * min(r[k] for k in controls) for r in daily)
    else:
        result["supported"] = sum(r["supported"] for r in rows)
        passed &= result["supported"] >= .8 * result["starts"]
        passed &= all(r[candidate] <= 1.05 * r["recent"] for r in daily)
    return dict(result, passed=passed)


def report(result):
    groups = {}
    for section, runs in result.items():
        groups[section] = {}
        for run, rows in runs.items():
            outcome = {}
            assert len(rows) == 11
            for r in rows:
                if "excluded" in r:
                    continue
                assert len(r["daily"]) == 14
                for arm, metrics in r["whole"].items():
                    assert metrics["n"] == r["starts"] * 14
                    if "matrix" in metrics:
                        assert sum(map(sum, metrics["matrix"])) == metrics["n"]
                    for k, power in (("rmse", 2), ("mae", 1), ("bias", 1)):
                        x = fmean(x[arm][k]**power for x in r["daily"])
                        assert abs(x - metrics[k]**power) <= max(1e-9, abs(x)*1e-9)
            for name, years in PERIODS.items():
                group_rows = [r for r in rows if r["year"] in years and "excluded" not in r]
                outcome[name] = group(group_rows, section == "temperature")
            groups[section][run] = outcome
    return groups


def show(groups):
    for section, runs in groups.items():
        for run, parts in runs.items():
            for phase, x in parts.items():
                print(section, run, phase, x["n"], "seasons, advance", x["passed"])
                if not x["n"]:
                    continue
                print("starts", x["starts"], "with recent temperatures", x.get("supported", x["starts"]))
                def fmt(v):
                    return " ".join(f"{arm}={f:.3f}" for arm, f in v.items())
                for b, values in x["bands"].items():
                    print(b, fmt(values))
                print("day 1", fmt(x["daily"][0]), "day 14", fmt(x["daily"][-1]))
                if "agreement" in x:
                    print("band agreement", fmt(x["agreement"]), x["recall"])
        print(section, "advance to prospective?", all(x["passed"] for g in runs.values() for x in g.values()))


if __name__ == "__main__":
    show(report(json.loads((HERE / "thermal.json").read_bytes())))
