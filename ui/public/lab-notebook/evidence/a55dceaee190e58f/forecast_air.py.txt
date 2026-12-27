"""Verify timing, coordinates, source bytes and usable leads for the Venice weather replay."""

from collections import Counter
from datetime import date
from hashlib import sha256
from pathlib import Path
import sys

from survey_windows import H, HERE, LEADS, REQUEST, TEST, quarter, raw, read, save, timing
from weather_inputs import check_grib


def value(folder, issue, lead):
    from rasterio.io import MemoryFile
    from rasterio.windows import Window

    root = raw.location(folder, issue + 15*H, lead)
    if not (root / "receipt.json").is_file():
        return dict(lead=lead, missing=True)
    receipt = read(root / "receipt.json")
    assert receipt["url"] == raw.source_url(issue, "c00", lead) and receipt["lead"] == lead
    frame = (root / "temperature.grib2").read_bytes()
    index = (root / "index.idx").read_bytes()
    start, end = raw.bounds(index, issue, lead)
    assert receipt["range"] == [start, end] and len(frame) == end - start
    assert frame[:4] == b"GRIB" and frame[7] == 2 and frame[-4:] == b"7777"
    assert int.from_bytes(frame[8:16], "big") == len(frame)
    for label, payload in (("index", index), ("field", frame)):
        meta = receipt[label]
        assert meta["sha256"] == sha256(payload).hexdigest()
        assert issue <= meta["modified"] <= meta["retrieved"]
    ready = max(receipt[k]["modified"] for k in ("index", "field"))
    if ready > issue + 9*H:
        return dict(receipt=receipt, late=True)
    with MemoryFile(frame) as mem, mem.open() as ds:
        assert ds.shape == (361, 720) and ds.crs.is_geographic and ds.count == 1
        assert tuple(ds.transform)[:6] == (.5, 0., -180.25, 0., -.5, 90.25)
        check_grib(ds.tags(1), issue, lead)
        assert tuple(ds.xy(89, 385)) == (12.5, 45.5)
        celsius = float(ds.read(1, window=Window(385, 89, 1, 1))[0, 0])
        assert -80 <= celsius <= 60
    return dict(receipt=receipt, celsius=round(celsius, 6), seconds_before_cutoff=issue+9*H-ready)


def extract(folder, windows):
    records = {}
    for target in sorted(windows["targets"]):
        cases = {}
        for day in LEADS:
            issue, cutoff, hours = timing(target, day)
            cases[str(day)] = dict(issue=issue, cutoff=cutoff, fields=[value(folder, issue, h) for h in hours])
        records[target] = cases
    return records


def assess(records, windows):
    assert set(records) == set(windows["targets"])
    eligible = []
    statuses = Counter()
    for target, cases in records.items():
        assert set(cases) == set(map(str, LEADS))
        complete = True
        for day, block in cases.items():
            issue, cutoff, hours = timing(target, int(day))
            assert block["issue"] == issue and block["cutoff"] == cutoff
            for h, row in zip(hours, block["fields"], strict=True):
                if row.get("missing"):
                    assert h == row["lead"]
                    statuses["missing"] += 1
                    complete = False
                    continue
                meta = row["receipt"]
                assert meta["url"] == raw.source_url(issue, "c00", h) and meta["lead"] == h
                margin = cutoff - max(meta[k]["modified"] for k in ("index", "field"))
                if margin < 0:
                    assert row.get("late") and "celsius" not in row
                    statuses["late"] += 1
                    complete = False
                else:
                    assert margin == row["seconds_before_cutoff"] and -80 <= row["celsius"] <= 60
                    statuses["on_time"] += 1
        if complete:
            eligible.append(target)
    yearly = Counter(date.fromisoformat(d).year for d in eligible)
    quarters = sorted({quarter(date.fromisoformat(d)) for d in eligible})
    n = sum(windows["targets"][d] for d in eligible)
    qualifies = len(eligible) >= 8 and all(yearly[y] >= 3 for y in TEST) and len(quarters) == 4 and n >= 40
    return dict(eligible=eligible, sites_and_dates=n, quarters=quarters, counts=dict(statuses), passed=qualifies)


if __name__ == "__main__":
    path = HERE / "weather.json"
    request = read(REQUEST)
    if len(sys.argv) == 2:
        rows = extract(Path(sys.argv[1]), request)
        save(path, dict(records=rows, audit=assess(rows, request)))
    result = read(path)
    assert assess(result["records"], request) == result["audit"]
    print(result["audit"])
