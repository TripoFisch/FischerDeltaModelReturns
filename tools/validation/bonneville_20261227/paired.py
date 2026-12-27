"""Sensitivity to independent lead-day matching. Never fill a measurement."""
import argparse
import json
from pathlib import Path
from statistics import fmean
import sys
import tomllib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instruments  # noqa: E402
import passage as fish  # noqa: E402
import thermal  # noqa: E402


def score_year(year, temps, boundaries):
    past = [temps[k] for k in range(year - 10, year)]
    available = [[v for v in day if v is not None] for day in zip(*past, strict=True)]
    normal = [fmean(day) if len(day) >= 8 else None for day in available]
    days = temps[year]
    by_lead = [[] for _ in range(14)]
    first, last = [], []
    possible = len(days) - 22
    recent_gap = prior_gap = issued = 0
    for start in range(9, len(days) - 13):
        recent = days[start - 5:start - 2]
        if None in recent:
            recent_gap += 1
            continue
        if None in normal[start - 5:start - 2] or None in normal[start:start + 14]:
            prior_gap += 1
            continue
        candidate = thermal.forecast(normal, recent, start)
        issued += 1
        for i in range(14):
            observed = days[start + i]
            if observed is None:
                continue
            pair = {key: [values[i]] for key, values in candidate.items()}
            pair["truth"] = [observed]
            by_lead[i].append(pair)
            (first if start - 9 < possible // 2 else last).append(pair)
    ns = list(map(len, by_lead))
    result = dict(year=year, possible=possible, starts=issued, recent_gap=recent_gap, prior_gap=prior_gap,
                  measured=ns, missing_targets=14 * issued - sum(ns))
    if min(ns) < .8 * possible:
        return dict(result, excluded="under 80% at one or more leads")

    def compare(samples):
        return {k: thermal.metric(samples, [0], k, boundaries) for k in thermal.WATER}
    result.update(daily=[compare(samples) for samples in by_lead],
                  bands={b: compare([s for day in group for s in by_lead[day]]) for b, group in fish.BANDS.items()},
                  whole=compare(first + last), within_run={"first": compare(first), "last": compare(last)})
    return result


def run(root):
    fish.RUNS["spring"] = "Sp", "spring_chinook_columbia", (4, 1), (5, 31)
    cfg = tomllib.loads(fish.RULES.read_text("utf8"))
    profile = json.loads((HERE / "instruments.json").read_bytes())
    data = {key: {} for key in instruments.SENSORS}
    for year in range(2005, 2027):
        receipt = instruments.read(root / f"river{year}.csv", year, data)
        assert profile["inputs"][str(year)]["content_sha256"] == receipt["content_sha256"]
    out = {}
    for run in ("spring", "fall"):
        name = "april_may" if run == "spring" else run
        bounds = [b["below"] for b in cfg[fish.RUNS[run][1]]["temperature_bands"][:-1]]
        temps = {y: [data["project"].get(d) for d in fish.dates(y, run)] for y in range(2005, 2027)}
        out[name] = [score_year(y, temps, bounds) for y in range(2015, 2027)]
    return dict(runs={"project": out})


def verify(data):
    for rows in data["runs"]["project"].values():
        for r in rows:
            n = r["starts"]
            assert n + r["recent_gap"] + r["prior_gap"] == r["possible"]
            assert n * 14 == r["missing_targets"] + sum(r["measured"])
            assert (min(r["measured"]) < .8 * r["possible"]) == ("excluded" in r)
            if "excluded" in r:
                continue
            for i, scores in enumerate(r["daily"]):
                assert all(score["n"] == r["measured"][i] for score in scores.values())
            for arm in thermal.WATER:
                whole = r["whole"][arm]
                assert sum(map(sum, whole["matrix"])) == sum(r["measured"]) == whole["n"]
                sq = sum(x[arm]["n"] * x[arm]["rmse"] ** 2 for x in r["daily"])
                assert abs(sq / whole["n"] - whole["rmse"]**2) < 1e-9
    return instruments.decisions(data)["project"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE / "paired.json"
    if args.directory:
        raw = (json.dumps(run(args.directory), separators=(",", ":"), allow_nan=False) + "\n").encode()
        if args.check:
            assert raw == path.read_bytes()
        else:
            with path.open("xb") as f:
                f.write(raw)
    groups = verify(json.loads(path.read_bytes()))
    for run, periods in groups.items():
        for part, row in periods.items():
            print(run, part, row["n"], row["passed"])
            if row["n"]:
                for band in ("1-3", "8-14"):
                    print(band, *(f"{k} {v:.3f}" for k, v in row["bands"][band].items()))
                print("agreement", *(f"{v:.3f}" for v in row["agreement"].values()))
    print("Eligible for prospective work", all(row["passed"] for periods in groups.values() for row in periods.values()))
