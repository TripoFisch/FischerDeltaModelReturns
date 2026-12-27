"""Read archived assumptions for the same river issues and inventory field inputs."""

from collections import Counter, defaultdict
from contextlib import closing
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

from fdmr_runner import ledger

START = int(datetime(2015, 1, 1, tzinfo=timezone.utc).timestamp())
END = int(datetime(2024, 12, 1, tzinfo=timezone.utc).timestamp())


def read(path):
    return closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True))


def archive(store, data):
    result = {}
    for region, rows in data["complete"].items():
        issues = defaultdict(set)
        for day, test, reach, _, _, parameter, *extra in rows:
            if day == 1 and test == "hold" and parameter == "discharge":
                for issue, *_ in extra[-1]:
                    issues[issue].add(reach)
        if not issues:
            continue
        group = {}
        with read(store / "ledger" / (region + ".sqlite")) as db:
            for issue, names in sorted(issues.items()):
                kind = "live:ours" if region == "sf-bay-delta" else "live"
                made, = db.execute("SELECT made FROM cycles WHERE cycle=? AND kind=?", (issue, kind)).fetchone()
                records = ledger._made(made)["reaches"]
                group[issue] = {r["id"]: [
                    [a["input"], a["how"]] for a in r.get("assumptions", [])
                    if isinstance(a, dict) and any(word in a.get("input", "").lower()
                                                   for word in ("flow", "release", "discharge", "rain", "weather"))
                ] for r in records if r["id"] in names}
                assert set(group[issue]) == names
        result[region] = group
    return result


def historical(store):
    result = defaultdict(dict)
    with read(store / "fdmr.sqlite") as db:
        rows = db.execute("""
          SELECT s.source, s.parameter, strftime('%Y',o.t,'unixepoch'), count(distinct s.site), count(*)
          FROM series AS s JOIN obs AS o ON s.id=o.series_id
          WHERE s.parameter IN ('water_temperature','air_temperature','dew_point','wind_speed','cloud_cover')
          AND o.value IS NOT NULL AND o.t >= ? AND o.t < ?
          GROUP BY 1,2,3 ORDER BY 1,2,3""", (START, END))
        for source, parameter, year, sites, samples in rows:
            result[year][source + "/" + parameter] = [sites, samples]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1] / "forecast_horizons/stations.json"
    data = json.loads(path.read_bytes())
    result = dict(regions=archive(args.store, data), thermal=historical(args.store))
    print({k: len(v) for k, v in result["regions"].items()})
    for year, group in result["thermal"].items():
        totals = Counter()
        for name, (_, n) in group.items():
            totals[name.split("/")[-1]] += n
        print(year, dict(totals))
    with args.destination.open("x", encoding="utf8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        out.write("\n")
