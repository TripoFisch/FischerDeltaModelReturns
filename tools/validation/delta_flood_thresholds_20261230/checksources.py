"""Reassemble the same checked support for two independent satellite instruments."""

import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
from acquire import SUB
from fetch import digest
from mapped import load_layers
from pyproj import Transformer
from rasterio.transform import Affine
from score import assemble, hydro
from transfer import observations

D = Path(__file__).resolve().parent
LIFT = D.parent / "delta_flood_lift_20261230"
DR = D.parent / "delta_flood_drainage_20261230"
BOUND = D.parent / "delta_flood_boundary_20261230"
SEC = D.parent / "delta_flood_sections_20261230"
PERIOD = (1998, 2006, 2011)


def save(p, d):
    p.write_text(json.dumps(d, sort_keys=True, allow_nan=False, indent=2) + "\n")


def load(d, fn):
    p = d / fn
    verify = json.loads((d / "verified.json").read_bytes())
    assert digest(p) == verify.get("sha256", verify.get("hashes", {}))[fn]
    return json.loads(p.read_bytes())


def priors():
    r = load(SEC, "opening.json")["plans"]
    linear = r["all"]["gates"]["linear_sparse"]
    assert not linear["blocked"]
    low, high = load(SEC, "parallel.json")["range"]
    return {
        "single": low,
        "opening": linear["q0"],
        "pair": high,
        "activation_level": linear["lower"],
        "fold_openings": {
            k: v["gates"]["linear_sparse"]["q0"]
            for k, v in r.items()
            if k in ("2016", "2017", "2019", "2023")
        },
    }


def histories(source):
    daily = {}
    for y in PERIOD:
        season = hydro(source if y == 2011 else source / str(y), y)[0]
        for day, v in season.items():
            assert day not in daily and day.year == y and day.month <= 5
            daily[day] = v[0]
    return daily


def recent(daily, day):
    q = daily[day]
    seq = []
    for n in range(8):
        earlier = day - timedelta(days=n)
        if earlier not in daily:
            break
        seq.append(daily[earlier])
    return {
        "q": q,
        "delta": q - seq[1] if len(seq) > 1 else None,
        "q3": max(seq[:4]) if len(seq) >= 4 else None,
        "q7": max(seq) if len(seq) == 8 else None,
    }


def scenes(source, target, boundary):
    verified = load(LIFT, "sources.json")
    for year in PERIOD:
        frame = verified[str(year)]
        data = source if year == 2011 else source / str(year)
        for k, h in frame["sha256"].items():
            assert digest(data / k) == h
        for record in frame["images"].values():
            assert digest(data / (record["id"] + ".npz")) == record["sha256"]
    reference = load(DR, "sources.json")["photos"]
    images, bed, source_record = assemble(source, PERIOD)
    for year in PERIOD:
        assert json.loads(json.dumps(source_record[year])) == verified[str(year)]
    assert np.allclose(source_record["grid"]["affine"], verified["grid"]["affine"])
    trans = Affine(*source_record["grid"]["affine"][:6]) * Affine.translation(40, 57)
    point = verified["1998"]["station"]
    assert all(verified[str(y)]["station"] == point for y in PERIOD)
    anchor = Transformer.from_crs(4326, 32610, always_xy=True).transform(*point)
    x, y = ~trans * anchor
    layers, _, receipt = load_layers(boundary, bed[SUB], trans)
    assert json.loads(json.dumps(receipt)) == load(BOUND, "sources.json")["map"]
    daily = histories(source)
    second, evidence = observations(source, target)
    assert json.loads(json.dumps(evidence)) == reference
    records = {}
    for d, (raw, idx) in images.items():
        flags = raw[SUB]
        ok = (flags & 59) == 0
        if ok.mean() >= 0.65:
            records[str(d)] = {"sensor": "L5", "flag": flags & 128 != 0, "ok": ok}
    for day, r in second.items():
        if r["ok"].mean() >= 0.65:
            assert day not in records
            records[day] = {"sensor": "L7", **r}
    for day, r in records.items():
        when = date.fromisoformat(day)
        r["daily"] = recent(daily, when) if when in daily else None
        assert when.year in PERIOD and when.month <= 5
    return records, layers, (x, y)
