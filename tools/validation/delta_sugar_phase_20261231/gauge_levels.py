"""Archive stage metadata and duplicate representations for the fixed panel."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime
import gzip
import html
from io import StringIO
import json
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
from fdmr_adapters.cdec import to_utc

HERE = Path(__file__).resolve().parent
SUGAR = HERE.parent / "delta_sugar_cut_20261231"
sys.path.insert(0, str(SUGAR))
from entrance import CASES, digest, read, require, write
from capture import CIVIL, BASE
from quality import drop_plateaus, paired

STATIONS = HERE.parent / "delta_cross_site_20261231/receipt.json"
GAUGES = ("SGA", "OLD", "ORX", "DGL", "GLE", "TPP")


def location(path, site):
    body = gzip.decompress(path.read_bytes())
    cleaned = " ".join(html.unescape(re.sub("<[^>]*>", " ", body.decode(errors="replace"))).split())
    model = read(STATIONS)["mapping"][site]
    require(all(x in cleaned for x in ("Station ID " + site, "NAVD88", "FEET 1 ( event )")), "station metadata")
    pair = re.search(r"Latitude ([-.0-9]+). Longitude ([-.0-9]+)", cleaned)
    require(pair is not None and np.allclose(model["point"], [float(pair[2]), float(pair[1])],
                                             atol=1e-6, rtol=0), "station coordinates")
    return dict(sha256=digest(path), coordinates=model["point"], navd88=True, channel=model["channel"])


def collect(maps, folder):
    seal = HERE / "levels-lock.json"
    receipt = read(seal)
    require(int(time.time()) > receipt["sealed"], "seal first")
    folder.mkdir(exist_ok=True)
    source = {}
    metadata = {}
    for site in GAUGES[1:]:
        metadata[site] = location(maps / (site + ".html.gz"), site)
        for case in CASES:
            m = receipt["runs"][case]
            left, right = [datetime.fromtimestamp(t, CIVIL).strftime("%Y-%m-%dT%H:%M")
                           for t in (m["issue"] - 21600, m["end"])]
            for fmt in ("JSON", "CSV"):
                params = dict(Stations=site, SensorNums=1, dur_code="E", Start=left, End=right)
                url = BASE + fmt + "DataServlet?" + urlencode(params)
                key = f"{case}-{site}.{fmt.lower()}"
                file = folder / key
                proof = folder / (key + ".receipt")
                if proof.exists():
                    previous = read(proof)
                    require(digest(file) == previous["sha256"] and previous["url"] == url, "old retrieval")
                    source[key] = previous
                    continue
                require(not file.exists(), "unregistered file")
                for trial in range(3):
                    try:
                        with urlopen(url, timeout=28) as response:
                            raw = response.read(3000001)
                        require(0 < len(raw) <= 3000000, "length")
                        rows = json.loads(raw) if fmt == "JSON" else list(csv.DictReader(
                            StringIO(raw.decode("utf-8-sig"))))
                        require(isinstance(rows, list), "response")
                    except (OSError, ValueError):
                        if trial == 2:
                            raise
                        time.sleep(2**(trial + 1))
                    else:
                        break
                with file.open("xb") as f:
                    f.write(raw)
                obs = dict(site=site, case=case, url=url, format=fmt, received=int(time.time()),
                           records=len(rows), bytes=len(raw), sha256=digest(file))
                write(proof, obs)
                source[key] = obs
                time.sleep(.65)
        print(site, len(source), flush=True)
    write(folder / "level-sources.json", dict(responses=source, metadata=metadata, seal=digest(seal),
                                              sga=digest(SUGAR / "retrieval.json")))


def series(file, proof):
    station = proof["site"]
    require(digest(file) == proof["sha256"], "changed source")
    data = []
    excluded = Counter()
    if proof["format"] == "JSON":
        for r in read(file):
            require((r["stationId"], r["durCode"], r["SENSOR_NUM"], r["units"]) ==
                    (station, "E", 1, "FEET"), "JSON source")
            data.append((to_utc(r["date"]), r["date"] == r["obsDate"], r["value"], r["dataFlag"]))
    else:
        with file.open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                require((r["STATION_ID"], r["DURATION"], r["SENSOR_NUMBER"], r["UNITS"]) ==
                        (station, "E", "1", "FEET"), "CSV source")
                t = datetime.strptime(r["DATE TIME"], "%Y%m%d %H%M").replace(tzinfo=CIVIL)
                if t.utcoffset() != t.replace(fold=1).utcoffset():
                    excluded["ambiguous"] += 1
                    continue
                data.append((int(t.timestamp()), r["DATE TIME"] == r["OBS DATE"], r["VALUE"], r["DATA_FLAG"]))
    require(len(data) + excluded["ambiguous"] == proof["records"], "record count")
    hits = Counter(x[0] for x in data)
    values = {}
    for t, same, x, flag in data:
        try:
            v = float(x)
        except (TypeError, ValueError):
            v = np.nan
        if hits[t] > 1:
            excluded["duplicate"] += 1
        elif t % 900:
            excluded["off_clock"] += 1
        elif not same:
            excluded["observation_time"] += 1
        elif (flag or "").strip():
            excluded["flag"] += 1
        elif not np.isfinite(v) or v <= -9999:
            excluded["invalid"] += 1
        else:
            values[t] = v
    return values, dict(excluded=dict(excluded), accepted=len(values))


def field(previous, folder, registry, key, site, meta):
    if site == "SGA":
        raw = read(SUGAR / "retrieval.json")["responses"]
        return paired(previous / "observations", raw, key, 1, meta)
    times = np.arange(meta["issue"] - 21600, meta["end"] + 1, 900)
    tables, info = [], {}
    for fmt in ("json", "csv"):
        name = f"{key}-{site}." + fmt
        entry = registry["responses"][name]
        require(entry["case"] == key and entry["site"] == site, "site or clock")
        data, info[fmt] = series(folder / name, entry)
        tables.append(np.array([data.get(t, np.nan) for t in times]))
    a, b = tables
    valid = np.isfinite(a) & np.isfinite(b)
    common = valid & np.isclose(a, b, rtol=0, atol=.0001)
    all_obs = np.where(common, a, np.nan)
    stuck = drop_plateaus(all_obs, times)
    history = all_obs[:25]
    h = history[np.isfinite(history)]
    y = all_obs[25:]
    info.update(disagreement=int((valid & ~common).sum()), unsupported=int(np.sum(np.isfinite(a) != np.isfinite(b))),
                withheld=stuck, paired=int(np.isfinite(y).sum()))
    return y, (float(h[-1]) if len(h) else None), info


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("maps", type=Path)
    p.add_argument("folder", type=Path)
    collect(**vars(p.parse_args()))
