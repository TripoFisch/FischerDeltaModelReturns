"""Read only the frozen water histories, weather and earlier reference scores."""

import json
import os
from contextlib import chdir
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import numpy as np

ST = Path(os.environ["ST"])
MARINE = Path(os.environ["MARINE"])
MARWORK = Path(os.environ["MARWORK"])
assert ST.name == "heatmemory" and Path.cwd().name == "bay_heatmemory_20261229"


def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def lock(f):
    file = Path(f + ".sha256")
    for line in file.read_text().splitlines():
        h, p = line.split("  ", 1)
        assert p == Path(p).name and h == digest(p)
    return digest(file)


def save(name, data):
    with Path(name + ".json").open("x") as w:
        w.write(json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n")


with chdir(MARINE), patch.dict(os.environ, {"ST": str(MARWORK)}):
    src = json.loads(Path("sources.json").read_bytes())
    assert all(digest(p) == h for p, h in src["evidence"].items())
    import moorings as setup
    import reservoir
    import response as prior
    import typed

    for mod in (setup, prior, reservoir, typed):
        assert Path(mod.__file__).parent == MARINE
    GOLD = reservoir.network()
    BOOK = {name: setup.read(name) for name in ("baseline", "warm", "independent")}
    WINTER = setup.known("forcing")["cases"]
    SUMMER = setup.read("weather")["cases"]
    assert all(b["freeze"] == setup.lock("core") for b in BOOK.values())
CALENDAR = {**WINTER, **SUMMER}
heat = reservoir.heat
PIERS = setup.PIERS
CREEK = setup.CREEK
SITES = (*PIERS, *CREEK)
TESTS = prior.TESTS
controls = ("last", "day", "mixed_relax", "short", "fortnight24", "slow", "ocean")


def stamp(d):
    return datetime.strptime(d, "%Y%m%d%H").replace(tzinfo=UTC)


def previous(date):
    dt = stamp(date)
    if dt.day != 29:
        assert dt.day == 15
        return None
    source = (dt - timedelta(days=14)).strftime("%Y%m%d%H")
    air = CALENDAR[source]
    assert max(air["lead_hours"]) == 336
    assert stamp(source) + timedelta(hours=336) == dt
    assert all(
        int(f["origin_epoch"]) == int(stamp(source).timestamp()) and f["modified_after"]
        for f in air["fields"]
    )
    return source


def thermometers(group, year, july):
    if not july:
        with chdir(setup.SOURCE):
            return setup.stations.temperatures(year, group)
    if group == "creek":
        return typed.verified(year)[0]
    with chdir(MARINE):
        import july_piers

        return july_piers.frame(year, True)[0]


def reports(group, july):
    name = "baseline" if not july else "warm" if group == "creek" else "independent"
    return BOOK[name]["families"][group]


def previous_traces(prior, date):
    row = prior["archive"][date]
    path = MARWORK / "lab" / row["file"]
    assert digest(path) == row["sha256"]
    with np.load(path, allow_pickle=False) as data:
        return dict(data)
