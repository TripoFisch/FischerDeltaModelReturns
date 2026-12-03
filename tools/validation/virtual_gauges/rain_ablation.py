"""Compare Stage IV and archived hourly MRMS forcing at a configured gauge.

Use archived native inputs from a scratch directory and write a retrospective
comparison. This command does not change the runner's inflows or store.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from urllib.parse import parse_qs, urlsplit

from fdmr_adapters import http, mrms, nws_precip
from fdmr_adapters.usgs import PARAMETERS, UsgsAdapter
from fdmr_plugins.river_routing import runoff
from fdmr_store import Store

HOUR = 3600
DAY = 24 * HOUR


def forcing_variants(spin: list[float], stage_daily: list[float], mrms_hourly: list[float]) -> dict[str, list[float]]:
    """Three forcings with identical antecedent weather and native day bounds."""
    if len(mrms_hourly) != 24 * len(stage_daily):
        raise ValueError("MRMS and Stage IV must cover the same whole days")
    if not all(nws_precip.valid_amount(v) for source in (spin, stage_daily, mrms_hourly) for v in source):
        raise ValueError("missing rain prevents a paired forcing comparison")
    mrms_daily = [sum(mrms_hourly[i:i + 24]) for i in range(0, len(mrms_hourly), 24)]
    return {
        "stage_iv": spin + [v / 24 for v in stage_daily for _ in range(24)],
        "mrms_daily": spin + [v / 24 for v in mrms_daily for _ in range(24)],
        "mrms_hourly": spin + mrms_hourly,
    }


def paired_scores(start: int, hours: int, gauge: dict[int, float], flows: dict[str, list[float]], base: float) -> dict:
    """Compare all estimates on the same observed hours above a fixed gauge base."""
    if not flows or any(len(values) != hours for values in flows.values()):
        raise ValueError("all estimates must share the comparison window")
    indices = [i for i in range(hours) if start + i * HOUR in gauge]
    if not indices:
        raise ValueError("no observed gauge hours overlap the comparison")
    observed = [max(0.0, gauge[start + i * HOUR] - base) for i in indices]
    variants = {}
    for name, values in flows.items():
        modeled = [values[i] for i in indices]
        errors = [p - o for p, o in zip(modeled, observed)]
        peak = max(modeled)
        variants[name] = {
            "volume_m3": sum(modeled) * HOUR,
            "peak_m3_s": peak,
            "peak_hour_utc": start + indices[modeled.index(peak)] * HOUR,
            "rmse_m3_s": math.sqrt(sum(e**2 for e in errors) / len(errors)),
            "mae_m3_s": sum(abs(e) for e in errors) / len(errors),
            "bias_m3_s": sum(errors) / len(errors),
        }
    observed_peak = max(observed)
    return {
        "paired_hours": len(indices),
        "total_hours": hours,
        "observed_volume_m3": sum(observed) * HOUR,
        "observed_peak_m3_s": observed_peak,
        "observed_peak_hour_utc": start + indices[observed.index(observed_peak)] * HOUR,
        "base_flow_m3_s": base,
        "paired_hours_utc": [start + i * HOUR for i in indices],
        "paired_storm_flow_m3_s": {"observed": observed, **{name: [values[i] for i in indices] for name, values in flows.items()}},
        "variants": variants,
    }


class ArchivedGauge:
    """One complete archived USGS continuous-observations response."""

    def __init__(self, data: bytes, site: str, parameter: str) -> None:
        self.page = json.loads(data)
        actual = {(v["properties"]["monitoring_location_id"], v["properties"]["parameter_code"])
                  for v in self.page["features"]}
        self.want = (f"USGS-{site}", PARAMETERS[parameter][0])
        if actual != {self.want} or any(link["rel"] == "next" for link in self.page.get("links", [])):
            raise ValueError("gauge archive must contain the complete requested USGS site and parameter only")

    def get_json(self, url: str) -> dict:
        parsed = urlsplit(url)
        query = parse_qs(parsed.query)
        requested = (query["monitoring_location_id"][0], query["parameter_code"][0])
        if not parsed.path.endswith("/continuous/items") or requested != self.want:
            raise ValueError("USGS request does not match the gauge archive")
        return self.page


def _hourly_gauge(store: Store, site: str, parameter: str, start: int, end: int) -> dict[int, float]:
    grouped: dict[int, list[float]] = {}
    for value in store.values("usgs", site, parameter, start, end, present=True):
        if math.isfinite(value.value) and value.value >= 0:
            grouped.setdefault(value.t // HOUR * HOUR, []).append(value.value)
    return {t: sum(points) / len(points) for t, points in grouped.items() if len(points) >= 3}


def _comparison(args: argparse.Namespace) -> dict:
    from fdmr_runner import virtual

    start, end = args.start, args.end
    if not (start < end and start % DAY == end % DAY == 12 * HOUR):
        raise ValueError("use an increasing UTC comparison interval bounded by 12:00 UTC")
    if not 0 < args.min_cell_coverage <= 1:
        raise ValueError("minimum cell coverage must be in (0, 1]")
    gauge = next((g for g in virtual.load(args.region) if g["id"] == args.catchment), None)
    if gauge is None:
        raise ValueError(f"configured catchment {args.catchment!r} was not found")
    measured = gauge.get("measured", {})
    if measured.get("source") != "usgs":
        raise ValueError("choose a virtual catchment configured with a USGS gauge")
    site, parameter = measured["site"], measured.get("parameter", "discharge")
    catchment = gauge["catchment"]
    area = {"site": virtual.site(gauge), "points": catchment["points"], "radius_m": virtual.RADIUS_M, "nearest": True}
    spin_start = start - virtual.SPIN_UP_S
    stage_files = {}

    def stage_fetch(url: str) -> bytes:
        name = urlsplit(url).path.rsplit("/", 1)[1]
        data = (args.stage_iv / name).read_bytes()
        stage_files[name] = {"url": url, "sha256": hashlib.sha256(data).hexdigest()}
        return data

    store = Store()
    nws_precip.NwsPrecipAdapter(store, stage_fetch).fetch([area], spin_start + DAY, end)
    stage_daily = {
        v.t: v.value for v in store.values("nws-precip", area["site"], "precipitation_24h", spin_start + DAY, end + 1)
        if not v.qualifier or _coverage_ratio(v.qualifier) >= args.min_cell_coverage
    }
    spin = [stage_daily[t] / 24 if t in stage_daily else None
            for t in range(spin_start + DAY, start + 1, DAY) for _ in range(24)]
    stage_event = [stage_daily.get(t) for t in range(start + DAY, end + 1, DAY)]

    archive = mrms.Archive(args.mrms)
    recent = []
    extra = []
    missing_hours = []
    for hour_end in range(start + HOUR, end + 1, HOUR):
        entry = archive.get(hour_end, download=False)
        if entry is None and args.download:
            entry = archive.get(hour_end)
            time.sleep(1.0)
        mm = None
        if entry is not None:
            result = mrms.decode(entry.read(), hour_end, [area])[area["site"]]
            if result.selected_cells and result.valid_cells / result.selected_cells >= args.min_cell_coverage:
                mm = result.millimetres
            extra.append({
                "url": entry.url, "sha256": entry.sha256, "collected_at": entry.collected_at,
                "modified_at": entry.modified_at, "available_at": entry.available_at,
                "valid_start": entry.valid_start, "valid_end": entry.valid_end, **asdict(result),
            })
        if mm is None:
            missing_hours.append(_iso(hour_end))
        recent.append(mm)
    if missing_hours:
        raise ValueError(f"missing comparable MRMS inputs for {len(missing_hours)} hours: {', '.join(missing_hours[:5])}")

    gage_data = args.usgs.read_bytes()
    UsgsAdapter(store, ArchivedGauge(gage_data, site, parameter)).fetch_values(site, parameter, f"{_iso(start - DAY)}/{_iso(end)}")
    observed = _hourly_gauge(store, site, parameter, start - DAY, end)
    pre_event = [v for t, v in observed.items() if t < start]
    if len(pre_event) < 18:
        raise ValueError("fewer than 18 usable hours for the antecedent gauge base")
    forcings = forcing_variants(spin, stage_event, recent)
    retention = runoff.retention_mm(catchment["cn"]["average"])
    flows = {name: runoff.flow_m3s(runoff.storm_runoff(values, lambda _: retention),
                                   catchment["area_km2"], catchment["lag_h"])[len(spin):]
             for name, values in forcings.items()}
    return {
        "comparison": "retrospective precipitation forcing ablation for the curve-number fallback",
        "catchment": args.catchment, "usgs_site": site, "start": start, "end": end, "spin_start": spin_start,
        "curve_number": catchment["cn"]["average"], "lag_h": catchment["lag_h"], "area_km2": catchment["area_km2"],
        "min_cell_coverage": args.min_cell_coverage, "antecedent_gauge_hours": len(pre_event),
        "event_rain_mm": {name: sum(values[len(spin):]) for name, values in forcings.items()},
        "stage_iv": stage_files, "mrms": extra, "usgs_archive_sha256": hashlib.sha256(gage_data).hexdigest(),
        "scores": paired_scores(start, (end - start) // HOUR, observed, flows, base=median(pre_event)),
    }


def _coverage_ratio(qualifier: str) -> float:
    valid, selected = qualifier.removeprefix("valid_cells=").split("/")
    return int(valid) / int(selected)


def _iso(t: int) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _stamp(value: str) -> int:
    date = datetime.fromisoformat(value)
    if date.tzinfo is None:
        raise argparse.ArgumentTypeError("timestamp needs an explicit UTC offset or Z")
    return int(date.timestamp())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", type=Path, required=True)
    parser.add_argument("--catchment", required=True)
    parser.add_argument("--start", type=_stamp, required=True)
    parser.add_argument("--end", type=_stamp, required=True)
    parser.add_argument("--stage-iv", type=Path, required=True, help="directory of archived NOAA Stage IV daily .nc files")
    parser.add_argument("--mrms", type=Path, required=True, help="directory for the MRMS archive cache")
    parser.add_argument("--usgs", type=Path, required=True, help="one archived USGS continuous JSON response")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--min-cell-coverage", type=float, default=0.8)
    parser.add_argument("--download", action="store_true", help="fetch uncached MRMS hours from the public archive")
    args = parser.parse_args()
    try:
        result = _comparison(args)
    except (http.PartialFetch, OSError, ValueError) as error:
        parser.error(str(error))
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
