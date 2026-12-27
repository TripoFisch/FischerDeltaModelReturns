"""Capture original weather for the one predeclared December experiment."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import argparse

from capture_air import raw
from early_water import CYCLE, INPUT, START, HERE, read, save
from morgan_water import SOURCE
from morgan_air import extract_message

HOURS = tuple(range(6, 361, 6))


def bounds(index, issue, lead):
    assert issue == CYCLE and lead in HOURS and 0 < len(index) <= 256000
    lines = index.decode("ascii").splitlines()
    offsets = [int(line.split(":")[1]) for line in lines]
    assert offsets == sorted(set(offsets))
    suffix = f":d=2026122700:TMP:2 m above ground:{lead} hour fcst:ENS=low-res ctl"
    i, = [i for i, line in enumerate(lines) if line.strip().endswith(suffix)]
    assert 0 < offsets[i+1]-offsets[i] <= 2000000
    return offsets[i], offsets[i+1]


def obtain(root, lead):
    folder = raw.location(root, INPUT, lead)
    manifest = folder / "receipt.json"
    if manifest.exists():
        return
    assert datetime.now(timezone.utc).timestamp() < START
    url = raw.source_url(CYCLE, "c00", lead)
    index, a = raw.fetch(url + ".idx")
    begin, end = bounds(index, CYCLE, lead)
    message, b = raw.fetch(url, begin, end)
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in (("index.idx", index), ("temperature.grib2", message)):
        file = folder / name
        if file.exists():
            assert file.read_bytes() == data
        else:
            with file.open("xb") as f:
                f.write(data)
    save(manifest, dict(lead=lead, index=a, field=b, range=[begin, end], url=url))


def capture(folder):
    assert read(HERE / "prior.json")["qualified"]
    xy = read(SOURCE)["points"]["07381600"]["lon_lat"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda l: obtain(folder, l), HOURS))
    receipts, values, availability = [], [], []
    for lead in HOURS:
        path = raw.location(folder, INPUT, lead)
        ref, ready, value = extract_message(path, CYCLE, lead, xy, match=bounds)
        receipts.append(ref)
        assert all(ref[key]["retrieved"] < START for key in ("index", "field"))
        availability.append(ready)
        if ready <= INPUT:
            values.append([CYCLE + lead*3600, value])
    ok = len(values) == len(HOURS)
    return dict(receipts=receipts, complete=ok, ready=max(availability), issue=CYCLE, start=INPUT,
                values=values if ok else [], supported=len(values))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    snapshot = capture(p.parse_args().folder)
    save(HERE / "prior_air.json", snapshot)
    print(snapshot["supported"], snapshot["ready"], snapshot["complete"])
