"""Archive only the registered public historical California station subsets."""

import json
import os
import sys
import time
from datetime import UTC, date, datetime
from itertools import pairwise
from pathlib import Path

from az_source import DAYS, FEEDS
from of_fetch import fetch, spec
from sp_source import digest
from sp_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TS = HERE.parent / "bay_thermal_source_20261229"
CACHE = Path(os.environ["SCR"])
YEARS = (2021, 2022)
PLANS = {
    "branches-plan.md": "669cf07095b8221105cdbc9a6d88c5a9421fc1577dc78ac9e98ccf8c5b13a355",
    "exposure-plan.md": "256648760df328179377195d94067def9625a2e7f9bd8a61fc3ec2c734b087be",
    "hatchery-plan.md": "95ae64c3d16e5c5559b01fbda7e9e199b5365d52c3c756332f2ef2fd9f5fcb26",
    "independence-plan.md": "f1b241df76277d7c74551da64bb3a7f9420696c3b45cef210755012475aaf5a9",
    "inputs-plan.md": "a9399794fee32e3ebf1a1112261ee8fe0c45abf17d5f27e3e6425e55f90b8071",
    "riffle-plan.md": "c4307b7aa28c8a00850ccba910ebc3d87d95cdb03c0340885cb9e48fbd4684ae",
    "screen-plan.md": "a25ae6f099a9a1e24a5afdbec2566802e6ed16c6583512350b4526399fb436b4",
    "timing-plan.md": "89188f69e996546e168fb6183cd658b8a37d4bd19b6a4237169df8a6edbd6b52",
}


def inventory(year):
    assert year in YEARS
    for start, end in pairwise(DAYS):
        for d, (sites, nums) in FEEDS.items():
            url = spec(
                "req/JSONDataServlet",
                {
                    "Stations": sites,
                    "SensorNums": nums,
                    "dur_code": d,
                    "Start": f"{year}-{start}",
                    "End": f"{year}-{end}",
                },
            )
            yield f"earlier-{year}-{start}-{d.lower()}", url


def protocol():
    d = parent()
    p = HERE.parent / "bay_riffle_warming_20261229" / "sp_source.py"
    d["dependencies"][str(p.relative_to(ROOT))] = digest(p)
    d["years"] = list(YEARS)
    d["calibration"] = 2023
    source = Path(os.environ["BIOCACHE"])
    for y in YEARS:
        name = f"fra-{y}-H.bin"
        d["inputs"]["BIOCACHE/" + name] = digest(source / name)
        name = f"season-{y}-H.bin"
        d["inputs"]["FECACHE/" + name] = digest(Path(os.environ["FECACHE"]) / name)
    for y in (*YEARS, 2023):
        p = TS / f"water-{y}.npz"
        d["dependencies"][str(p.relative_to(ROOT))] = digest(p)
    return d | {
        "host_plans": PLANS,
        "urls": dict(r for y in YEARS for r in inventory(y)),
    }


def read(k, folder=HERE):
    return json.loads((folder / (k + ".json")).read_bytes())


def save(k, obj):
    p = HERE / (k + ".json")
    raw = (
        json.dumps(obj, allow_nan=False, indent=1, default=lambda a: a.tolist()) + "\n"
    )
    if p.exists():
        assert raw == p.read_text(), k
    else:
        p.write_text(raw)


def check(k):
    d = read(k)
    assert d == d | protocol()
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name
    for name, h in d["inputs"].items():
        folder, p = name.split("/")
        assert digest(Path(os.environ[folder]) / p) == h, name


def seal(k):
    assert not (HERE / (k + ".json")).exists()
    d = protocol()
    assert (
        not list(CACHE.iterdir())
        if k != "evaluated"
        else len(list(CACHE.iterdir())) == 40
    )
    for p in sorted(CACHE.iterdir()):
        assert p.suffix in (".bin", ".receipt")
        d["inputs"]["SCR/" + p.name] = digest(p)
    save(
        k,
        {
            "files": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()},
            **d,
        },
    )


def acquire():
    assert datetime.now(UTC).date() == date(2026, 12, 29)
    instant = datetime.now(UTC)
    assert instant.hour == 13 and 15 <= instant.minute < 30
    check("chosen")
    assert not list(CACHE.iterdir())
    for y in YEARS:
        for name, url in inventory(y):
            time.sleep(5.5)
            item = fetch(name, url, 5500000)
            assert item["status"] == 200
            print(name, item["bytes"], flush=True)


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "pre":
        seal("pre")
    elif mode == "choose":
        check("pre")
        seal("chosen")
    elif mode == "end":
        check("chosen")
        seal("evaluated")
    elif mode == "check":
        check("chosen")
    elif mode == "retrieve":
        acquire()
    else:
        raise RuntimeError("unexpected action")
