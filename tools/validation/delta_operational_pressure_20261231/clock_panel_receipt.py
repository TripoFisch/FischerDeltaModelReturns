"""Evaluate a separately sealed pressure trial with a read-only study checkout."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import time

SOURCE = Path(__file__).resolve().parent
if not (SOURCE/"pressure_messages.py").exists():
    SOURCE = Path.cwd()/"tools/validation/delta_operational_pressure_20261231"
sys.path.insert(0,str(SOURCE))

from pressure_messages import DATES, SITES, TIMES, digest, read, require, write
from panel_files import station_files
from paired_panel import epoch, gates, summarize, verify, checks
from freeze_panel import ARMS


def locked(base,expected):
    path = base/"sealed/panel-lock.json"
    require(len(expected)==64 and digest(path.read_bytes())==expected, "external lock digest")
    lock = read(path)
    require(lock["leads"]==TIMES and tuple(lock["arms"])==ARMS and
            set(lock["records"])==set(DATES) and lock["sealed"]<int(time.time()), "forecast seal")
    for day,sites in lock["records"].items():
        require(set(sites)==set(SITES), "site list")
        for site,row in sites.items():
            require(max(row["weather_received"],row["gauge_received"])<=lock["sealed"]
                    and row["latest_modification"]<=epoch(day)+43200, "prior timestamps")
            if row["status"]!="historical":
                continue
            name=day+"-"+SITES[site][0]+".npz"
            require(row["file"]==name and digest((path.parent/name).read_bytes())==row["sha256"],
                    "changed forecast")
    return lock


def collect(base,expected,dates):
    lock=locked(base,expected)
    for day in dates:
        for site,row in lock["records"][day].items():
            if row["status"]=="historical":
                station_files(base/"targets",day,site,True)
        print(day,"verified sources",flush=True)


def score(base,expected):
    lock=locked(base,expected)
    rows,sites=[],{}
    for site in SITES:
        matched=[verify(base,day,site,lock["records"][day][site],lock["sealed"])
                 for day in DATES if lock["records"][day][site]["status"]=="historical"]
        sites[site]=summarize(matched)
        rows.extend(matched)
    screen={name:gates(sites,name) for name in ARMS[1:]}
    write(base/"targets/panel-screen.json",dict(rows=rows,sites=sites,gates=screen,checks=checks(),
                                            locked=expected))
    print(screen)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    p.add_argument("expected")
    p.add_argument("dates",nargs="*")
    p.add_argument("--score",action="store_true")
    x=p.parse_args()
    if x.score:
        score(x.base,x.expected)
    elif x.dates:
        require(set(x.dates)<=set(DATES),"registered dates")
        collect(x.base,x.expected,x.dates)
    else:
        print("locked",locked(x.base,x.expected)["sealed"])
