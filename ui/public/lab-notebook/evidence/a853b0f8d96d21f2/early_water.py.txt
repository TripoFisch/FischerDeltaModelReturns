"""A pre-outcome snapshot at Morgan City. Reads no water after the registered cutoff."""
import argparse
from collections import Counter
from datetime import datetime
from math import ceil, isclose, isfinite
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import csv

from morgan_water import DAY, DELAYS, H, HERE, SITE, SOURCE, checked, instant, prior, read, save

INPUT = instant("2026-12-27T12:00Z")
START = instant("2026-12-28T00:00Z")
CYCLE = INPUT-12*H
LAST = START+14*DAY


def check_hours(values, acquired):
    tests = {}
    for lag in DELAYS:
        row = prior(values, INPUT, lag)
        t = row["latest"]
        row["change_pair"] = (t is not None and t-DAY in values and values[t-DAY][1] <= INPUT)
        tests[str(lag)] = row
    ok = acquired < START and all(s["ok"] and s["change_pair"] for s in tests.values())
    return dict(delays=tests, qualified=ok)


def capture(folder):
    ref = checked(folder, "fetch.jsonl")["before.csv"]
    url = urlsplit(ref["url"])
    assert url.hostname == "api.waterdata.usgs.gov" and url.path.endswith("/continuous/items")
    query = parse_qs(url.query)
    assert query["monitoring_location_id"] == ["USGS-" + SITE] and query["parameter_code"] == ["00010"]
    start, stop = map(instant, query["time"][0].split("/"))
    assert start == instant("2026-12-23T00:00Z") and stop == INPUT
    raw = read(SOURCE)
    series, = raw["usgs"][SITE]["00010"]
    point = raw["points"][SITE]["lon_lat"]
    values, flags = {}, Counter()
    last = start-1
    with (folder / "before.csv").open("r", newline="", encoding="utf8") as stream:
        for i, row in enumerate(csv.DictReader(stream), 1):
            assert i < 10000 and row["time_series_id"] == series["id"]
            assert row["monitoring_location_id"] == "USGS-" + SITE and row["parameter_code"] == "00010"
            assert row["statistic_id"] == "00011" and row["unit_of_measure"] == "degC"
            assert all(isclose(float(row[k]), x, abs_tol=1e-7) for k, x in zip(("x", "y"), point))
            t = instant(row["time"])
            assert last < t <= INPUT
            last = t
            if t % H:
                flags["off_hour"] += 1
            elif row["qualifier"] or row["approval_status"] not in ("Provisional", "Approved"):
                flags["flagged"] += 1
            elif not row["value"] or not row["last_modified"]:
                flags["missing"] += 1
            else:
                m = datetime.fromisoformat(row["last_modified"])
                assert m.tzinfo is not None
                if ceil(m.timestamp()) > INPUT:
                    flags["revised_after_cutoff"] += 1
                    continue
                v = float(row["value"])
                assert isfinite(v) and -2 <= v <= 40
                flags[row["approval_status"]] += 1
                values[t] = (v, ceil(m.timestamp()))
    return dict(input=INPUT, first=START, end_exclusive=LAST, receipt=ref, flags=dict(flags),
                readings=[[t, v, m] for t, (v, m) in values.items()], **check_hours(values, ref["retrieved"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    state = capture(parser.parse_args().folder)
    save(HERE / "prior.json", state)
    print(state["flags"], state["delays"], state["qualified"])
