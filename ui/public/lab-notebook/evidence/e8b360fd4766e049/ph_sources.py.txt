"""Read only the selected river, spill, survey and issued-flow archives."""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import channel
from sv_measure import view

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = Path(os.environ["SCR"])
VAL = HERE.parent
AX = VAL / "bay_river_axis_20261229"
DN = VAL / "bay_tributary_route_20261229"
RAIN = VAL / "bay_tributary_rain_20261229"
SV = VAL / "bay_channel_surveys_20261229"
BANKS = {
    "SVRAW": Path(os.environ["SVRAW"]),
    "RAINCACHE": Path(os.environ["RAINCACHE"]),
    "DNIN": Path(os.environ["DNIN"]),
}
SITES = ("BND", "COL", "WLK", "MLW", "CLW", "TIS")
SENSORS = ("BDBC1", "CLUC1", "WLKC1", "CLSC1", "CLAC1", "TISC1")
FIELD = ("11377100", "11389500", "11390500")
GEOM = ("registered", "projected", "stable", "bounded")
CFS = 0.028316846592
DATES = {
    "early": ["2024" + d for d in ("0116", "0130", "0206", "0220")],
    "late": ["202411" + d for d in ("11", "14", "16", "18", "19", "20", "22", "25")],
}
STARTS = {"early": "2024-01-01", "late": "2024-10-11"}
ENDS = {"early": "2024-03-06", "late": "2024-12-10"}


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def now():
    return datetime.now(UTC).isoformat()


def read(name, root=HERE):
    return json.loads((root / (name + ".json")).read_bytes())


def save(name, item):
    (HERE / (name + ".json")).write_text(
        json.dumps(item, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def stage():
    out = {}
    for site in FIELD:
        n = "public-" + site + "-1"
        receipt = BANKS["SVRAW"] / (n + ".receipt")
        chosen = read("chosen", SV)["inputs"]
        assert digest(receipt) == chosen[receipt.name]
        item = json.loads(receipt.read_bytes())
        assert item["sha256"] == chosen[n + ".bin"]
        out[n] = {"raw": item, "file": n + ".bin", "bank": "SVRAW", "group": "shape"}
    for group, source in (("early", "test"), ("late", "dev")):
        for key, item in read("cdec-" + source, DN).items():
            if not key.startswith(source + "-2024-"):
                continue
            out[key] = {
                "raw": item,
                "file": key + ".json",
                "bank": "DNIN",
                "group": group,
            }
        for d in DATES[group]:
            for mode in ("det", "hefs"):
                k = d + "-" + mode
                folder, bank = (DN, "DNIN") if group == "early" else (RAIN, "RAINCACHE")
                item = read("cnrfc-" + source, folder)[k]
                item = {k: v for k, v in item.items() if k != "points"}
                out[k] = {
                    "raw": item,
                    "file": item["url"].split("/")[-1],
                    "bank": bank,
                    "group": group,
                }
    assert len(out) == 39
    for row in out.values():
        p = loc(row)
        assert p.stat().st_size == row["raw"]["bytes"] and row["raw"]["status"] == 200
    return out


def loc(row):
    n = row["file"]
    assert Path(n).name == n and ".." not in n
    p = BANKS[row["bank"]] / n
    assert p.is_file() and digest(p) == row["raw"]["sha256"], n
    return p


def inputs():
    return {
        row["bank"] + "/" + row["file"]: row["raw"]["sha256"]
        for row in stage().values()
    }


def profile(site, item):
    features = json.loads(loc(item).read_bytes())["features"]
    seen, usable = [], []
    for f in features:
        p = f["properties"]
        assert p["monitoring_location_id"] == "USGS-" + site
        if datetime.fromisoformat(p["time"]).astimezone(UTC).year >= 2023:
            continue
        v = view(p)
        key = (p["field_visit_id"], p["measurement_number"])
        seen.append(key)
        if v is not None and v.valid:
            usable.append((key, v.m))
    counts = Counter(seen)
    data = [m for k, m in usable if counts[k] == 1]
    fit = channel.fit(data)
    assert fit and fit.n >= 8
    return {
        "count": len(seen),
        "used": len(data),
        "q_range": [min(v.flow for v in data), max(v.flow for v in data)],
        "last": datetime.fromtimestamp(max(v.t for v in data), UTC).isoformat(),
        "shape": asdict(fit),
    }


def controls():
    files = read("sources")
    shape = {k: profile(k, files["public-" + k + "-1"]) for k in FIELD}
    positions = read("projection", AX)
    nodes = [positions["river/" + k] for k in FIELD]
    assert all(not r["proxy"] for r in nodes)
    distance = {k: [r["candidate"][k] for r in nodes] for k in GEOM}
    lag = read("lag-fit", DN)
    winter = read("winter-fit", DN)
    for i, v in enumerate(np.diff(distance["registered"])):
        assert abs(lag["routes"][SITES[i + 1]]["length_m"] - v) < 1e-3
    return {"surveys": shape, "chainage": distance, "historical": lag, "winter": winter}


@lru_cache
def pars():
    return read("controls")


def nominal(day):
    assert day in DATES["early"] + DATES["late"]
    return datetime.strptime(day, "%Y%m%d").replace(hour=12, tzinfo=UTC)


def origin(group):
    return datetime.fromisoformat(STARTS[group]).replace(hour=8, tzinfo=UTC)


def index(group, day):
    return int((nominal(day) - origin(group)).total_seconds() // 3600)


def gauges(group):
    t0 = origin(group)
    end = datetime.fromisoformat(ENDS[group]).replace(hour=8, tzinfo=UTC)
    a = np.full((int((end - t0).total_seconds() // 3600), 6), np.nan)
    stats = {s: Counter() for s in SITES}
    starts = {}
    for row in read("sources").values():
        if row["group"] != group or not row["file"].endswith(".json"):
            continue
        for r in json.loads(loc(row).read_bytes()):
            site = r["stationId"]
            if site not in SITES:
                continue
            j = SITES.index(site)
            t = datetime.strptime(r["date"], "%Y-%m-%d %H:%M") + timedelta(hours=8)
            assert t.minute == 0 and t.year == 2024 and r["date"] == r["obsDate"]
            h = int((t.replace(tzinfo=UTC) - t0).total_seconds() // 3600)
            assert r["SENSOR_NUM"] == 20 and r["units"] == "CFS" and r["durCode"] == "H"
            cnt = stats[site]
            cnt["flag " + str(r["dataFlag"])] += 1
            if h < 0 or h >= len(a):
                cnt["outside"] += 1
                continue
            q = r["value"]
            if q is None or q < 0 or not np.isfinite(q) or q >= 1e6:
                cnt["excluded"] += 1
                continue
            if np.isfinite(a[h, j]):
                assert a[h, j] == q * CFS
                cnt["repeated"] += 1
            a[h, j] = q * CFS
            starts.setdefault(site, {"first": r["date"], "first_h": h})
            starts[site].update({"last": r["date"], "last_h": h})
    for j, site in enumerate(SITES):
        v = np.flatnonzero(np.isfinite(a[:, j]))
        stats[site]["valid"] = len(v)
        stats[site]["largest_internal_gap"] = int(max(np.diff(v) - 1, default=0))
    return a, {
        "start_utc": t0.isoformat(),
        "hours": len(a),
        "timestamps": starts,
        "counts": stats,
    }


if __name__ == "__main__":
    assert sys.argv[1] == "plan"
    save("sources", stage())
    save("controls", controls())
    print(read("controls")["surveys"])
