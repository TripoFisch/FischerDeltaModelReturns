#!/usr/bin/env python3
"""Replay one CNRFC Sacramento HEFS issue on an observation snapshot."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import time
from collections import defaultdict
from contextlib import closing
from dataclasses import asdict
from pathlib import Path

import fdmr_py
import numpy as np
from fdmr_adapters import cnrfc, cnrfc_hefs
from fdmr_adapters.units import iso_utc
from fdmr_plugins.river_routing import centreline, fields, model
from fdmr_runner import ensemble, forecast
from fdmr_runner.publish import river_chain
from fdmr_runner.region import load_region
from fdmr_store import ChannelMeasurement, Value

DAY = 86_400


def _flow_observations(db: sqlite3.Connection, gauge, start: int, end: int) -> list[Value]:
    return [
        Value(t, v, qualifier)
        for t, v, qualifier in db.execute(
            "SELECT o.t, o.value, o.qualifier FROM obs o JOIN series s ON s.id=o.series_id "
            "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t BETWEEN ? AND ? "
            "AND o.value IS NOT NULL ORDER BY o.t", (gauge.source, gauge.site, gauge.parameter, start, end)
        )
        if math.isfinite(v)
    ]


def _available(archive: cnrfc_hefs.ArchivedForecast, method: str) -> int:
    receipt = archive.receipt
    if method == "receipt":
        return receipt.received_at
    modified = receipt.source_modified_at
    if modified is None or not archive.forecast.issue <= modified <= receipt.received_at:
        raise ValueError(f"{receipt.group} lacks a usable HTTP Last-Modified timestamp")
    return modified


def _archives(args, gauges) -> dict:
    requested = defaultdict(set)
    for g in gauges:
        if g.forecast:
            requested[g.forecast["group"]].add(g.forecast["point"])
    if args.selected:
        locations = json.loads(args.selected.read_text(encoding="utf-8"))
        archives = {g: cnrfc_hefs.load(Path(locations[g]), points) for g, points in requested.items()}
    else:
        archives = {g: cnrfc_hefs.fetch(args.archive, g, args.issue, points) for g, points in requested.items()}
    if any(a.receipt.issue != args.issue or a.receipt.group != g for g, a in archives.items()):
        raise ValueError("selected archives do not cover the requested issue and groups")
    return archives


def _raw_series(archives, gauges, availability):
    out = {}
    for g in gauges:
        if not g.forecast:
            continue
        a = archives[g.forecast["group"]]
        fc = a.forecast
        out[g.site] = ensemble.Series(fc.issue, _available(a, availability), fc.members,
                                     dict(zip(fc.targets, fc.flows[g.forecast["point"]])))
    return out


def _hash(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _inputs(db: sqlite3.Connection, region, gauges, chainage, origin: int, end: int, raw: dict):
    counts = {}

    def measurements(site):
        observations = [
            ChannelMeasurement(*r) for r in db.execute(
                "SELECT t, flow, area, width, velocity FROM channel_measurements "
                "WHERE source='usgs' AND site=? AND t<? ORDER BY t", (site, origin)
            )
        ]
        counts[site] = len(observations)
        return observations

    method = fields.channel_method(region, "river")
    shapes = fields.fit_shapes(gauges, chainage, measurements, method, now=origin)
    observations = {g.site: _flow_observations(db, g, origin - 5 * DAY, end) for g in gauges}
    inputs = [ensemble.RiverGauge(chainage[g.site], shapes[g.site], observations[g.site], raw.get(g.site)) for g in gauges]
    gauges_used = []
    for g in gauges:
        known = [v for v in observations[g.site] if v.t <= origin]
        last = known[-1] if known else None
        gauges_used.append({
            "site": g.site, "name": g.name, "chainage_m": chainage[g.site], "source": g.source,
            "archive_point": g.forecast["point"] if g.forecast else None,
            "archive_group": g.forecast["group"] if g.forecast else None,
            "held_release": g.forecast is None, "last_pre_origin_observation": asdict(last) if last else None,
            "shape": asdict(shapes[g.site]),
        })
    return inputs, observations, gauges_used, counts


def _write_trajectories(path: Path, members, scenarios):
    data = {"member_ids": members, "member_identity_kind": "source-column-position",
            "member_identity_version": [2, 0]}
    for mode, series in scenarios.items():
        for point, rows in series.items():
            times = sorted(rows.values)
            data[f"{mode}_{point}_times"] = np.array(times, dtype=np.int64)
            data[f"{mode}_{point}_discharge_m3s"] = np.array([rows.values[t] for t in times], dtype=float)
    np.savez_compressed(path, **data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("region", type=Path)
    parser.add_argument("store", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--issue", default="2026111912")
    parser.add_argument("--end", default="2026-12-03T12:00:00Z")
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--selected", type=Path, help="JSON mapping of group to immutable archive revision directory")
    parser.add_argument("--availability", choices=("source-last-modified", "receipt"), default="source-last-modified")
    parser.add_argument("--threshold", type=float, nargs="+", default=[500, 750, 1000])
    args = parser.parse_args(argv)
    args.output.mkdir(parents=True, exist_ok=True)
    args.archive = args.archive or args.output / "archive"
    begin = time.monotonic()
    region = load_region(args.region)
    gauges, chainage = river_chain(args.region, "river")
    origin, end = cnrfc.issue_time(args.issue), iso_utc(args.end)
    if end <= origin:
        raise ValueError("verification must end after the issue")
    archives = _archives(args, gauges)
    raw = _raw_series(archives, gauges, args.availability)
    members = next(iter(raw.values())).members
    common = ensemble.coherent_targets(list(raw.values()), end)
    if not common:
        raise ValueError("Sacramento forcing has no time with the whole coherent roster")
    geo_path = args.region / "river.json"
    geo = json.loads(geo_path.read_text(encoding="utf-8"))
    line = centreline.Centreline([tuple(c) for c in geo["coords"]], geo["chainage_m"])
    reach = next(r for r in region.reaches if r["id"] == "river")
    length = geo.get("model_length_m", max(chainage[g.site] for g in gauges))
    handoff, off = centreline.nearest(line, *reach["drawn_to"])
    if off > 1000:
        raise ValueError("Delta handoff lies more than 1 km from the model centerline")
    probes = {site: chainage[site] for site in raw} | {"delta_handoff": handoff}
    store = args.store.resolve()
    with closing(sqlite3.connect(store.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        inputs, observations, gauge_info, measurements = _inputs(db, region, gauges, chainage, origin, end, raw)
    print(f"routing {len(members)} members through {len(common) - 1} nominal hours", flush=True)
    free = ensemble.route_river(length, inputs, probes, end)
    anchored = ensemble.route_river(length, inputs, probes, end, anchored=True)
    weather = ensemble.weather_manifest(members, {"mode": "deterministic", "reference": "Shared condition. "
                                                  "The river discharge equations do not use atmospheric forcing."})
    routed = {f"{mode}:{site}": series for mode, scenario in (("free", free), ("anchored", anchored))
              for site, series in scenario.items()}
    outcome_inputs = observations | {f"{mode}:{site}": values for mode in ("free", "anchored")
                                    for site, values in observations.items()}
    readiness = ensemble.forecast_readiness(raw, routed, outcome_inputs, weather=weather,
                                           operations={"keswick_release": None, "american_release": None})
    readiness["member_identity"] = {g: a.forecast.member_identity for g, a in archives.items()}
    readiness["code_sha256"] = _hash(Path(ensemble.__file__))
    readiness["member_identity_code_sha256"] = _hash(Path(cnrfc_hefs.__file__))
    readiness["availability_basis"] = args.availability
    readiness["operation_assumptions"] = {
        "keswick_release": "The replay holds the latest pre-origin observation; no 336-hour operation forcing supplied.",
        "american_release": "No 336-hour regulated Folsom/Nimbus outflow supplied; Folsom inflow is not a substitute.",
    }
    readiness["routing_interpretation"] = "Downstream-conditioned reconstruction; not an independent causal forecast."
    sites = {}
    for site, values in raw.items():
        sites[site] = {
            "raw": ensemble.matched_scores({"raw": values}, observations[site], end, args.threshold),
            "shared_routing": ensemble.matched_scores({"raw": values, "free": free[site], "anchored": anchored[site]},
                                                       observations[site], end, args.threshold),
        }
    _write_trajectories(args.output / "member-trajectories.npz", members,
                        {"raw": raw, "free": free, "anchored": anchored})
    locations = {g: str(a.directory.resolve()) for g, a in archives.items()}
    (args.output / "selected-archives.json").write_text(json.dumps(locations, indent=2), encoding="utf-8")
    result = {
        "format": "fdmr-sacramento-hefs-experiment", "version": [2, 0],
        "issue": origin, "verification_end": end, "availability_basis": args.availability,
        "weather": weather, "readiness": readiness,
        "archives": {
            g: asdict(a.receipt) | {"targets": len(a.forecast.targets), "native_end": a.forecast.targets[-1],
                                   "point_ids": list(a.forecast.flows), "member_identity": a.forecast.member_identity}
            for g, a in archives.items()
        },
        "routing": {
            "code_sha256": {m.__name__: _hash(Path(m.__file__))
                            for m in (cnrfc_hefs, ensemble, fields, model, forecast, fdmr_py)},
            "region": region.id, "reach": "river",
            "geometry_sha256": _hash(geo_path), "store_sha256": _hash(store),
            "common_forcing_end": common[-1], "members": members,
            "wave_and_water_calibration": "unity", "step_seconds": 900,
            "free": "unadjusted HEFS after a common pre-origin river history",
            "anchored": "same history and HEFS members, with the measured–HEFS offset tapered over 24 hours",
            "gauges": gauge_info, "pre_origin_channel_measurements": measurements,
            "delta_handoff_chainage_m": handoff, "delta_handoff_offline_distance_m": off,
            "availability": {mode: {name: max(s.values, default=None) for name, s in by_point.items()}
                             for mode, by_point in {"free": free, "anchored": anchored}.items()},
        },
        "observation_vintage": "Latest revised observations filtered by measurement timestamp. "
                               "The store cannot reconstruct the availability or original values as issued.",
        "interpretation": "Historical issue replay for one event. HTTP Last-Modified is evidence about the archive object; "
                          "the original runner receipt and joint weather member correspondence are unavailable.",
        "seconds": round(time.monotonic() - begin, 2), "sites": sites,
    }
    (args.output / "scores.json").write_text(json.dumps(result, allow_nan=False, separators=(",", ":")), encoding="utf-8")
    (args.output / "readiness.json").write_text(json.dumps(readiness, allow_nan=False, indent=2), encoding="utf-8")
    print(f"wrote {args.output / 'scores.json'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
