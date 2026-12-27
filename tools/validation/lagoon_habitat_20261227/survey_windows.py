"""Freeze the survey windows from coverage and fetch only the specified GEFS messages."""

from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
import sys

from lagoon_pairs import measured
from veneto_sources import HERE, read, save
from intake_columbia import H, instant

sys.path.insert(0, str(HERE.parent / "longview_weather_20261227"))
import air_archive as raw

TRAIN = range(2018, 2023)
TEST = (2024, 2025)
LEADS = range(1, 15)
REQUEST = HERE / "windows.json"


def quarter(d):
    return 1 + (d.month - 1)//3


def select(found):
    earlier = defaultdict(list)
    for site, d in found:
        if d.year in TRAIN:
            earlier[site].append(d)
    supported = sorted(s for s, ds in earlier.items() if len(ds) >= 12
                       and len({d.year for d in ds}) >= 3 and len({quarter(d) for d in ds}) == 4)
    daily = Counter(d for site, d in found if site in supported and d.year in TEST)
    targets = {}
    for y in TEST:
        for q in range(1, 5):
            ds = sorted((d for d, n in daily.items() if d.year == y and quarter(d) == q and n >= 3),
                        key=lambda d: (-daily[d], d))
            for d in ds[:2]:
                targets[str(d)] = daily[d]
    return supported, targets


def plan(found):
    sites, selected = select(found)
    inventory = read(HERE / "inventory.json")["receipts"]
    stamps = {str(y): int(parsedate_to_datetime(inventory[f"probe{y}.csv"]["modified"][0]).timestamp())
              for y in range(2018, 2026)}
    records = {site: {str(d): row[4] for (s, d), row in sorted(found.items())
                      if s == site and (d.year < 2025 or str(d) in selected)} for site in sites}
    return dict(sites=sites, targets=selected, versions=stamps, water_c=records)


def timing(target, lead):
    assert lead in LEADS
    origin_day = date.fromisoformat(target) - timedelta(days=lead)
    issue = instant(str(origin_day) + "T12:00Z")
    return issue, issue + 9*H, range(24*lead-18, 24*lead+1, 6)


def action(folder, request):
    issue, lead = request
    # The archive helper names files using 03 UTC the following day.
    # Its success label is discarded. The actual cutoff is six hours earlier.
    label = issue + 15*H
    receipt = raw.location(folder, label, lead) / "receipt.json"
    if not receipt.is_file():
        status = raw.record(folder, label, lead)
        if not receipt.is_file():
            return status
    data = read(receipt)
    assert data["url"] == raw.source_url(issue, "c00", lead)
    stamp = max(data[k]["modified"] for k in ("index", "field"))
    return "ready" if stamp <= issue + 9*H else "late"


def capture(folder):
    windows = read(REQUEST)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for target in sorted(windows["targets"]):
            tasks = []
            for lead in LEADS:
                issue, cutoff, hours = timing(target, lead)
                assert all(v < cutoff for k, v in windows["versions"].items() if int(k) in TRAIN)
                tasks.extend((issue, h) for h in hours)
            outcome = Counter(pool.map(lambda t: action(folder, t), tasks))
            print(target, outcome.most_common(4), flush=True)
            if not outcome["ready"] + outcome["late"]:
                break


if __name__ == "__main__":
    if sys.argv[1] == "select":
        windows = plan(measured(Path(sys.argv[2]))[0])
        save(REQUEST, windows)
        print(len(windows["sites"]), windows["targets"])
    elif sys.argv[1] == "capture":
        capture(Path(sys.argv[2]))
