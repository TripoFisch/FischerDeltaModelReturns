"""Issue once from strict source clocks. Keep rejected attempts separate."""
from __future__ import annotations

import argparse
from email.utils import parsedate_to_datetime
from pathlib import Path
import time
from urllib.request import urlopen

import numpy as np

from issued_weather import CLOSE, CUTOFF, DAY, HERE, PRIOR, SLOTS
from freeze_panel import forecast
from panel_files import count, requests
from pressure_guard import SECONDS
from pressure_messages import SITES, digest, read, require, write
from records import one_cycle

SITE = "MRZ"
STATION = SITES[SITE][0]


def lookback(base, slot):
    folder = base/"history"/DAY/STATION
    folder.mkdir(parents=True)
    for product, url in requests(DAY,SITE,False):
        start = int(time.time())
        require(CUTOFF+slot*60 <= start < CLOSE-23, "lookback slot")
        with urlopen(url, timeout=20) as source:
            server = int(parsedate_to_datetime(source.headers["Date"]).timestamp())
            response = source.read(3_000_001)
        finish = int(time.time())
        with (folder/product).open("xb") as f:
            f.write(response)
        require(0 < len(response) < 3_000_001,"response length")
        n = count(response, product, STATION)
        write(folder/(product+".receipt"), dict(requested=start, received=finish,
              server=server, url=url, sha256=digest(response), records=n, target=False,
              site=SITE, station=STATION, format=product))
        if product != "predictions":
            require(abs(finish-server) <= 120, "station server clock")
        time.sleep(1.)


def package(base, attempt, earliest):
    weather = one_cycle(base,DAY,SITE)
    require(weather.received <= CUTOFF and weather.modified <= CUTOFF, "weather cutoff")
    arrays, info = forecast(attempt, DAY, SITE, weather, release=earliest)
    require(info["status"] == "ready" and arrays is not None, info["status"])
    require(info["gauge_received"]<=earliest and np.array_equal(arrays["valid"], CUTOFF+SECONDS),
            "issue clocks")
    return arrays,info


def issue(base, slot):
    start = int(time.time())
    require(slot in SLOTS and CUTOFF+slot*60 <= start < CUTOFF+60*(SLOTS+[50])[SLOTS.index(slot)+1],
            "not this registered slot")
    dest = base/"sealed"
    require(not dest.exists() and not (base/"targets").exists(), "already issued or evaluated")
    earlier = [base/f"slot-{n}"/"rejected.json" for n in SLOTS if n < slot]
    require(all(f.exists() for f in earlier), "prior slot unaccounted")
    attempt = base/f"slot-{slot}"
    attempt.mkdir()
    try:
        require((base/"raw"/DAY/"native.json").exists(), "weather unavailable")
        lookback(attempt,slot)
        latest = int(time.time())
        arrays,info = package(base,attempt,latest)
        require(latest < CLOSE-5, "missed deadline")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        write(attempt/"rejected.json",dict(start=start,end=int(time.time()),reason=str(exc)[:120]))
        print("unsupported",slot,str(exc)[:120])
        return
    dest.mkdir()
    file = dest/f"{DAY}-{STATION}.npz"
    with file.open("xb") as fp:
        np.savez_compressed(fp,**arrays)
    paths = [HERE/"issued_weather.py", HERE/"seal_issue.py"]
    paths += [PRIOR/f for f in ("pressure_messages.py","panel_files.py","pressure_guard.py","records.py",
                                "freeze_panel.py","paired_panel.py")]
    evidence = {p.name:digest(p.read_bytes()) for p in paths}
    info.update(sha256=digest(file.read_bytes()),file=file.name)
    sealed = int(time.time())
    require(latest <= sealed < CLOSE, "late lock")
    write(dest/"issued.json",dict(site=SITE,station=STATION,day=DAY,cutoff=CUTOFF,
          slot=slot,requested=start,history_locked=latest,sealed=sealed,first=CUTOFF+10800,
          end=CUTOFF+336*3600,lead_first_seconds=CUTOFF+10800-sealed,record=info,
          prior={str(p.parent.name):digest(p.read_bytes()) for p in earlier}, code=evidence))
    print("issued",sealed,digest((dest/"issued.json").read_bytes()))


def check(base):
    receipt = HERE/"issued.json"
    require(receipt.read_bytes() == (base/"sealed/issued.json").read_bytes(), "private digest")
    lock = read(receipt)
    slot = lock["slot"]
    require(lock["history_locked"] <= lock["sealed"] < CLOSE and lock["first"] == CUTOFF+10800,
            "lock date")
    attempt = base/f"slot-{slot}"
    arrays, report = package(base,attempt,lock["history_locked"])
    row = lock["record"]
    require(all(report[k] == row[k] for k in report), "reproduction differs")
    file = base/"sealed"/row["file"]
    require(digest(file.read_bytes()) == row["sha256"], "private forecast hash")
    with np.load(file,allow_pickle=False) as saved:
        require(set(saved.files)==set(arrays), "series")
        for key, values in arrays.items():
            require(np.array_equal(saved[key],values), key+" changed")
    return lock


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("slot",type=int,nargs="?")
    args=parser.parse_args()
    if args.slot is None:
        print(check(args.base)["sealed"])
    else:
        issue(args.base,args.slot)
