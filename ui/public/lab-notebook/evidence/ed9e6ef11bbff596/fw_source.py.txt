"""Sealed winter and summer support for the Feather branch transfer."""

import json
import os
import re
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np
from gl_source import (
    AF,
    CACHE,
    CFS,
    DAY,
    OF,
    ROOT,
    H,
    digest,
    iso,
    stamp,
)
from gl_source import (
    read as legacy,
)
from of_fetch import fetch, spec

HERE = Path(__file__).resolve().parent
GL = HERE.parent / "bay_feather_ledger_20261229"
RAW = Path(os.environ["SCR"])
STARTS = {
    "winter-2022": "2022-01-04",
    "winter-2023": "2023-01-04",
    "winter-2024": "2024-01-04",
    "summer-2022": "2022-05-12",
}
DAYS = 63
PLAN = {
    "inventory-plan.md": "c89752f8a1eee8119b1d1439a7c59b9e44405f8ecaad944e8cb3805aef4e6da9",
    "long-plan.md": "6b4bb812231777a5e321747cca27a511ef1e3c536ffa88811597abbeee232be8",
    "motion-plan.md": "d76dacb216375cf993df619a58801df8584c120fbc51bdb2a6d11a251b99085d",
    "short-plan.md": "801d1e73281803b64a683ff548b5582743c39d627ce1d2701c1db9406750cb27",
    "signals-plan.md": "e68b79c319de50ee345ce40148732cc627f0db95dcd0e1de689979e54d1132c4",
    "waves-plan.md": "3c27e2e8ecd3cd466d86fbc8079479109f56e14671a05ff49213b28071b28313",
}
FIELDS = {
    "TFB20": ("barrier", "H", "CFS", CFS),
    "THA85": ("total", "H", "CFS", CFS),
    "TAB272": ("outlet", "H", "AF", AF / H),
    "ORF20": ("hatch", "E", "CFS", CFS),
    "GRL1": ("stage", "E", "FEET", 0.3048),
    "GRL20": ("flow", "E", "CFS", CFS),
}


def read(key):
    return json.loads((HERE / (key + ".json")).read_bytes())


def put(name, value):
    (HERE / (name + ".json")).write_text(
        json.dumps(value, indent=1, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


def queries():
    result = {}
    for panel, start in STARTS.items():
        t0 = stamp(start)
        for j in (0, 21, 42):
            for code, g, n in (
                ("H", "THA,TFB,TAB", "85,20,272"),
                ("E", "ORF,GRL", "20,1"),
            ):
                url = spec(
                    "req/JSONDataServlet",
                    {
                        "Stations": g,
                        "SensorNums": n,
                        "dur_code": code,
                        "Start": iso(t0 + j * DAY)[:10],
                        "End": iso(t0 + (j + 21) * DAY)[:10],
                    },
                )
                assert "2025" not in url
                result[panel + "-" + str(j) + "-" + code.lower()] = url
    assert len(result) == 24
    return result


def station_dates():
    result = {}
    for k, n in (("tfb", "20"), ("tab", "272"), ("orf", "20")):
        name = "station-" + k
        path = CACHE["OFRAW"] / (name + ".bin")
        r = legacy("identity", OF)["receipts"][name]
        assert r["sha256"] == digest(path)
        rows = []
        for p in re.findall("<tr[^>]*>(.*?)</tr>", path.read_text(), flags=re.DOTALL):
            z = [
                " ".join(re.sub("<.*?>", " ", u, flags=re.DOTALL).split())
                for u in re.findall("<td[^>]*>(.*?)</td>", p, flags=re.DOTALL)
            ]
            if len(z) == 6 and z[1] == n:
                rows.append(z)
        assert len(rows) == 1
        result[name] = {"receipt": r, "row": rows[0]}
    return result


def deps():
    prior = legacy("evaluated", GL)
    paths = [GL / f for f in prior["files"] if f.endswith(".py")]
    paths.extend([GL / "evaluated.json", OF / "identity.json"])
    for k, h in prior["dependencies"].items():
        if k.endswith((".py", "measurements.json", "feather.json")):
            assert digest(ROOT / k) == h, k
            paths.append(ROOT / k)
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(paths)}


def seal():
    assert not (HERE / "pre.json").exists() and not any(RAW.iterdir())
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    put(
        "pre",
        {
            "files": files,
            "host_plans": PLAN,
            "queries": queries(),
            "dependencies": deps(),
            "stations": station_dates(),
        },
    )


def check():
    doc = read("pre")
    assert (
        doc["host_plans"] == PLAN
        and doc["queries"] == queries()
        and doc["dependencies"] == deps()
    )
    assert doc["stations"] == station_dates()
    for k, h in doc["files"].items():
        assert digest(HERE / k) == h, k


def collect():
    check()
    for name, url in queries().items():
        time.sleep(1)
        item = fetch(name, url, 1800000)
        print(name, item["bytes"], flush=True)


def arrays(panel, civil=False):
    assert panel in STARTS
    assert not civil or panel.startswith("summer")
    start = stamp(STARTS[panel]) + H
    t = start + H * np.arange(DAYS * 24)
    x = {v[0]: np.full(t.shape, np.nan) for v in FIELDS.values()}
    quality = {k: np.zeros(t.shape, bool) for k in x}
    seen = {}
    counts = {k: Counter() for k in x}
    receipts = {}
    for name, url in queries().items():
        if not name.startswith(panel + "-"):
            continue
        p = RAW / (name + ".bin")
        doc = json.loads(p.with_suffix(".receipt").read_bytes())
        assert (
            doc["url"] == url
            and doc["sha256"] == digest(p)
            and doc["bytes"] == p.stat().st_size
        )
        contents = json.loads(p.read_bytes())
        receipts[name] = doc | {"rows": len(contents)}
        for v in contents:
            key = v["stationId"] + str(v["SENSOR_NUM"])
            if key not in FIELDS:
                counts.setdefault("additional", Counter())[key] += 1
                continue
            label, dur, unit, factor = FIELDS[key]
            assert v["durCode"] == dur and v["units"].strip() == unit
            assert v["date"] == v["obsDate"]
            dt = datetime.strptime(v["date"], "%Y-%m-%d %H:%M")
            h = stamp(dt.isoformat()) - int(civil) * H
            assert dt.year == int(panel[-4:]) and h % 900 == 0
            if not start <= h <= t[-1] or h % H != 0:
                continue
            val = v["value"]
            flag = (v["dataFlag"] or "").strip()
            stats = counts[label]
            mark = (label, h)
            if mark in seen:
                assert seen[mark] == (val, flag)
                stats["repeat"] += 1
                continue
            seen[mark] = (val, flag)
            stats["reported"] += 1
            if val is None or val in (-9997, -9998, -9999):
                stats["missing"] += 1
                continue
            if label != "stage" and val < 0:
                stats["negative"] += 1
                continue
            j = (h - start) // H
            x[label][j] = val * factor
            quality[label][j] = bool(flag)
            stats["flag_" + (flag or "blank")] += 1
    x["low"] = x["barrier"] + x["hatch"]
    x["branch"] = x["outlet"] + x["low"]
    return (
        t,
        x,
        quality,
        {
            "start": iso(t[0]),
            "end": iso(t[-1]),
            "counts": counts,
            "hours": {k: np.isfinite(v).sum() for k, v in x.items()},
            "receipts": receipts,
        },
    )


if __name__ == "__main__":
    {f.__name__: f for f in (seal, check, collect)}[sys.argv[1]]()
