"""Cache NOAA CO-OPS PORTS observations for the exchange diagnostic, outside the repository."""
import argparse
from datetime import date, timedelta
from pathlib import Path
import json
import time
from urllib.parse import urlencode
from urllib.request import urlopen

URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"
METADATA = "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/"
SITES = {"s06010":16,"s08010":4,"s09010":2,"s10010":2}


def save(path, url, key):
    if path.exists():
        return True
    for delay in (1, 3, 9):
        time.sleep(delay)
        try:
            with urlopen(url, timeout=35) as r:
                body = r.read()
            if not json.loads(body).get(key):
                raise ValueError("missing " + key)
            with path.open("xb") as dest:
                dest.write(body)
            return True
        except (OSError, ValueError) as err:
            print(path.name, str(err)[:120], flush=True)
    return False


def collect(folder, start, stop):
    folder.mkdir(exist_ok=True)
    for site in SITES:
        save(folder/(site+".json"), METADATA+site+".json?expand=bins", "stations")
    cursor = start
    while cursor <= stop:
        end = min(stop, cursor+timedelta(days=27))
        for site, b in SITES.items():
            args = dict(product="currents", station=site, begin_date=cursor.strftime("%Y%m%d"),
                        end_date=end.strftime("%Y%m%d"), units="metric", time_zone="gmt",
                        format="json", application="SturgeonBay")
            name = f"{site}_{cursor}_{end}.json"
            ok = save(folder/name, URL+urlencode(args), "data")
            if not ok:
                ok = save(folder/name, URL+urlencode(dict(args, bin=b)), "data")
            print(name, ok, flush=True)
        cursor = end + timedelta(days=1)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    p.add_argument("--start",type=date.fromisoformat,default=date(2026,6,19))
    p.add_argument("--stop",type=date.fromisoformat,default=date(2026,12,17))
    args = p.parse_args()
    collect(args.folder,args.start,args.stop)
