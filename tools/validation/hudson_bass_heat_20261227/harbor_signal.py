"""Check whether a harbor-wide, pre-trip temperature signal has enough interview support."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
import hashlib
import json
from math import isfinite
from pathlib import Path
from statistics import fmean
import sys
import zipfile

from fdmr_plugins.biology import fishing

HERE = Path(__file__).resolve().parent
SURVEY = HERE.parent / "hudson_bass_20261227"
HEAT = HERE.parent / "harbor_heat_20261227/stations.json"
sys.path.insert(0, str(SURVEY))
import interviews

BOATS = SURVEY / "boat-monthly.json"
SITES = ("8518750", "8519483", "8531680")
PERIODS = {"earlier": range(2014, 2020), "later": range(2021, 2026)}
DELAYS = (2, 6)
LEADS = range(1, 15)
KEYS = [(lag, lead) for lag in DELAYS for lead in LEADS]
DAY = timedelta(days=1)
RULE = HERE.parents[2] / "regions/ny-harbor/fishing.toml"


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    if path.exists():
        assert read(path) == data
        return
    with path.open("xb") as f:
        f.write((json.dumps(data, indent=2, allow_nan=False) + "\n").encode())


def source_hashes():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (HEAT, BOATS, RULE)}


def window(origin, delay, hourly):
    """Origin is 04 UTC on the date. Count the last eligible whole hour once."""
    end = 24 * origin.toordinal() + 4 - delay
    readings = [hourly[h] for h in range(end - 23, end + 1) if h in hourly]
    if len(readings) >= 20:
        return fmean(readings)
    return None


def combine(scores):
    """Reduce station ratings to an area indicator before opening the interviews."""
    seen = [site for site in SITES if site in scores]
    present = tuple(seen)
    if len(seen) < 2:
        return None, present, False
    ratings = [scores[site] for site in seen]
    assert all(0 < r <= 1 for r in ratings)
    return fmean(ratings), present, min(ratings) != max(ratings)


def harbor():
    raw = read(HEAT)["hourly"]
    assert set(raw) == set(SITES)
    bands = fishing.load(RULE.parent)["hudson_striped_bass"]["temperature_bands"]
    assert all("score_in_migration" not in b for b in bands)
    origins = sorted({date(y, 1, 1) + i*DAY for years in PERIODS.values() for y in years
                      for i in range(-13, (date(y+1, 1, 1)-date(y, 1, 1)).days)})
    scores = {(d, lag): {} for d in origins for lag in DELAYS}
    for site in SITES:
        series = {}
        for stamp, hours in raw[site].items():
            assert len(hours) == 24
            first = date.fromisoformat(stamp).toordinal() * 24
            for i, v in enumerate(hours):
                if v is not None:
                    assert isfinite(v)
                    series[first+i] = v
        valid = [(key, v) for key in scores if (v := window(*key, series)) is not None]
        ratings = fishing.band_score([v for _, v in valid], bands, False, "temperature_bands")
        for (key, _), score in zip(valid, ratings, strict=True):
            scores[key][site] = float(score)
    return {key: combine(row) for key, row in scores.items()}


def grouped_days(folder):
    """Check every monthly aggregate and exclusion before returning any date groups."""
    prior = read(BOATS)
    assert interviews.receipts(folder) == prior["receipts"]
    groups = {}
    for years in PERIODS.values():
        for year in years:
            removed, daily = Counter(), defaultdict(Counter)
            with zipfile.ZipFile(folder / interviews.archive(year)) as z:
                for wave in range(1, 7):
                    for d, values in interviews.screen(z, year, wave, removed, True):
                        assert d.year == year
                        daily[d].update(values)
            months = defaultdict(Counter)
            for d, row in sorted(daily.items()):
                m = months[str(d.month)]
                m.update(row)
                m["days"] += 1
                m["positive_days"] += int(row["positive"] > 0)
                groups[d] = row["trips"], row["positive"]
            assert prior["years"][str(year)] == dict(exclusions=dict(removed), months=dict(months))
    return groups


def eligible_days(daily, signals):
    selected = {}
    for d, (trips, hits) in daily.items():
        values = {(lag, lead): signals[d - (lead-1)*DAY, lag] for lag, lead in KEYS}
        if all(s[0] is not None for s in values.values()):
            selected[d] = (trips, hits, values)
    return selected


def support(daily, chosen, period):
    years = PERIODS[period]
    by_year = {}
    for year in years:
        total = sum(n for d, (n, _) in daily.items() if d.year == year)
        good = [n for d, (n, _, _) in chosen.items() if d.year == year]
        by_year[str(year)] = dict(sample=total, kept=sum(good), dates=len(good))
    counters = {}
    failures = []
    for lag, lead in KEYS:
        key = f"{lag}h-{lead}"
        cases = [d for d in chosen if d.year in years]
        different = [d for d in cases if chosen[d][2][lag, lead][2]]
        lower = [d for d in cases if chosen[d][2][lag, lead][0] < 1]
        counts = {s: sum(s in chosen[d][2][lag, lead][1] for d in cases) for s in SITES}
        trips = sum(chosen[d][0] for d in lower)
        counters[key] = dict(station_days=counts, disagreement_days=len(different),
                             below_one_dates=len(lower), below_one_trips=trips)
        if trips < 20 or len(lower) < 10:
            failures.append(key)
    total = sum(y["sample"] for y in by_year.values())
    kept = sum(y["kept"] for y in by_year.values())
    dates = sum(y["dates"] for y in by_year.values())
    ok_years = sum(y["kept"] >= 20 for y in by_year.values())
    if not total or kept < 0.6*total:
        failures.append("coverage")
    if ok_years < (4 if period == "earlier" else 3):
        failures.append("years")
    return dict(annual=by_year, sample=total, kept=kept, dates=dates, series=counters,
                failed=failures, qualified=not failures)


def extract(folder):
    signals = harbor()
    daily = grouped_days(folder)
    chosen = eligible_days(daily, signals)
    periods = {p: support(daily, chosen, p) for p in PERIODS}
    ok = all(g["qualified"] for g in periods.values())
    return dict(hashes=source_hashes(), periods=periods, qualified=ok), chosen


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    report, _ = extract(parser.parse_args().folder)
    save(HERE / "coverage.json", report)
    for key, group in report["periods"].items():
        print(key, group["sample"], group["kept"], group["dates"], group["failed"])
        print(group["annual"])
        for k in ("below_one_dates", "below_one_trips", "disagreement_days"):
            a = [s[k] for s in group["series"].values()]
            print(k, min(a), max(a))
