"""Screen a bounded thermometer repair offline. No network or live database path."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import closing
import csv
from datetime import datetime
from math import ceil, isfinite
from pathlib import Path
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
AU = HERE.parent/"auburn_temperature_20261227"
sys.path[:0] = [str(AU), str(AU.parent/"columbia_thermal_20261227"), str(HERE.parents[2]/"python")]

from regional import START, H, SITES, checked, instant, read, save, scan
from fdmr_store import Store, Value

KEY = ("usgs", "14211720", "water_temperature")
HOURS = set(range(600))


def accept(hour, value, status, qualifier, changed, now, lag):
    return (hour % H == 0 and value is not None and isfinite(value) and -2 <= value <= 40
            and not qualifier and status in ("Provisional", "Approved")
            and changed is not None and hour <= changed <= now-lag*H)


def versions(raw):
    archive = read(AU/"regional.json")
    refs = checked(raw, "fetch.jsonl")
    assert refs == archive["receipts"]
    output = {}
    for station in SITES["usgs"]:
        meta = scan(raw, refs, station)
        assert meta == archive["usgs"][station]
        if len(meta["instruments"]) != 1:
            continue
        with (raw/(station+".csv")).open(encoding="utf8", newline="") as f:
            records = list(csv.DictReader(f))
        times = Counter(instant(r["time"]) for r in records)
        available = {}
        for row in records:
            t = instant(row["time"])
            assert row["time_series_id"] == meta["selected"] and times[t] == 1
            change = row["last_modified"]
            if not change:
                continue
            stamp = datetime.fromisoformat(change)
            assert stamp.tzinfo is not None
            version = ceil(stamp.timestamp())
            if accept(t, float(row["value"]) if row["value"] else None, row["approval_status"],
                      row["qualifier"], version, refs[station+".csv"]["retrieved"], 0):
                available[(t-START)//H] = version
        assert set(available) == HOURS-set(meta["missing"])
        miss = read(AU/"counts.json")["counts"]["usgs"][station]["missing_or_excluded"]
        output[station] = [[h, available[h]] for h in sorted(miss) if h in available]
    return output


def gaps(known, now, lag):
    """Integer UTC hours. The receipt for a planned check cannot predate the check."""
    assert now in range(24, 601, 24) and lag in (2, 6)
    before = {h for h in known if h <= now-lag}
    if not before:
        return []
    low = max(0, min(before)+1, now-168)
    high = min(now-24, max(before)-1)
    return [h for h in range(low, high+1) if h not in known]


def test_site(held, public, issued, lag):
    assert set(issued) == public-held
    known = held.copy()
    windows = []
    for now in range(24, 601, 24):
        missing = gaps(known, now, lag)
        if not missing:
            continue
        added = [h for h in missing if h in issued and START+h*H <= issued[h] <= START+(now-lag)*H]
        known.update(added)
        windows.append(dict(check=now, first=missing[0], last=missing[-1],
                            billed=missing[-1]-missing[0]+1, recovered=added))
    assert known == held | {h for w in windows for h in w["recovered"]}
    assert len(known)-len(held) == sum(len(w["recovered"]) for w in windows)
    return dict(held=len(held), agency_only=len(public-held), local_only=len(held-public),
                new=len(known-held), unresolved=sorted(public-known), windows=windows,
                boundaries=sorted(h for h in public-held if h <= min(held) or h >= max(held)))


def simulate(stamps, lag):
    source = read(AU/"regional.json")["usgs"]
    earlier = read(AU/"counts.json")["counts"]["usgs"]
    sites, excluded = {}, {}
    for site, meta in source.items():
        counts = earlier[site]
        if len(meta["instruments"]) != 1 or counts["usable"] != sum(counts["flags"].values()):
            excluded[site] = dict(instruments=len(meta["instruments"]), stored=counts["usable"])
            continue
        held = HOURS-set(counts["missing_or_excluded"])
        assert len(held) == counts["usable"]
        agency = HOURS-set(meta["missing"])
        assert len(stamps[site]) == len(dict(stamps[site]))
        sites[site] = test_site(held, agency, dict(stamps[site]), lag)
    assert len(sites)+len(excluded) == len(SITES["usgs"]) == 17
    requests = [w for site in sites.values() for w in site["windows"]]
    total = sum(site["agency_only"] for site in sites.values())
    new = sum(site["new"] for site in sites.values())
    length = max((w["billed"] for w in requests), default=0)
    portland = sites[KEY[1]]
    passed = (total > 0 and new >= .9*total and portland["agency_only"] > 0
              and portland["new"] >= .9*portland["agency_only"] and length <= 145 and len(requests) <= 25)
    return dict(sites=sites, excluded=excluded, total=total, new=new, requests=len(requests),
                billed=sum(w["billed"] for w in requests), longest=length, passed=passed)


def write_missing(memory, values, received):
    """Insert absent timestamps only, on this study's disposable in-memory series."""
    assert memory.folder is None
    unique = Counter(v.t for v, _, _ in values)
    rows = [(v.t, v.value, v.qualifier, received) for v, changed, flag in values if unique[v.t] == 1 and
            accept(v.t, v.value, v.qualifier, flag, changed, received, 0)]
    with memory._db as db:
        sid, = db.execute("SELECT id FROM series WHERE source=? AND site=? AND parameter=? AND unit='degC'",
                          KEY).fetchone()
        cursor = db.executemany("INSERT INTO obs(series_id,t,value,qualifier,fetched_at) VALUES(?,?,?,?,?) "
                                "ON CONFLICT(series_id,t) DO NOTHING", [(sid, *row) for row in rows])
        return cursor.rowcount


def check_store():
    """Conflicting values, a missing hour, bad inputs and a repeat delivery."""
    samples = []
    for guarded in (False, True):
        with closing(Store()) as memory:
            with patch("time.time", return_value=4*H):
                memory.put_values(*KEY, "degC", [Value(0, 10., "Approved"), Value(2*H, 9., "Provisional")])
            old = memory.snapshot_values(*KEY, 0, 20*H, 4*H)
            overlap = [Value(0, 11., "Provisional"), Value(H, 10., "Approved")]
            if guarded:
                overlap.extend([Value(3*H, 5., "Approved"), Value(3*H, 6., "Provisional"),
                                Value(4*H, 7., "flagged"), Value(5*H, None, "Approved"),
                                Value(6*H, 42., "Approved"), Value(7*H, 5., "Approved")])
                overlap = [(v, v.t, None) for v in overlap]
                overlap.extend([(Value(-H, 5., 'Approved'), 9*H, None),
                                (Value(-2*H, 5., 'Approved'), 5*H, 'ice')])
                assert write_missing(memory, overlap, 6*H) == 1
                assert write_missing(memory, overlap, 6*H) == 0
            else:
                with patch("time.time", return_value=6*H):
                    memory.put_values(*KEY, "degC", overlap)
            before = memory.snapshot_values(*KEY, 0, 20*H, 6*H-1)
            after = memory.snapshot_values(*KEY, 0, 20*H, 6*H)
            assert len(after) == 3 and after[1] == (H, 10., "Approved", 6*H)
            assert (before == old and after[::2] == old) == guarded
            samples.append(dict(preserved=before == old, original=len(old), still_visible=len(before),
                                after=len(after), received=after[1][3]))
    return dict(overlap=samples[0], insert_only=samples[1])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("raw", nargs="?", type=Path)
    raw = parser.parse_args().raw
    path = HERE/"gaps.json"
    changes = versions(raw) if raw else read(path)["versions"]
    score = {str(h): simulate(changes, h) for h in (2, 6)}
    check = check_store()
    save(path, dict(versions=changes, exercise=check, delays=score,
                    passed=all(s["passed"] for s in score.values()) and check["insert_only"]["preserved"]))
    for lag, row in score.items():
        print(lag, {k: x for k, x in row.items() if k not in ("sites", "excluded")})
