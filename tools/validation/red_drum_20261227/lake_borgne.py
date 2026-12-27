"""Recover separate, effort-standardized Lake Borgne sets with explicit red drum counts."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from math import isfinite
from pathlib import Path

from river_stations import HERE, checked, distances, read, save

STATIONS = ("33", "35", "37", "64", "65", "67")
SPECIES = "2060"
NAME = "SCIAENOPS OCELLATUS"
PEAK = (9, 10, 11)
VARIABLES = ("time,latitude,longitude,SampleCode,StationCode,SubBay,GearCode,GearObservationCode,"
             "Tow_Time,SpeciesCode,TotalNumber,TotalNumberMethod,cpue,scientificName,commonName")
CATALOG = "https://gcoos4.geos.tamu.edu/erddap/tabledap/CAGES_Louisiana.csv?"


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        units = next(reader)
        assert units["latitude"] == "degrees_north" and units["longitude"] == "degrees_east"
        if "time" in units:
            assert units["time"] == "UTC" and units["Tow_Time"] == "min"
            assert units["cpue"] == "number caught hectar-1"
        yield from reader


def xy(row):
    return [float(row[k]) for k in ("longitude", "latitude")]


def sites(folder):
    stations = {}
    values = list(rows(folder / "trawl-sites.csv"))
    for row in values:
        if row["SubBay"] == "Lake Borgne":
            assert row["GearCode"] == "101" and row["Gear"] == "16' flat otter trawl"
            key = row["StationCode"]
            assert key in STATIONS and key not in stations
            stations[key] = dict(xy=xy(row), name=row["SiteName"])
    assert stations.keys() == set(STATIONS)
    return len(values), stations


def reduce_tow(tow, catalog):
    """Retain one count per species, irrespective of the number of length records."""
    identity = {tuple(r[k] for k in ("time", "StationCode", "SampleCode", "Tow_Time")) for r in tow}
    if len(identity) != 1:
        return {"reason": "inconsistent sample"}
    when, site, key, duration = identity.pop()
    assert key.isdigit() and site in STATIONS
    date = datetime.fromisoformat(when).date()
    assert 1986 <= date.year <= 2007
    result = dict(date=date.isoformat(), station=site, minutes=int(duration))
    if duration != "10":
        return result | {"reason": "duration"}
    counts = {}
    for row in tow:
        assert row["GearCode"] == "101" and row["SubBay"] == "Lake Borgne" and xy(row) == catalog[site]["xy"]
        code = row["SpeciesCode"]
        species = row["scientificName"].strip().upper()
        drum = code == SPECIES
        if not (code and species) or drum != (species == NAME) or drum != (row["commonName"] == "RED DRUM"):
            return result | {"reason": "taxon"}
        if not drum and "SCIAENOPS" in species:
            return result | {"reason": "ambiguous drum"}
        if not row["TotalNumber"].isdigit():
            return result | {"reason": "invalid species total"}
        n = int(row["TotalNumber"])
        if code in counts and counts[code] != n:
            return result | {"reason": "conflicting species totals"}
        counts[code] = n
        if drum:
            cpue = float(row["cpue"])
            assert isfinite(cpue) and cpue >= 0 and (cpue > 0) == (n > 0)
    if SPECIES not in counts:
        return result | {"reason": "no explicit drum row"}
    flags = sorted({r["GearObservationCode"] for r in tow})
    return result | dict(number=counts[SPECIES], species=len(counts), notes=flags,
                         reason="ok" if flags == ["0"] else "gear note")


def count(events):
    return dict(tows=len(events), dates=len({r["date"] for r in events}),
                years=len({r["date"][:4] for r in events}),
                peak=sum(int(r["date"][5:7]) in PEAK for r in events),
                detections=sum(r["number"] > 0 for r in events), individuals=sum(r["number"] for r in events),
                positive_dates=len({r["date"] for r in events if r["number"] > 0}))


def support(events, minimum_years):
    ok = [r for r in events if r["reason"] == "ok"]
    notes = [r for r in events if r["reason"] == "gear note"]
    by_station = {s: count([r for r in ok if r["station"] == s]) for s in STATIONS}
    g = count(ok)
    passed = (g["years"] >= minimum_years and g["tows"] >= 100 and g["detections"] >= 15
              and g["positive_dates"] >= 10 and min(g["peak"], g["tows"] - g["peak"]) >= 20)
    return dict(total=g, by_station=by_station, exclusions=dict(Counter(r["reason"] for r in events)),
                gear_notes=count(notes), qualified=passed)


def summarize(tows):
    out = {}
    for label, a, b, k in (("early", 1986, 1997, 5), ("late", 1998, 2007, 3)):
        block = [t for t in tows.values() if a <= int(t["date"][:4]) <= b]
        out[label] = support(block, k)
    return out


def capture(folder):
    refs = checked(folder, "fetch.jsonl")
    assert refs["trawls.csv"]["url"] == CATALOG + VARIABLES + "&SubBay=%22Lake%20Borgne%22"
    metadata = read(folder / "gcoos.json")["table"]["rows"]
    assert [r[4] for r in metadata if r[1:3] == ["NC_GLOBAL", "license"]] == [
        "https://creativecommons.org/publicdomain/zero/1.0/legalcode"]
    size, selected = sites(folder)
    geometry = distances({k: v["xy"] for k, v in selected.items()})
    grouped = defaultdict(list)
    names = {}
    for record in rows(folder / "trawls.csv"):
        species = record["scientificName"]
        assert names.setdefault(record["SpeciesCode"], species) == species
        grouped[record["SampleCode"]].append(record)
    grouped_events = {k: reduce_tow(group, selected) for k, group in grouped.items()}
    assert all("date" in r for r in grouped_events.values())
    return dict(receipts=refs, station_records=size, stations=selected, geography=geometry,
                red_drum=names[SPECIES], rows=sum(map(len, grouped.values())), tows=grouped_events)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?")
    args = parser.parse_args()
    if args.folder:
        save(HERE / "tows.json", capture(args.folder))
    archive = read(HERE / "tows.json")
    result = summarize(archive["tows"])
    save(HERE / "support.json", result)
    print({s: row["metres"] for s, row in archive["geography"].items()})
    for name, g in result.items():
        print(name, g["total"], g["gear_notes"], g["exclusions"], g["qualified"])
        print({k: (r["tows"], r["detections"]) for k, r in g["by_station"].items()})
