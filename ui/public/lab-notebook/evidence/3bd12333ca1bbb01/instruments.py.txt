"""Independent daily project and forebay verification including 2026."""
import argparse
import csv
from datetime import date
import hashlib
import json
from pathlib import Path
from statistics import fmean
import sys
import tomllib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import passage  # noqa: E402
import thermal  # noqa: E402
from check_thermal import group  # noqa: E402

QUERY = "https://www.cbr.washington.edu/dart/cs/php/rpt/river_daily.php?outputFormat=csv&year=YEAR&proj=BON&span=no&startdate=1%2F1&enddate=12%2F31&syear=YEAR&eyear=YEAR"
SENSORS = {"forebay": "Temperature (C)", "project": "Temp (Scroll Case) (C)"}


def read(path, year, records):
    raw = path.read_bytes()
    lines = raw.decode("utf-8-sig").splitlines()
    assert f"{year} River Environment Daily Average Measurements at Bonneville Forebay (Columbia)" in lines
    stamp = next(s for s in lines if s.startswith("Generated "))
    assert "DART River Environment" in stamp and any("U.S. Army Corps of Engineers" in s for s in lines)
    head = lines[:lines.index("Notes:")]
    data = list(csv.DictReader(head))
    seen = set()
    for row in data:
        d = date.fromisoformat(row["Date"])
        assert row["Project"] == "BON" and d.year == year
        for sensor, name in SENSORS.items():
            try:
                t = float(row[name])
            except ValueError:
                t = None
            records[sensor][d] = t if t is not None and 0 <= t <= 35 and d not in seen else None
        seen.add(d)
    digest = hashlib.sha256(("\n".join(head) + "\n").encode()).hexdigest()
    return dict(url=QUERY.replace("YEAR", str(year)), generated=stamp.split(". DART")[0],
                file_sha256=hashlib.sha256(raw).hexdigest(), content_sha256=digest, rows=len(data))


def overlap(values, older, dates):
    common = [values[d] - older[d] for d in dates
              if values.get(d) is not None and older.get(d) is not None]
    return dict(coverage=sum(values.get(d) is not None for d in dates), expected=len(dates),
                shared=len(common), bias=fmean(common) if common else None,
                rmse=passage.rmse(common) if common else None)


def study(folder):
    cfg = tomllib.loads(passage.RULES.read_text("utf8"))
    prior = json.loads((HERE / "runs.json").read_bytes())
    assert hashlib.sha256(passage.RULES.read_bytes()).hexdigest() == prior["rules_sha256"]
    out = dict(inputs={}, comparisons={}, runs={})
    records = {key: {} for key in SENSORS}
    older = {}
    for year in range(2005, 2027):
        out["inputs"][str(year)] = read(folder / f"river{year}.csv", year, records)
        if year < 2026:
            _, source = passage.read_year(folder / f"BON{year}.csv", year, older)
            assert source["content_sha256"] == prior["inputs"][str(year)]["content_sha256"]
    for sensor, values in records.items():
        out["comparisons"][sensor] = {}
        out["runs"][sensor] = {}
        for run in ("spring", "fall"):
            name = "april_may" if run == "spring" else run
            bounds = [b["below"] for b in cfg[passage.RUNS[run][1]]["temperature_bands"][:-1]]
            dates = {k: passage.dates(k, run) for k in range(2005, 2027)}
            annual = {k: [values.get(d) for d in days] for k, days in dates.items()}
            out["comparisons"][sensor][name] = {str(k): overlap(values, older, days) for k, days in dates.items()}
            out["runs"][sensor][name] = [thermal.heat(y, annual, bounds) for y in range(2015, 2027)]
    return out


def decisions(data):
    checks = {}
    for sensor, runs in data["runs"].items():
        outcomes = {}
        for run, rows in runs.items():
            assert [r["year"] for r in rows] == list(range(2015, 2027))
            outcomes[run] = {}
            for key, period in {**passage.PERIODS, "forward": [2026]}.items():
                selected = [r for r in rows if r["year"] in period and "excluded" not in r]
                outcomes[run][key] = group(selected, True, minimum=1 if key == "forward" else 4)
        checks[sensor] = outcomes
    return checks


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE / "instruments.json"
    if args.directory:
        passage.RUNS["spring"] = "Sp", "spring_chinook_columbia", (4, 1), (5, 31)
        raw = (json.dumps(study(args.directory), separators=(",", ":"), allow_nan=False) + "\n").encode()
        if args.check:
            original, new = json.loads(path.read_bytes()), json.loads(raw)
            for year, source in original["inputs"].items():
                assert source["content_sha256"] == new["inputs"][year]["content_sha256"]
            assert original["comparisons"] == new["comparisons"]
            assert original["runs"] == new["runs"]
        else:
            with path.open("xb") as out:
                out.write(raw)
    checks = decisions(json.loads(path.read_bytes()))
    for sensor, groups in checks.items():
        for run, parts in groups.items():
            for period, values in parts.items():
                print(sensor, run, period, values["n"], values["passed"], end=" ")
                for band in ("1-3", "8-14"):
                    if values["n"]:
                        print(band, *(f"{arm} {x:.3f}" for arm, x in values["bands"][band].items()), end=" ")
                if values["n"]:
                    print("agreement", *(f"{x:.3f}" for x in values["agreement"].values()), end=" ")
                print()
        print(sensor, "advance", all(g["passed"] for groups_by_run in groups.values()
                                    for g in groups_by_run.values()))
