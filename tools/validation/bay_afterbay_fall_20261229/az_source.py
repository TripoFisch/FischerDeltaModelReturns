"""Read-only public data archive with bounded retrieval and an offline replay."""

import json
import os
import sys
import time
from collections import Counter
from datetime import UTC, date, datetime
from itertools import pairwise
from pathlib import Path

from of_fetch import fetch, spec
from pb_source import digest
from pb_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HZ = HERE.parent / "bay_afterbay_heat_20261229"
OF = HERE.parent / "bay_feather_outlets_20261229"
PB = HERE.parent / "bay_thermal_bands_20261229"
CACHE = Path(os.environ["SCR"])
OLD = Path(os.environ["OFRAW"])
BIO = Path(os.environ["BIO"])
PLANS = {
    "coverage-plan.md": "9c8e0639b3dbc52a3ee6a7137857d3aac759b27cbbe69981d2b8492820bff987",
    "direction-plan.md": "b5ca1dc39c263d5f60b9662432d6fa5278e3c3ba7e5ca3dcf60fb2e4431c1cbd",
    "geometry-plan.md": "097e1b91af66944ef5c26193e5b3491be9a2931687a97e7b7afe9bb508c9675e",
    "heat-plan.md": "beb349331ae089740f5e39d32441fa26b7a59aff591af1f305bbc4eddb1d43ac",
    "source-plan.md": "88395ce42c16b36ec84175ca175c96d8f2985962e6ede31ae669926360865e20",
    "stress-plan.md": "2e79858a44a92bcc02344d7a861c57b0f2cb71e43da8ede8f64d71bfc521089b",
    "transfer-plan.md": "f6e16ae0b170c5203057c94f7d2f9bf43688214b0921515cedc8717251f7ff45",
    "weekly-plan.md": "db66f6bcb0612245966dd403b4fea800632f359755fd493c3ca0a3e37a10c726",
}
YEARS = (2023, 2024, 2026)
DAYS = ("07-23", "08-16", "09-09", "10-03", "10-27", "11-20")
FEEDS = {"H": ("TFB,TAB,FRA", "20,15,272,25"), "E": ("ORF", "20,25")}


def inventory(y):
    assert y in YEARS
    for a, b in pairwise(DAYS):
        for d, (sites, nums) in FEEDS.items():
            url = spec(
                "req/JSONDataServlet",
                {
                    "Stations": sites,
                    "SensorNums": nums,
                    "dur_code": d,
                    "Start": f"{y}-{a}",
                    "End": f"{y}-{b}",
                },
            )
            yield f"split-{y}-{a}-{d.lower()}", url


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


def protocol():
    z = parent()
    deps = z["dependencies"]
    inputs = z["inputs"]
    for folder, names in (
        (HZ, ("evaluated.json", "hz_budget.py", "hz_model.py")),
        (OF, ("of_models.py", "of_sources.py", "of_fetch.py", "of_acquire.py")),
        (PB, ("pb_source.py", "evaluated.json")),
    ):
        for name in names:
            p = folder / name
            deps[p.relative_to(ROOT).as_posix()] = digest(p)
    for y in YEARS:
        for ext in ("h", "e"):
            for kind in ("bin", "receipt"):
                p = OLD / f"branch-{y}-07-05-{ext}.{kind}"
                inputs["OFRAW/" + p.name] = digest(p)
        inputs[f"BIOCACHE/fra-{y}-H.bin"] = digest(
            Path(os.environ["BIOCACHE"]) / f"fra-{y}-H.bin"
        )
    return {
        "dependencies": deps,
        "inputs": inputs,
        "host_plans": PLANS,
        "urls": dict(r for y in YEARS for r in inventory(y)),
    }


def check(k):
    d = read(k)
    assert d == d | protocol()
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name
    for f, h in d.get("records", {}).items():
        assert digest(CACHE / f) == h, f


def seal(k):
    assert not (HERE / (k + ".json")).exists()
    if k == "pre":
        assert not list(CACHE.iterdir())
    archive = {p.name: digest(p) for p in sorted(CACHE.iterdir()) if p.is_file()}
    save(
        k,
        {
            "files": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()},
            "records": archive,
            **protocol(),
        },
    )


def grab(mode):
    check("pre")
    assert datetime.now(UTC).date() == date(2026, 12, 29)
    ordered = [v for y in YEARS for v in inventory(y)]
    assert len(ordered) == 30
    assert len(list(CACHE.glob("*.receipt"))) == (0 if mode == "pilot" else 2)
    for name, url in ordered[:2] if mode == "pilot" else ordered[2:]:
        time.sleep(0.5)
        item = fetch(name, url, 5500000)
        rows = json.loads((CACHE / (name + ".bin")).read_bytes())
        counts = Counter((x["stationId"], x["SENSOR_NUM"], x["units"]) for x in rows)
        print(
            name,
            item["bytes"],
            len(rows),
            dict(counts) if mode == "pilot" else "",
            flush=True,
        )


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "pre":
        seal("pre")
    elif mode in ("pilot", "later"):
        grab(mode)
    elif mode == "choose":
        check("pre")
        seal("chosen")
    elif mode == "end":
        check("chosen")
        seal("evaluated")
    elif mode == "check":
        check("chosen")
    else:
        raise RuntimeError("unexpected action")
