"""Recompute summary metrics and decision tests from each year's saved errors."""
import argparse
import json
from pathlib import Path
from statistics import fmean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from passage import ARMS, BANDS, PERIODS  # noqa: E402


def merge(full, core):
    assert full["inputs"] == core["inputs"]
    assert full["rules_sha256"] == core["rules_sha256"]
    assert full["runs"]["fall"] == core["runs"]["fall"]
    assert set(full["inputs"]) == {str(k) for k in range(2005, 2026)}
    return {**full, "runs": {**full["runs"], "april_may": core["runs"]["spring"]}}


def blend(items):
    """Each year gets the same weight, including in the weekly error checks."""
    summary = {}
    for k in ARMS:
        row = {m: fmean(x[k][m] for x in items) for m in ("rmse", "mae")}
        if k != "recent":
            row["improved"] = sum(x["recent"]["rmse"] < x[k]["rmse"] for x in items)
            row["tied"] = sum(x["recent"]["rmse"] == x[k]["rmse"] for x in items)
        summary[k] = row
    return summary


def group(years):
    if not years:
        return dict(n=0, advance=False)
    result = dict(n=len(years), years=[r["year"] for r in years])
    result["timing"] = {
        arm: {metric: fmean(abs(y["timing"][arm][metric]) for y in years)
              for metric in ("mean_gap", "d10", "d50", "d90")}
        for arm in ("flat", "season", "calendar", "smooth")
    }
    result["daily"] = [blend([r["daily"][d] for r in years]) for d in range(14)]
    for field, choices in (("bands", BANDS), ("within_run", ["first_half", "second_half"])):
        result[field] = {b: blend([r[field][b] for r in years]) for b in choices}
    selected = len(years) >= 4
    for band in ("1-3", "8-14"):
        block = result["bands"][band]
        selected &= all(block["recent"]["rmse"] <= 0.95 * block[arm]["rmse"]
                        for arm in ("calendar", "held"))
    result["advance"] = selected and all(d["recent"]["rmse"] <= 1.1 * d["calendar"]["rmse"]
                                         for d in result["daily"])
    return result


def report(data):
    results = {}
    for run, season in data["runs"].items():
        assert [r["year"] for r in season["years"]] == list(range(2015, 2026))
        for r in season["years"]:
            history = [k for k in range(r["year"] - 10, r["year"]) if str(k) not in season["invalid"]]
            assert r["prior"] == history
            valid = len(history) >= 8 and str(r["year"]) not in season["invalid"]
            assert valid == ("excluded" not in r)
            if not valid:
                continue
            assert len(r["daily"]) == 14
            for arm in ARMS:
                for b, leads in BANDS.items():
                    g = r["bands"][b][arm]
                    assert g["n"] == len(leads) * r["starts"]
                    for metric, power in (("rmse", 2), ("mae", 1)):
                        energy = fmean(r["daily"][d][arm][metric]**power for d in leads)
                        assert abs(energy - g[metric]**power) <= max(1e-8, energy * 1e-10)
                for daily in r["daily"]:
                    q = daily[arm]
                    assert q["n"] == r["starts"] and q["p10"] <= q["p90"]
                    assert 0 <= q["mae"] <= q["rmse"] + 1e-9
        results[run] = {period: group([r for r in season["years"] if r["year"] in interval and "excluded" not in r])
                        for period, interval in PERIODS.items()}
    return results


def show(groups):
    for run, parts in groups.items():
        for phase, block in parts.items():
            print(run, phase, block["n"], "advance", block["advance"])
            if block["n"]:
                print("Halfway date MAE", {k: round(x["d50"], 2) for k, x in block["timing"].items()})
                for label, rec in block["bands"].items():
                    print(label, *(f"{k} {a['rmse']:.1f}" for k, a in rec.items()),
                          "wins vs calendar", rec["calendar"]["improved"], "vs hold", rec["held"]["improved"])
                for day in (1, 14):
                    print("day", day, *(f"{arm} {v['rmse']:.1f}" for arm, v in block["daily"][day-1].items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--merge", type=Path, nargs=2)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    receipt = HERE / "runs.json"
    if args.merge:
        inputs = merge(*(json.loads(p.read_bytes()) for p in args.merge))
        encoded = (json.dumps(inputs, separators=(",", ":"), allow_nan=False) + "\n").encode()
        if args.check:
            original = json.loads(receipt.read_bytes())
            # DART regenerates the footer and retrieval time for every request.
            for y, entry in original["inputs"].items():
                for key in ("content_sha256", "url", "rows"):
                    assert inputs["inputs"][y][key] == entry[key], (y, key)
            assert inputs["rules_sha256"] == original["rules_sha256"]
            assert inputs["runs"] == original["runs"]
        else:
            with receipt.open("xb") as out:
                out.write(encoded)
    outcome = report(json.loads(receipt.read_bytes()))
    show(outcome)
    for spring in ("spring", "april_may"):
        print(spring, "plus fall:", all(r["advance"] for run in (spring, "fall") for r in outcome[run].values()))
