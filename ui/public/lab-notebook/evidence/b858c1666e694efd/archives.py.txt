"""Restricted development archive with explicit source-version checks."""

from datetime import datetime, timedelta
import json
from pathlib import Path
import sys
from time import sleep
from urllib.request import Request, urlopen
from urllib.parse import urlencode

BASE = Path(__file__).resolve().parent
MARGIN = BASE.parent / "hope216_margin_20261230"
STEP = BASE.parent / "hope216_step_20261230"
assert len(sys.argv) >= 4 and __debug__
STORE = Path(sys.argv[3])
assert STORE.is_dir() and not STORE.resolve().is_relative_to(BASE.parents[2])
sys.path[:0] = [str(STEP), str(MARGIN)]
from sources216 import read as read, digest as digest

INITIAL = (2017, 2019, 2023)
EXTRA = (2015, 2016, 2018)
TEST = (2020, 2021, 2022)
URL = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
STATION = "YBY"


def proof(name):
    for folder in (STEP, MARGIN):
        manifest = read(folder / "checks.json")
        for category in ("results", "plans", "scripts"):
            if name in manifest[category]:
                p = folder / name
                assert digest(p) == manifest[category][name]
                return p
    raise KeyError(name)


def source(name):
    return read(proof(name))


def emit(value, name):
    p = BASE / (name + ".json")
    content = json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if p.exists():
        assert p.read_text() == content
    else:
        with p.open("x") as stream:
            stream.write(content)


def capture(url, file, limit):
    assert url.startswith(
        (URL, "https://planetarycomputer.microsoft.com/api/stac/v1/search?")
    )
    if not file.exists():
        assert "fetch" in sys.argv
        with urlopen(
            Request(url, headers={"User-Agent": "Sturgeon research"}), timeout=18
        ) as result:
            assert result.url == url
            b = result.read(limit)
        assert len(b) < limit and b"sig=" not in b.lower()
        response = json.loads(b)
        assert not (isinstance(response, dict) and response.get("error"))
        with file.open("xb") as f:
            f.write(b)
        sleep(1.0)
    return read(file), dict(url=url, sha256=digest(file))


def period(years):
    if tuple(years) == (1998, 2006, 2011):
        return "older"
    if tuple(years) == INITIAL:
        return "base"
    if tuple(years) == EXTRA:
        return "extra"
    if tuple(years) == TEST:
        return "test"
    raise ValueError("Wrong years")


def location(years):
    root = STORE / period(years)
    if not root.exists():
        root.mkdir()
    return root


def packet(day, years):
    value = datetime.strptime(day, "%Y-%m-%d")
    assert value.year in years and 1 <= value.month <= 5
    end = value + timedelta(days=1)
    assert end.month <= 5
    url = URL + urlencode(
        dict(
            Stations=STATION,
            SensorNums="1,20",
            dur_code="E",
            Start=day,
            End=str(end.date()),
        )
    )
    return capture(url, location(years) / (day + "-joint.json"), 240000)


def identity():
    observations = source("stage.json")["rows"]
    dates = {}
    for r in observations:
        t = datetime.fromisoformat(r["when"])
        assert t.year in INITIAL and 1 <= t.month <= 5
        dates[t.date().isoformat()] = True
    return sorted(dates)


def acquire(days, years):
    for d in sorted(days):
        try:
            values, _ = packet(d, years)
            print(
                d,
                len(values),
                sorted(
                    set((v["SENSOR_NUM"], v["sensorType"], v["units"]) for v in values)
                ),
                flush=True,
            )
        except (OSError, AssertionError, ValueError, KeyError) as e:
            print(d, type(e).__name__, getattr(e, "code", None), flush=True)
            break


if __name__ == "__main__":
    paths = identity()
    acquire(paths[:1] if "sample" in sys.argv else paths, INITIAL)
