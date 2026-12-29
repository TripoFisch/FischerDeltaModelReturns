"""Fixed later and earlier windows. Only source metadata before transfer."""

import json
import re
import sys
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import ph_sources as ph
from fdmr_plugins.river_routing.centreline import Centreline, nearest
from ph_sources import CFS, DN, RAIN, ROOT, SITES, digest

HERE = Path(__file__).resolve().parent
CACHE = ph.CACHE
PH = HERE.parent / "bay_river_pulse_20261229"
LINE = ROOT / "regions/sf-bay-delta/river.json"
DATES = ph.DATES | {
    "reverse": [
        "2023" + x
        for x in ("0103", "0110", "0117", "0124", "0131", "0207", "0214", "0221")
    ]
}
STARTS = ph.STARTS | {"reverse": "2022-12-27"}
ENDS = ph.ENDS | {"reverse": "2023-03-08"}
ANCHORS = ("BTC", "MLW", "CLW", "COL", "TIS", "WLK")
CODES = ph.SENSORS + ("BTCC1",)


def save(name, value):
    (HERE / (name + ".json")).write_text(
        json.dumps(value, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def read(name):
    return ph.read(name, HERE)


def registry():
    r = {k: v for k, v in ph.read("sources").items() if v["group"] != "shape"}
    for key, item in ph.read("cdec-check", DN).items():
        r[key] = {
            "raw": item,
            "file": key + ".json",
            "bank": "DNIN",
            "group": "reverse",
        }
    check = ph.read("cnrfc-check", RAIN)
    for d in DATES["reverse"]:
        for prod in ("hefs", "det"):
            k = d + "-" + prod
            item = {key: v for key, v in check[k].items() if key != "points"}
            r[k] = {
                "raw": item,
                "file": item["url"].split("/")[-1],
                "bank": "RAINCACHE",
                "group": "reverse",
            }
    for k in ANCHORS[1:]:
        item = ph.read("crosswalk", DN)[k]
        r[k] = {
            "raw": item,
            "file": k + "-meta.html",
            "bank": "DNIN",
            "group": "stations",
        }
    assert len(r) == 65
    return r


def inputs(mode):
    assert mode in ("development", "reverse")
    expected = {}
    for row in registry().values():
        if (row["group"] == "reverse") != (mode == "reverse"):
            continue
        if row["raw"]["status"] != 200:
            continue
        p = ph.loc(row)
        assert p.stat().st_size == row["raw"]["bytes"]
        expected[row["bank"] + "/" + p.name] = digest(p)
    return expected


def stations():
    line = json.loads(LINE.read_bytes())
    path = Centreline(line["coords"], line["chainage_m"])
    r = registry()
    out = {}
    for k in ANCHORS:
        if k == "BTC":
            # Published coordinates are rounded to two decimals.
            lon, lat = -121.99, 39.46
            url = "https://www.cnrfc.noaa.gov/graphicalRVF.php?id=BTCC1"
        else:
            row = r[k]
            url = row["raw"]["url"]
            assert url.endswith("=" + k)
            html = ph.loc(row).read_text(errors="strict")
            m = re.search(
                r"Latitude</b></td><td>([\d.]+)&#176.*?Longitude</b></td><td>([-\d.]+)&#176",
                html,
            )
            assert m is not None
            lat, lon = map(float, m.groups())
        x, d = nearest(path, lon, lat)
        out[k] = {"lon": lon, "lat": lat, "chainage_m": x, "off_axis_m": d, "url": url}
    assert np.min(np.diff([v["chainage_m"] for v in out.values()])) > 500
    return out


def time0(g):
    return datetime.fromisoformat(STARTS[g]).replace(hour=8, tzinfo=UTC)


def nominal(day):
    assert day in {v for batch in DATES.values() for v in batch}
    return datetime.strptime(day, "%Y%m%d").replace(hour=12, tzinfo=UTC)


def slot(g, d):
    assert d in DATES[g]
    return int((nominal(d) - time0(g)).total_seconds() / 3600)


def gauges(g):
    start = time0(g)
    end = datetime.fromisoformat(ENDS[g]).replace(hour=8, tzinfo=UTC)
    data = np.full(((end - start).days * 24, 6), np.nan)
    audit = {k: Counter() for k in SITES}
    for row in read("sources").values():
        if row["group"] != g or not row["file"].endswith(".json"):
            continue
        for x in json.loads(ph.loc(row).read_bytes()):
            k = x["stationId"]
            if k not in SITES:
                continue
            i = SITES.index(k)
            assert x["SENSOR_NUM"] == 20 and x["durCode"] == "H" and x["units"] == "CFS"
            dt = datetime.strptime(x["date"], "%Y-%m-%d %H:%M").replace(
                tzinfo=UTC
            ) + timedelta(hours=8)
            assert dt.minute == 0 and x["date"] == x["obsDate"]
            if not start <= dt < end:
                continue
            assert dt.year in (2022, 2023, 2024)
            t = int((dt - start).total_seconds() // 3600)
            a = audit[k]
            a["flag " + str(x["dataFlag"])] += 1
            q = x["value"]
            if q is None or not 0 <= q < 1.0e6:
                a["excluded"] += 1
                continue
            if np.isfinite(data[t, i]):
                assert data[t, i] == q * CFS
                a["repeated"] += 1
            data[t, i] = q * CFS
    if g in ph.DATES:
        assert np.array_equal(data, ph.gauges(g)[0], equal_nan=True)
    for j, k in enumerate(SITES):
        audit[k]["hours"] = int(np.isfinite(data[:, j]).sum())
    return data, {"start": start.isoformat(), "hours": len(data), "raw": audit}


if __name__ == "__main__":
    assert sys.argv[1] == "plan"
    save("sources", registry())
    save("stations", stations())
    print(read("stations"))
    print("verified", len(inputs("development")))
