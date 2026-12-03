"""CNRFC hourly HEFS forecast archives, with issue and historical trace identity."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import tempfile
import time
import zipfile
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from email.utils import parsedate_to_datetime
from pathlib import Path

from . import cnrfc, http
from .units import KCFS, iso_utc

SOURCE = "cnrfc-hefs"
INDEX = f"{cnrfc.BASE}/ensembleHourlyProductCSV.php"
# CNRFC documents this order on the hourly archive index. The CSV itself
# includes the repeated station and parameter codes but no separate year row.
MEMBERS = tuple(range(1980, 2024))
HOUR = 3600


@dataclass(frozen=True)
class Forecast:
    issue: int
    group: str
    members: tuple[int, ...]
    targets: tuple[int, ...]
    flows: dict[str, tuple[tuple[float | None, ...], ...]]


@dataclass(frozen=True)
class Receipt:
    issue: str
    group: str
    url: str
    sha256: str
    received_at: int
    source_modified_at: int | None
    etag: str | None


@dataclass(frozen=True)
class ArchivedForecast:
    forecast: Forecast
    receipt: Receipt
    directory: Path


def _name(group: str, issue: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_]+", group) or not re.fullmatch(r"[0-9]{10}", issue):
        raise ValueError("invalid CNRFC HEFS group or issue")
    return f"{issue}_{group}_hefs_csv_hourly"


def _flow(value: str) -> float | None:
    value = value.strip()
    if value.upper() in {"", "NA", "N/A", "M"}:
        return None
    number = float(value)
    return number * KCFS if math.isfinite(number) and number not in {-999, -9999} else None


def parse(data: bytes, group: str, issue: str, points: Iterable[str]) -> Forecast:
    """Parse hourly QINE in m³/s, keeping every original trace position."""
    name = f"{_name(group, issue)}.csv"
    nominal = cnrfc.issue_time(issue)
    wanted = set(points)
    if not wanted:
        raise ValueError("at least one HEFS forecast point is required")
    targets: list[int] = []
    values = {p: [] for p in sorted(wanted)}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.namelist().count(name) != 1:
            raise ValueError(f"CNRFC HEFS archive identity does not match {name}")
        with z.open(name) as member, io.TextIOWrapper(member, encoding="utf-8-sig", newline="") as lines:
            rows = csv.reader(lines)
            sites, types = next(rows, []), next(rows, [])
            if not sites or sites[0] != "GMT" or len(sites) != len(types):
                raise ValueError(f"invalid CNRFC HEFS headers in {name}")
            columns = defaultdict(list)
            for i, (p, kind) in enumerate(zip(sites, types)):
                if p in wanted and kind == "QINE":
                    columns[p].append(i)
            for p in wanted:
                if not columns[p]:
                    raise ValueError(f"{p} has no QINE traces in {name}")
                if len(columns[p]) != len(MEMBERS):
                    raise ValueError(f"{p} must have {len(MEMBERS)} CNRFC HEFS traces in {name}")
            for row in rows:
                if not row:
                    continue
                if len(row) != len(sites):
                    raise ValueError(f"wrong CNRFC HEFS field count at {row[0]} in {name}")
                target = iso_utc(row[0])
                if (target - nominal) % HOUR or (targets and target <= targets[-1]) or target < nominal:
                    raise ValueError(f"invalid hourly HEFS time {row[0]} in {name}")
                targets.append(target)
                for p in values:
                    values[p].append(tuple(_flow(row[i]) for i in columns[p]))
    if not targets or targets[0] != nominal:
        raise ValueError(f"{name} does not contain its nominal issue hour")
    return Forecast(nominal, group, MEMBERS, tuple(targets), {p: tuple(v) for p, v in values.items()})


def load(directory: Path, points: Iterable[str]) -> ArchivedForecast:
    """Read one immutable archive revision selected by its digest directory."""
    directory = Path(directory)
    receipt = Receipt(**json.loads((directory / "receipt.json").read_text(encoding="utf-8")))
    data = (directory / "source.zip").read_bytes()
    if hashlib.sha256(data).hexdigest() != receipt.sha256 or directory.name != receipt.sha256:
        raise ValueError(f"CNRFC HEFS archive digest mismatch in {directory}")
    return ArchivedForecast(parse(data, receipt.group, receipt.issue, points), receipt, directory)


def _source_modified(headers: dict[str, str]) -> int | None:
    if "last-modified" in headers:
        try:
            parsed = parsedate_to_datetime(headers["last-modified"])
            if parsed.tzinfo is not None:
                return int(parsed.timestamp())
        except (TypeError, ValueError, OverflowError):
            pass
    return None


def fetch(archive: Path, group: str, issue: str, points: Iterable[str],
          *, get=http.request, clock=time.time) -> ArchivedForecast:
    """Keep the delivered ZIP and first local receipt for each SHA-256 revision."""
    name = _name(group, issue)
    url = f"{cnrfc.BASE}/csv/{name}.zip"
    headers: dict[str, str] = {}
    data = get(url, reply_headers=headers)
    received = int(clock())
    digest = hashlib.sha256(data).hexdigest()
    parent = Path(archive) / group / issue
    destination = parent / digest
    if destination.is_dir():
        return load(destination, points)
    points = tuple(points)
    forecast = parse(data, group, issue, points)
    receipt = Receipt(issue, group, url, digest, received, _source_modified(headers), headers.get("etag"))
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as name:
        stage = Path(name) / "revision"
        stage.mkdir()
        (stage / "source.zip").write_bytes(data)
        (stage / "receipt.json").write_text(json.dumps(asdict(receipt), indent=2), encoding="utf-8")
        try:
            stage.rename(destination)
        except OSError:
            if not destination.is_dir():
                raise
            return load(destination, points)
    return ArchivedForecast(forecast, receipt, destination)
