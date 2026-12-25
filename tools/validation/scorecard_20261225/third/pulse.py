"""Extend the same Skagit pulse over 75 days with timestamped historical boundaries."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import skagit
import stage
from fetch import DATA, download, noaa, usgs
from support import save, stamp

GAUGES = [
    "12113000",
    "12200500",
    "12167000",
    "12150800",
    "12119000",
    "12101500",
    "12089500",
    "12061500",
]
DAYS = 75


def jobs():
    for a, b in [
        ("2026-10-01", "2026-10-29"),
        ("2026-10-29", "2026-11-26"),
        ("2026-11-26", "2026-12-19"),
    ]:
        for s in GAUGES:
            yield (
                "pulse" + a + s,
                *usgs(
                    s, time=a + "T00:00:00Z/" + b + "T00:00:00Z", parameter_code="00060"
                ),
            )
        for s in ("9444900", "9449880"):
            yield (
                "pulse" + a + s,
                *noaa(s, a.replace("-", ""), b.replace("-", ""), "water_level", "MSL"),
            )


def records(src, sid, quantity, a, b):
    p = {}
    for f in DATA.glob("pulse*" + sid + ".json"):
        d = json.loads(f.read_bytes())
        if src == "noaa-tides":
            p.update({stamp(x["t"]): float(x["v"]) + 1.34 for x in d["data"] if x["v"]})
        else:
            for row in d["features"]:
                x = row["properties"]
                if x["unit_of_measure"] != "ft^3/s":
                    raise ValueError(sid)
                if x["value"] is not None:
                    p[stamp(x["time"])] = float(x["value"]) * 0.028316846592
    return sorted((t, v) for t, v in p.items() if a <= t <= b)


def run():
    outputs = {}

    def build(*args):
        d, coverage = stage.build(*args, days=DAYS)
        for sid, v in coverage.items():
            if max(v.values()) > 6:
                raise ValueError((sid, v))
        outputs["gaps"] = coverage
        return d, coverage

    with (
        patch.dict(stage.DATES, long=stamp("2026-10-04")),
        patch.object(stage, "source_data", records),
        patch.object(skagit, "build", build),
    ):
        for key, n, limited in [
            ("reference", 0.025, ()),
            ("local", 0.031, skagit.LIMITED),
        ]:
            samples = {}
            outputs[key] = skagit.run("long", n, limited, days=samples)
            outputs[key]["evolution"] = samples
            print(key, samples, flush=True)
    save("pulse", outputs)


if __name__ == "__main__":
    if "fetch" in sys.argv:
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(download, jobs()))
    else:
        run()
