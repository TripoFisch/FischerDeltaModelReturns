"""Verify the actual NOAA air forecasts and reference dates before testing a water response."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re

from capture_air import STEPS, raw, source, starts
from morgan_water import H, HERE, SOURCE, checked, read, save
from morgan_memory import quarter
from intake_columbia import distance, original_time
from weather_inputs import check_grib


def nearby(archive, xy):
    x, y = xy
    table = (archive / "index.html").read_text(encoding="utf8")
    names = set(re.findall(r'href="([A-Z0-9]{11})\.csv"', table))
    candidates = []
    for line in (archive / "stations.txt").read_text(encoding="utf8").splitlines():
        site = line[:11]
        if site not in names:
            continue
        lat, lon = float(line[12:20]), float(line[21:30])
        metres = distance(y, x, lat, lon)
        if metres <= 50000:
            candidates.append((metres, site, line[41:71].strip()))
    return sorted(candidates)


def normals(archive, folder, xy):
    refs = checked(archive, "fetch.jsonl")
    metadata = {key: refs[key] for key in ("index.html", "readme.txt", "stations.txt")}
    sources = checked(folder, "fetch.jsonl")
    selected = None
    inventory = []
    for metres, station, name in nearby(archive, xy):
        entry = dict(site=station, distance_m=metres, name=name)
        inventory.append(entry)
        if selected is not None:
            continue
        filename = station + ".csv"
        ref = sources[filename]
        assert ref["url"] == metadata["index.html"]["url"] + filename
        values, flags, positions = {}, Counter(), set()
        with (folder / filename).open(newline="", encoding="utf8") as f:
            for row in csv.DictReader(f):
                assert row["STATION"] == station
                positions.add((float(row["LONGITUDE"]), float(row["LATITUDE"])))
                key = row["DATE"]
                assert key == row["month"] + "-" + row["day"] and key not in values
                flag = row.get("comp_flag_DLY-TAVG-NORMAL", "").strip()
                flags[flag or "missing"] += 1
                if (flag == "S" and int(row["years_DLY-TAVG-NORMAL"]) >= 24
                        and not row["meas_flag_DLY-TAVG-NORMAL"].strip()):
                    values[key] = (float(row["DLY-TAVG-NORMAL"]) - 32)*5/9
        pos, = positions
        measured = distance(xy[1], xy[0], pos[1], pos[0])
        entry.update(flags=dict(flags), dates=len(values), location=list(pos), separation_m=measured,
                     published=original_time(ref))
        if measured <= 50000 and len(values) == 366 and original_time(ref) < min(starts()):
            selected = dict(site=station, celsius=values)
    return dict(files=metadata | sources, sites=inventory, selected=selected)


def sample(values, xy):
    """Bilinear interpolation from the four cells surrounding USGS 07381600."""
    u, v = (xy[0]+91.5)*2, (30.-xy[1])*2
    assert 0 <= u <= 1 and 0 <= v <= 1 and all(-80 <= t <= 60 for row in values for t in row)
    top, bottom = values
    return (1-v)*((1-u)*top[0] + u*top[1]) + v*((1-u)*bottom[0] + u*bottom[1])


def extract_message(folder, issue, lead, xy, match=raw.bounds):
    from rasterio.io import MemoryFile
    from rasterio.windows import Window

    rec = read(folder / "receipt.json")
    assert rec["lead"] == lead and rec["url"] == raw.source_url(issue, "c00", lead)
    idx = (folder / "index.idx").read_bytes()
    data = (folder / "temperature.grib2").read_bytes()
    begin, end = match(idx, issue, lead)
    assert [begin, end] == rec["range"] and len(data) == end-begin
    assert data[:4] == b"GRIB" and data[7] == 2 and data[-4:] == b"7777"
    assert int.from_bytes(data[8:16], "big") == len(data)
    for key, payload in (("index", idx), ("field", data)):
        assert sha256(payload).hexdigest() == rec[key]["sha256"]
        assert issue <= rec[key]["modified"] <= rec[key]["retrieved"]
    ready = max(rec[k]["modified"] for k in ("index", "field"))
    with MemoryFile(data) as mem, mem.open() as ds:
        assert ds.shape == (361, 720) and ds.count == 1 and ds.crs.is_geographic
        check_grib(ds.tags(1), issue, lead)
        assert tuple(ds.xy(120, 177)) == (-91.5, 30.) and tuple(ds.xy(121, 178)) == (-91., 29.5)
        cells = ds.read(1, window=Window(177, 120, 2, 2), masked=True)
        assert cells.count() == 4
        value = round(sample(cells.tolist(), xy), 6)
    return rec, ready, value


def collect(folder, previous, archive, local):
    xy = read(SOURCE)["points"]["07381600"]["lon_lat"]
    reference = normals(archive, local, xy)
    runs = []
    count = [0]*3
    for start in starts():
        issue = start-12*H
        receipts, usable, ready = [], [], []
        for lead in STEPS:
            root = source(folder, previous, start, lead)
            if not (root / "receipt.json").exists():
                continue
            record, time, value = extract_message(root, issue, lead, xy)
            receipts.append(record)
            ready.append(time)
            if time <= start:
                usable.append([issue + lead*H, value])
        ok = len(usable) == len(STEPS)
        count[quarter(start)-2] += int(ok)
        runs.append(dict(start=start, issue=issue, ready=max(ready, default=None), on_time=len(usable),
                         complete=ok, receipts=receipts, series=usable if ok else []))
    qualified = reference["selected"] is not None and min(count) >= 5 and sum(count) >= 20
    return dict(location=xy, reference=reference, runs=runs, quarterly=count, qualified=qualified)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("earlier", type=Path)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("local", type=Path)
    args = parser.parse_args()
    result = collect(args.folder, args.earlier, args.catalogue, args.local)
    save(HERE / "air.json", result)
    print(result["quarterly"], result["qualified"], result["reference"]["sites"])
    print(min((r["start"]-r["ready"])/3600 for r in result["runs"] if r["complete"]))
