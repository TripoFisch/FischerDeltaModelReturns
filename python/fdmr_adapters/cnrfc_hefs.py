"""CNRFC hourly HEFS archives with issue and native column identity."""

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
# These are versioned evidence snapshots, not a year-to-column lookup. The
# source CSV has no year row, and CNRFC's two documents conflict for WY2027.
IDENTITY_EVIDENCE = (
    {"url": INDEX, "retrieved_at": "2026-12-03", "version": "hourly index snapshot",
     "sha256": "dc0aefb23266fffb13a1156fef1a11d2241d8cf9ee908d987d42c308131c2574",
     "claim": "44 columns labelled 1980 through 2023"},
    {"url": f"{cnrfc.BASE}/documentation/hefsAtCnrfc.pdf", "retrieved_at": "2026-12-03",
     "version": "October 2026; HTTP Last-Modified 2026-10-13T19:50:18Z; PDF pages 7 and 17",
     "sha256": "f74559e616e1342ed3e3d9a17bdd4930dbeef424293e796b2e3f1cc6a7901824",
     "claim": "WY2027 has 44 members, 1982 through 2025, after removing 1980 and 1981"},
)
HOUR = 3600


@dataclass(frozen=True)
class Forecast:
    issue: int
    group: str
    members: tuple[int, ...]
    targets: tuple[int, ...]
    flows: dict[str, tuple[tuple[float | None, ...], ...]]

    @property
    def member_identity(self) -> dict:
        stamp = time.gmtime(self.issue)
        water_year = stamp.tm_year + (stamp.tm_mon >= 10)
        return {
            "version": [2, 0], "kind": "source-column-position", "index_base": 0,
            "count": len(self.members), "order": "native QINE column order within each point",
            "historical_years": None, "archive_water_year": water_year,
            "historical_year_status": "unresolved_source_conflict" if water_year == 2027 else "not_encoded_in_csv",
            "conflict_evidence_water_year": 2027,
            "evidence": [dict(e) for e in IDENTITY_EVIDENCE],
            "legacy_interpretation": "Version 1 called these positions 1980 onward; values and order are unchanged.",
        }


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
                if kind == "QINE":
                    columns[p].append(i)
            for p in wanted:
                if not columns[p]:
                    raise ValueError(f"{p} has no QINE traces in {name}")
            counts = {len(c) for c in columns.values()}
            if len(counts) != 1:
                raise ValueError(f"inconsistent QINE member roster counts in {name}")
            members = tuple(range(counts.pop()))
            for row in rows:
                if not row:
                    continue
                if len(row) != len(sites):
                    raise ValueError(f"wrong CNRFC HEFS field count at {row[0]} in {name}")
                target = iso_utc(row[0])
                if (target - nominal) % HOUR or (targets and target <= targets[-1]) or target < nominal:
                    raise ValueError(f"invalid hourly HEFS time {row[0]} in {name}")
                targets.append(target)
                for p, point_values in values.items():
                    point_values.append(tuple(_flow(row[i]) for i in columns[p]))
    if not targets or targets[0] != nominal:
        raise ValueError(f"{name} does not contain its nominal issue hour")
    return Forecast(nominal, group, members, tuple(targets), {p: tuple(v) for p, v in values.items()})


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
