"""Seasonal study environment and the exact published summer code."""

import json
import os
from contextlib import chdir
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

OLDER = Path(os.environ["ALVISO"])
WORK = Path(os.environ["A8WORK"])
HERE = Path(os.environ["ST"])
assert OLDER.name == "bay_alviso_20261229" and WORK.name == "alviso"
assert HERE.name == "seasons" and Path.cwd().name == "bay_seasons_20261229"

DONORS = {
    "trial.py": "c057e160fab4668ba305cf486aa846e775a4ffbeb897c8dd757e67453896a293",
    "alternatives.py": "eaaf86ef9f81b4379083b3016067c4dac04e884a501b90856449771b5fb4823f",
    "retry.py": "8fed0c4df5e356816f32da94ce11fb67b1aa06b403721497ef975fa7ac207b36",
    "get_weather.py": "0408979138a7070a2850184f75109db861253b1c480d2a5db0a4ccb6c39c89c4",
    "fetch_gates.py": "8e444f3c9337bbc8acc291948b928b528d7159ac78beb2a7b725a68baf79f254",
    "meter_support.py": "adeac9b3643002f2c900901bf0179d0076bcd4989a9bdd0bd6e2865197a28c8e",
    "air_points.py": "dd9f744a131e1549e1f940319edb941ded949b604d93afe15910e97308f7f390",
    "clock.json": "59a330da63b226cafa7013d9c920c244c9a606855374f1983fc985cf5d14025e",
}
for name, key in DONORS.items():
    assert sha256((OLDER / name).read_bytes()).hexdigest() == key, name
with chdir(OLDER), patch.dict(os.environ, {"ST": str(WORK)}):
    import air_points
    import alternatives
    import fetch_gates
    import get_weather
    import meter_support
    import trial

for module in (
    alternatives,
    trial,
    meter_support,
    fetch_gates,
    get_weather,
    air_points,
):
    assert Path(module.__file__).parent.resolve() == OLDER.resolve()

A8 = fetch_gates.A8
SL = fetch_gates.SL
lock = fetch_gates.lock
put = fetch_gates.put
sha = fetch_gates.sha
SITES = (SL, A8)
PERIODS = {2016: 11, 2017: 3}
SEASON = {2016: "autumn", 2017: "spring"}
CODE = "00010"
N = trial.N
DAY = trial.DAY
TIME = trial.TIME
assert N == 14 * DAY == 1344 and TIME == 900


def begin(year):
    return datetime(year, PERIODS[year], 1, tzinfo=UTC)


def origin(year, launch):
    assert launch in (1, 2)
    return begin(year).replace(day=1 + 14 * launch).strftime("%Y%m%d%H")


DATES = [origin(y, j) for y in PERIODS for j in (1, 2)]


def previous(site):
    rows = json.loads((OLDER / "clock.json").read_bytes())["records"][site + "-" + CODE]
    v = [z["clock"]["locations"] for z in rows.values()]
    assert len(v) == 2 and v[0] == v[1] and len(v[0]) == 1
    return v[0][0]


def read(key):
    data = json.loads(Path(key + ".json").read_bytes())
    assert data["identity"] == lock(key + ".sha256")
    return data
