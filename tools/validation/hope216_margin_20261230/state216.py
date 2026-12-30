"""Read only the declared YBY stage dates. No API keys or unbounded ranges."""

import json
import sys
from datetime import datetime, timedelta
from time import sleep
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from sources216 import CACHE, HERE, YEARS, read
from cdec216 import lookup

URL = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"


def dates():
    return {
        v["utc"][:10]: datetime.fromisoformat(v["utc"])
        for v in read(HERE / "scenes.json")["scenes"].values()
        if v["eligible"]
    }


def src(day, kind):
    assert (
        day in dates()
        and int(day[:4]) in YEARS
        and 1 <= int(day[5:7]) <= 5
        and kind in ("E", "H")
    )
    return URL + urlencode(
        dict(
            Stations="YBY",
            SensorNums=1,
            dur_code=kind,
            Start=day,
            End=(datetime.fromisoformat(day) + timedelta(days=1)).date().isoformat(),
        )
    )


def file(day, kind):
    return CACHE / f"yby-day-{day}-{kind}.json"


def get_day(day, kind):
    p = file(day, kind)
    if not p.exists():
        if "fetch" not in sys.argv:
            raise FileNotFoundError(day)
        u = src(day, kind)
        with urlopen(
            Request(u, headers={"User-Agent": "Sturgeon educational hydrology"}),
            timeout=17,
        ) as f:
            assert f.url == u
            raw = f.read(210000)
        assert len(raw) < 210000
        data = json.loads(raw)
        assert isinstance(data, list)
        with p.open("xb") as f:
            f.write(raw)
        sleep(0.6)
    return read(p)


def fetch_all():
    text = " ".join(lookup().split())
    assert "RIVER STAGE , FEET 1 ( event )" in text
    for day in sorted(dates()):
        assert int(day[8:]) < 31 and (
            (datetime.fromisoformat(day) + timedelta(days=1)).month <= 5
        )
        for kind in ("E", "H"):
            try:
                rows = get_day(day, kind)
                print(kind, day, len(rows), flush=True)
                if len(rows) >= 3:
                    break
            except (OSError, ValueError, AssertionError) as e:
                print(type(e).__name__, getattr(e, "code", None), flush=True)
                if getattr(e, "code", None) == 429:
                    return


if __name__ == "__main__":
    fetch_all()
