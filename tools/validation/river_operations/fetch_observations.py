"""Freeze public April operations observations, never opening a production store.

The raw cache retains USGS's approval_status AND qualifier; the existing adapter
stores approval_status in Store.qualifier. Raw JSON is the provenance authority.
Use a fresh --out for a revised retrieval; an existing cache is hash-checked and
replayed. No downstream record is used to infer an unmeasured tributary input.
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import statistics
import sys
from collections import Counter
from datetime import UTC, datetime
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))
from fdmr_adapters.cdec import SENSORS, CdecAdapter, to_utc
from fdmr_adapters.http import request
from fdmr_adapters.usgs import BASE, UsgsAdapter, api_key
from fdmr_store import ChannelMeasurement, Store

START = "2026-04-01T07:00:00Z"
END = "2026-04-26T07:00:00Z"
MAIN = ("11370500", "11377100", "11389500", "11390500", "11425500", "11447650")
TRIBUTARIES = ("11372000", "11374000", "11376000", "11376550", "11381500", "11383500", "11407000", "11421000", "11446500")


def utc_now():
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def epoch(value):
    return int(datetime.fromisoformat(value).timestamp())


class RawCache:
    def __init__(self, folder, transport=request, *, offline=False):
        self.folder = Path(folder)
        (self.folder / "raw").mkdir(parents=True, exist_ok=True)
        self.transport = transport
        self.offline = offline
        self.manifest_path = self.folder / "raw_manifest.json"
        self.manifest = json.loads(self.manifest_path.read_text()) if self.manifest_path.exists() else []
        self.by_url = {r["url"]: r for r in self.manifest}
        key = api_key()
        self.headers = {"X-Api-Key": key} if key else {}

    def get_json(self, url):
        if url in self.by_url:
            entry = self.by_url[url]
            raw = (self.folder / entry["path"]).read_bytes()
            if sha256(raw).hexdigest() != entry["sha256"]:
                raise ValueError(f"raw cache hash mismatch: {entry['path']}")
            return json.loads(raw)
        if self.offline:
            raise ValueError(f"offline cache miss: {url}")
        headers = self.headers if urlsplit(url).hostname == "api.waterdata.usgs.gov" else {}
        raw = self.transport(url, headers=headers, timeout=25, retries=1, max_wait_s=5)
        result = json.loads(raw)
        path = f"raw/{sha256(url.encode()).hexdigest()}.json"
        (self.folder / path).write_bytes(raw)
        entry = {"url": url, "fetched_at_utc": utc_now(), "path": path,
                 "sha256": sha256(raw).hexdigest(), "bytes": len(raw)}
        self.manifest.append(entry)
        self.by_url[url] = entry
        self.manifest_path.write_text(json.dumps(self.manifest, indent=2) + "\n")
        return result


def coverage(rows, start, end):
    rows = [r for r in rows if start <= epoch(r["time"]) < end]
    times = sorted({epoch(r["time"]) for r in rows})
    gaps = [b-a for a, b in pairwise(times)]
    vals = [float(r["value"]) for r in rows if r.get("value") not in (None, "")]
    return {"count": len(rows), "unique_times": len(times), "non_null": len(vals),
            "first_utc": min((r["time"] for r in rows), default=None),
            "last_utc": max((r["time"] for r in rows), default=None),
            "median_step_seconds": statistics.median(gaps) if gaps else None,
            "max_gap_seconds": max(gaps, default=None),
            "min_cfs": min(vals, default=None), "max_cfs": max(vals, default=None),
            "approval_status_counts": dict(Counter(str(r.get("approval_status")) for r in rows)),
            "qualifier_counts": dict(Counter(str(r.get("qualifier")) for r in rows)),
            "time_series_ids": sorted({r.get("time_series_id", "") for r in rows})}


def copy_pre_event_channels(source, dest, sites, cutoff):
    """The caller must supply an immutable backup, not the active DB."""
    digest = sha256()
    with Path(source).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    db = sqlite3.connect(Path(source).resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    cutoff_utc = datetime.fromtimestamp(cutoff, UTC).isoformat().replace("+00:00", "Z")
    summary = {"source_path": str(source), "source_sha256": digest.hexdigest(), "cutoff_exclusive_utc": cutoff_utc, "sites": {}}
    try:
        for site in sites:
            rows = db.execute("SELECT t,flow,area,width,velocity FROM channel_measurements WHERE source='usgs' AND site=? AND t<? ORDER BY t", (site, cutoff)).fetchall()
            dest.put_channel_measurements("usgs", site, [ChannelMeasurement(*r) for r in rows])
            good = [r for r in rows if r[1] > 0 and r[2] and r[3] and r[4] and r[2] > 0 and r[3] > 0 and r[4] > 0]
            summary["sites"][site] = {"count": len(rows), "positive_complete_count": len(good),
                                       "min_complete_flow_m3s": min((r[1] for r in good), default=None),
                                       "max_complete_flow_m3s": max((r[1] for r in good), default=None),
                                       "latest_t": max((r[0] for r in rows), default=None)}
    finally:
        db.close()
    return summary


def trim_store(path):
    """OGC intervals include their endpoint; benchmark stores use [start, end)."""
    with sqlite3.connect(path) as db:
        db.execute("DELETE FROM obs WHERE t<? OR t>=?", (epoch(START), epoch(END)))


def export_usgs_csv(cache, path):
    """Keep source quality flags independent of the adapter's approval flag."""
    begin, finish = epoch(START), epoch(END)
    with Path(path).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["site", "time_utc", "discharge_cfs", "approval_status", "qualifier", "time_series_id", "raw_sha256"])
        writer.writeheader()
        for entry in cache.manifest:
            if "/continuous/" not in entry["url"]:
                continue
            for feature in cache.get_json(entry["url"]).get("features", []):
                p = feature["properties"]
                if begin <= epoch(p["time"]) < finish:
                    writer.writerow({"site": p["monitoring_location_id"], "time_utc": p["time"], "discharge_cfs": p["value"],
                                     "approval_status": p.get("approval_status"), "qualifier": p.get("qualifier"),
                                     "time_series_id": p.get("time_series_id"), "raw_sha256": entry["sha256"]})


def fetch_usgs_extra(out, site, parameter, *, location, channel_backup=None, offline=False, transport=request):
    cache = RawCache(out, transport=transport, offline=offline)
    store = Store(out / "observations.sqlite")
    try:
        if location:
            cache.get_json(f"{BASE}/collections/monitoring-locations/items/USGS-{site}?f=json")
        UsgsAdapter(store, client=cache).fetch_values(site, parameter, f"{START}/{END}")
        rows = [f["properties"] for entry in cache.manifest if "/continuous/" in entry["url"]
                for f in cache.get_json(entry["url"]).get("features", [])]
        stats = coverage(rows, epoch(START), epoch(END))
        stats.update({"site": site, "parameter": parameter})
        (out / "coverage.json").write_text(json.dumps(stats, indent=2) + "\n")
        if channel_backup:
            summary = copy_pre_event_channels(channel_backup, store, [site], epoch(START))
            (out / "channel_coverage.json").write_text(json.dumps(summary, indent=2) + "\n")
        export_usgs_csv(cache, out / "discharge.csv")
    finally:
        store.close()
    trim_store(out / "observations.sqlite")


def fetch_supplemental(out, *, channel_backup=None, offline=False, transport=request):
    """Known, independently gauged Feather inputs and tidal-filtered Freeport.

    FSB already includes Yuba, but excludes the downstream Bear confluence.
    No query for unavailable NIC discharge and no zero-valued substitute.
    """
    out = Path(out)
    cache = RawCache(out / "cdec", transport=transport, offline=offline)
    store = Store(out / "cdec_observations.sqlite")
    adapter = CdecAdapter(store, client=cache)
    begin, finish = epoch(START), epoch(END)
    summary, retained = {}, {}
    try:
        for site, parameter, duration in [("FSB", "discharge", "E"), ("GRL", "discharge", "E"), ("THA", "regulated_release", "H")]:
            adapter.fetch_values(site, parameter, begin, finish, duration)
            values = store.values("cdec", site, parameter, begin, finish)
            retained[site] = {v.t: v for v in values}
            gaps = [b.t-a.t for a, b in pairwise(values)]
            summary[site] = {"parameter": parameter, "duration": duration, "count": len(values),
                             "first_t": values[0].t if values else None, "last_t": values[-1].t if values else None,
                             "min_m3s": min((v.value for v in values), default=None),
                             "max_m3s": max((v.value for v in values), default=None),
                             "max_gap_s": max(gaps, default=None),
                             "qualifier_counts": dict(Counter(str(v.qualifier) for v in values))}
        (out / "cdec_coverage.json").write_text(json.dumps(summary, indent=2) + "\n")
        with (out / "cdec_discharge.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["site", "time_utc", "date_pst", "value_cfs", "unit", "data_flag", "retained", "stored_m3s", "raw_sha256"])
            writer.writeheader()
            for entry in cache.manifest:
                for row in cache.get_json(entry["url"]) or []:
                    t = to_utc(row["date"])
                    site = row["stationId"]
                    if site not in retained or not begin <= t < finish:
                        continue
                    stored = retained[site].get(t)
                    convert = SENSORS[summary[site]["parameter"]].convert.get((row.get("units") or "").strip())
                    original = row.get("value")
                    converted = convert(original) if convert and original is not None else None
                    flag = (row.get("dataFlag") or "").strip() or None
                    kept = stored is not None and converted == stored.value and flag == stored.qualifier
                    writer.writerow({"site": site, "time_utc": datetime.fromtimestamp(t, UTC).isoformat(),
                                     "date_pst": row["date"], "value_cfs": row.get("value"), "unit": row.get("units"),
                                     "data_flag": row.get("dataFlag"), "retained": kept,
                                     "stored_m3s": stored.value if kept else None, "raw_sha256": entry["sha256"]})
    finally:
        store.close()
    trim_store(out / "cdec_observations.sqlite")
    fetch_usgs_extra(out / "bear", "11424000", "discharge", location=True,
                     channel_backup=channel_backup, offline=offline, transport=transport)
    fetch_usgs_extra(out / "freeport_net", "11447650", "discharge_tidally_filtered", location=False,
                     offline=offline, transport=transport)


def freeze_geometry(region, out):
    """Retain the first geographic snapshot; later runs verify and reuse it."""
    for reach in ["river", "feather"]:
        target = Path(out) / f"{reach}_geometry.json"
        provenance = Path(out) / ("geometry_provenance.json" if reach == "river" else "feather_geometry_provenance.json")
        if target.exists() or provenance.exists():
            expected = json.loads(provenance.read_text())["sha256"]
            if sha256(target.read_bytes()).hexdigest() != expected:
                raise ValueError(f"frozen geometry hash mismatch: {target}")
            continue
        source = Path(region) / f"{reach}.json"
        raw = source.read_bytes()
        data = json.loads(raw)
        target.write_bytes(raw)
        record = {"source_path": str(source.resolve()), "sha256": sha256(raw).hexdigest(),
                  "fetched_at_utc": utc_now(), "built": data.get("built"),
                  "note": "Static geographic mapping; geometry build date is not a pre-event flow calibration."}
        provenance.write_text(json.dumps(record, indent=2) + "\n")


def write_input_gaps(out):
    items = [
        {"input": "USGS 11407000 Feather at Oroville discharge", "status": "no_observations_in_window",
         "evidence": "2026-12-03 bounded April query returned no continuous discharge; station is not total Feather release."},
        {"input": "CDEC NIC Feather near Nicolaus discharge", "status": "not_published_at_station",
         "evidence": "2026-12-03 station metadata has stage but no discharge sensor; empty sensor-20 response retained in original evidence package.",
         "url": "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=NIC"},
        {"input": "Sacramento diversions and returns: Red Bluff/Tehama-Colusa/Corning, GCID Hamilton City, Sacramento Settlement Contractors, Colusa Basin Drain, seepage and smaller channels",
         "status": "not_collected", "reason": "Bounded source search did not recover event-resolution direct measurements. Do not infer from withheld main-stem residuals or substitute zero."},
        {"input": "FSB to Feather mouth", "status": "requires_routing_and_Bear_inflow",
         "evidence": "FSB is downstream of Yuba but upstream of Bear; do not add Yuba twice."},
        {"input": "Mill and Deer gauged discharge", "status": "not_mouth_discharge",
         "reason": "Below-gauge diversions and tributary travel remain unaccounted."},
        {"input": "Freeport instantaneous discharge", "status": "tidal_observation",
         "reason": "Non-tidal routing should use a declared compatible statistic; supplemental USGS 72137 is available separately."},
    ]
    (Path(out) / "input_gaps.json").write_text(json.dumps({"created_at_utc": utc_now(), "items": items}, indent=2) + "\n")


def write_dataset_manifest(out):
    filenames = ["observations.sqlite", "discharge.csv", "coverage.json", "raw_manifest.json", "channel_coverage.json",
                 "river_geometry.json", "geometry_provenance.json", "feather_geometry.json", "feather_geometry_provenance.json",
                 "cdec_observations.sqlite", "cdec_discharge.csv", "cdec_coverage.json", "cdec/raw_manifest.json", "input_gaps.json"]
    filenames += [f"{folder}/{name}" for folder in ["bear", "freeport_net"]
                  for name in ["observations.sqlite", "discharge.csv", "coverage.json", "raw_manifest.json", "channel_coverage.json"]]
    records = []
    for name in filenames:
        path = Path(out) / name
        if path.is_file():
            raw = path.read_bytes()
            records.append({"path": name, "bytes": len(raw), "sha256": sha256(raw).hexdigest()})
    (Path(out) / "dataset_manifest.json").write_text(json.dumps(records, indent=2) + "\n")


def main(argv=None, *, transport=request):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="isolated scratch directory")
    parser.add_argument("--channel-backup", type=Path, help="immutable backup; NEVER the production database")
    parser.add_argument("--sites", nargs="+", default=list(MAIN + TRIBUTARIES))
    parser.add_argument("--supplemental", action="store_true", help="fetch known CDEC Feather, USGS Bear and filtered Freeport observations")
    parser.add_argument("--region", type=Path, help="existing region directory containing river.json and feather.json to freeze")
    parser.add_argument("--offline", action="store_true", help="replay and hash-check cached responses; refuse network requests")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.region:
        freeze_geometry(args.region, args.out)
    cache = RawCache(args.out, transport=transport, offline=args.offline)
    store = Store(args.out / "observations.sqlite")
    adapter = UsgsAdapter(store, client=cache)
    begin, finish = epoch(START), epoch(END)
    result = {"start_inclusive_utc": START, "end_exclusive_utc": END,
              "calendar_timezone": "America/Los_Angeles", "created_at_utc": utc_now(),
              "sites": {}, "errors": {},
              "roles": {s: ("release_forcing" if s == MAIN[0] else "withheld_mainstem" if s in MAIN else "candidate_tributary") for s in args.sites}}
    try:
        for site in args.sites:
            try:
                location = cache.get_json(f"{BASE}/collections/monitoring-locations/items/USGS-{site}?f=json")
                n = adapter.fetch_values(site, "discharge", f"{START}/{END}")
                rows = []
                for entry in cache.manifest:
                    if "/continuous/" in entry["url"] and f"USGS-{site}" in entry["url"]:
                        page = json.loads((args.out / entry["path"]).read_bytes())
                        rows.extend(f["properties"] for f in page.get("features", []))
                stats = coverage(rows, begin, finish)
                stats["location"] = location.get("geometry")
                stats["name"] = location.get("properties", {}).get("monitoring_location_name")
                stats["adapter_rows_stored"] = n
                result["sites"][site] = stats
                print(json.dumps({site: stats}), flush=True)
            except (OSError, RuntimeError, ValueError, KeyError) as exc:
                result["errors"][site] = str(exc)
                print(json.dumps({site: {"error": str(exc)}}), flush=True)
            (args.out / "coverage.json").write_text(json.dumps(result, indent=2) + "\n")
        if args.channel_backup:
            summary = copy_pre_event_channels(args.channel_backup, store, args.sites, begin)
            (args.out / "channel_coverage.json").write_text(json.dumps(summary, indent=2) + "\n")
        export_usgs_csv(cache, args.out / "discharge.csv")
    finally:
        store.close()
    trim_store(args.out / "observations.sqlite")
    if args.supplemental:
        fetch_supplemental(args.out, channel_backup=args.channel_backup, offline=args.offline, transport=transport)
    write_input_gaps(args.out)
    write_dataset_manifest(args.out)
    print(json.dumps({"complete": not result["errors"], "out": str(args.out), "raw_responses": len(cache.manifest)}))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
