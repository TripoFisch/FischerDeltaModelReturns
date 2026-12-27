"""NWRFC discharge from NWPS stage/flow issues, opt-in research only (#219).

Capture both station identity and one whole forecast. Replays and live reads
use the same issue selection by receipt time, never the latest gauge table.
No region enables this adapter until a forecast validation passes.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import time

from . import http, nwps
from .units import KCFS

SOURCE = "nwrfc"
FORECAST_WHO = "Northwest River Forecast Center {point} via NWPS"
DAY = 86400
STEP = 21600


@dataclass(frozen=True)
class Issue:
    issued: int
    generated: int
    captured: int
    points: tuple[tuple[int, float], ...]


def _utc(stamp: str) -> int:
    if not isinstance(stamp, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", stamp):
        raise ValueError("An explicit UTC timestamp is required")
    return int(datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())


def _point(point: str) -> str:
    if not isinstance(point, str) or not re.fullmatch(r"[A-Z0-9]{5}", point):
        raise ValueError("Invalid NWS location identifier")
    return point


def parse(point: str, site: str, record: dict) -> Issue:
    """Require a single coherent six-hourly discharge issue for this USGS site."""
    meta, fc, received = record["metadata"], record["forecast"], record["captured"]
    if (meta["lid"] != _point(point) or not site or meta["usgsId"] != site
            or meta["rfc"]["abbreviation"] != "NWRFC" or fc["wfo"] != meta["wfo"]["abbreviation"]):
        raise ValueError("Different gauge or forecast office")
    if fc["secondaryName"] != "Flow" or fc["secondaryUnits"] != "kcfs" or not fc["data"]:
        raise ValueError("No forecast flow in kcfs")
    issued = _utc(fc["issuedTime"])
    generated = _utc(fc["data"][0]["generatedTime"])
    if type(received) is not int or not 0 < issued <= generated <= received < issued + DAY:
        raise ValueError("Inconsistent issue, generation or receipt time")
    points = []
    for row in fc["data"]:
        t, flow = _utc(row["validTime"]), row["secondary"]
        if _utc(row["generatedTime"]) != generated or t <= issued or t % STEP:
            raise ValueError("Mixed generation or invalid target")
        if points and t - points[-1][0] != STEP:
            raise ValueError("Duplicate, missing or out-of-order target")
        if type(flow) not in (float, int) or flow < 0 or not math.isfinite(flow * KCFS):
            raise ValueError("Missing or invalid discharge")
        points.append((t, flow * KCFS))
    if len(points) < 2 or points[-1][0] <= received:
        raise ValueError("No usable forecast span ahead")
    return Issue(issued, generated, received, tuple(points))


def archive(folder: Path, point: str, site: str, record: dict) -> Issue:
    """Append a validated capture. Keep revisions and their original arrival times."""
    issue = parse(point, site, record)
    body = json.dumps(record, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()
    directory = Path(folder) / "nwrfc-issues" / point
    directory.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(body).hexdigest()
    path = directory / f"{issue.captured}-{digest}.json"
    try:
        with path.open("xb") as out:
            out.write(body)
    except FileExistsError:
        if path.read_bytes() != body:
            raise
    return issue


def capture(folder: Path, point: str, site: str, get=http.get_json) -> Issue:
    """Record receipt only after the complete forecast response arrived."""
    url = nwps.gauge_url(_point(point))
    metadata = get(url)
    forecast = get(url + "/stageflow/forecast")
    return archive(folder, point, site, dict(metadata=metadata, forecast=forecast, captured=math.ceil(time.time())))


def latest(folder: Path, point: str, site: str, now: int) -> Issue | None:
    """Find the latest eligible, intact issue. Never splice overlapping curves."""
    best = None
    for path in (Path(folder) / "nwrfc-issues" / _point(point)).glob("*.json"):
        try:
            stamp, digest = path.stem.split("-", 1)
            if not now - DAY <= int(stamp) <= now:
                continue
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                continue
            issue = parse(point, site, json.loads(raw))
            if issue.captured != int(stamp) or issue.issued < now - DAY or issue.points[-1][0] <= now:
                continue
        except (ValueError, OSError, TypeError, KeyError, IndexError, OverflowError):
            continue
        if best is None or (issue.issued, issue.generated, issue.captured) > (best.issued, best.generated, best.captured):
            best = issue
    return best


def river_forecast(store, spec: dict, site: str, now: int, end: int, hindcast: bool) -> list[tuple[int, float]] | None:
    """Feed the runner only verified forecast points bracketing the requested grid."""
    if store.folder is None:
        return None
    issue = latest(store.folder, spec["point"], site, now)
    if not issue:
        return None
    return [(t, v) for t, v in issue.points if now - STEP <= t <= end + STEP] or None
