"""NOAA MRMS Multi-Sensor QPE Pass 2, hourly CONUS precipitation in mm.

The Iowa Environmental Mesonet retains the operational GRIB2 files. NOAA's
MRMS product table defines this parameter as the hour ending at the
timestamp in the file, with nominal availability 60 minutes later. The
GRIB2 file itself uses an instantaneous template for the accumulation.

This adapter is for explicit collection and evaluation. Decoding requires
the optional ecCodes Python bindings and uses the product's native grid.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from fdmr_geo import M_PER_DEG

from . import areas as area_geometry
from . import http

PRODUCT = "MultiSensor_QPE_01H_Pass2"
PARAMETER = (209, 6, 37)
HOUR = 3600
NOMINAL_LATENCY = HOUR
NO_COVERAGE = -3.0
ARCHIVE_URL = "https://mtarchive.geol.iastate.edu"


def _write(path: Path, data: bytes) -> None:
    output = NamedTemporaryFile(dir=path.parent, delete=False)
    scratch = Path(output.name)
    try:
        with output:
            output.write(data)
        scratch.replace(path)
    finally:
        scratch.unlink(missing_ok=True)


@dataclass(frozen=True)
class Record:
    directory: Path
    url: str
    valid_end: int
    sha256: str
    collected_at: int
    modified_at: int | None

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[a-f0-9]{64}", self.sha256):
            raise ValueError("invalid MRMS archive digest")

    @property
    def valid_start(self) -> int:
        return self.valid_end - HOUR

    @property
    def available_at(self) -> int:
        """Conservative cutoff from nominal latency and archive evidence."""
        observed = self.modified_at if self.modified_at is not None else self.collected_at
        return max(self.valid_end + NOMINAL_LATENCY, observed)

    def read(self) -> bytes:
        data = (self.directory / f"{self.sha256}.grib2.gz").read_bytes()
        if hashlib.sha256(data).hexdigest() != self.sha256:
            raise ValueError(f"MRMS archive digest mismatch for {self.url}")
        return data


class Archive:
    def __init__(self, directory: Path, get=http.request, clock=time.time) -> None:
        self.directory = Path(directory)
        self.get_file = get
        self.clock = clock

    def get(self, end: int, as_of: int | None = None, *, download: bool = True) -> Record | None:
        """An archived hour, or None when absent or newer than the cutoff."""
        if end % HOUR:
            raise ValueError("MRMS valid end must be a whole UTC hour")
        if as_of is not None and end + NOMINAL_LATENCY > as_of:
            return None
        dt = datetime.fromtimestamp(end, timezone.utc)
        stamp = dt.strftime("%Y%m%d-%H%M%S")
        manifest = self.directory / f"{stamp}.json"
        url = f"{ARCHIVE_URL}/{dt:%Y/%m/%d}/mrms/ncep/{PRODUCT}/{PRODUCT}_00.00_{stamp}.grib2.gz"
        if manifest.exists():
            record = Record(self.directory, **json.loads(manifest.read_text(encoding="utf-8")))
            if record.valid_end != end or record.url != url:
                raise ValueError(f"MRMS archive timestamp or URL does not match {stamp}")
        elif download:
            headers: dict[str, str] = {}
            try:
                data = self.get_file(url, reply_headers=headers)
            except OSError as error:
                if http.not_posted(error):
                    return None
                raise
            modified = headers.get("last-modified")
            try:
                modified_at = int(parsedate_to_datetime(modified).timestamp()) if modified else None
            except (ValueError, OverflowError):
                modified_at = None
            metadata = {"url": url, "valid_end": end, "sha256": hashlib.sha256(data).hexdigest(),
                        "collected_at": int(self.clock()), "modified_at": modified_at}
            self.directory.mkdir(parents=True, exist_ok=True)
            record = Record(self.directory, **metadata)
            _write(self.directory / f"{record.sha256}.grib2.gz", data)
            _write(manifest, json.dumps(metadata).encode())
        else:
            return None
        return record if as_of is None or record.available_at <= as_of else None


@dataclass(frozen=True)
class Grid:
    columns: int
    rows: int
    west: float
    north: float
    dx: float
    dy: float

    def area_indices(self, area: dict) -> np.ndarray:
        """The row-major indices of the cells selected by an FDMR area."""
        pad = 0.0
        if "box" not in area:
            max_lat = max(abs(lat) for _, lat in area["points"])
            pad = area["radius_m"] / (M_PER_DEG * math.cos(math.radians(max_lat))) + max(self.dx, self.dy)
        west, south, east, north = area_geometry.extent([area], margin=pad)
        x = self.west + np.arange(self.columns) * self.dx
        y = self.north - np.arange(self.rows) * self.dy
        cols = np.flatnonzero((x >= west) & (x <= east))
        rows = np.flatnonzero((y >= south) & (y <= north))
        if not len(cols) or not len(rows):
            return np.array([], dtype=int)
        ix, iy = np.meshgrid(cols, rows)
        selected = area_geometry.members(y[iy], x[ix], area)
        return iy[selected] * self.columns + ix[selected]


@dataclass(frozen=True)
class AreaRain:
    millimetres: float | None
    valid_cells: int
    selected_cells: int
    no_coverage_cells: int


def area_rain(grid: Grid, areas: list[dict], sample: Callable[[np.ndarray], np.ndarray]) -> dict[str, AreaRain]:
    """Area-weighted mean of valid cells and native spatial coverage counts."""
    if not areas:
        return {}
    indices = {area["site"]: grid.area_indices(area) for area in areas}
    distinct = np.unique(np.concatenate(list(indices.values())))
    values = np.asarray(sample(distinct)) if distinct.size else np.array([])
    result = {}
    for site, cells in indices.items():
        raw = values[np.searchsorted(distinct, cells)]
        valid = (raw >= 0.0) & np.isfinite(raw)
        weights = np.cos(np.radians(grid.north - (cells[valid] // grid.columns) * grid.dy))
        mm = float(np.average(raw[valid], weights=weights)) if valid.any() else None
        result[site] = AreaRain(mm, int(valid.sum()), int(cells.size), int((raw == NO_COVERAGE).sum()))
    return result


def decode(data: bytes, end: int, areas: list[dict]) -> dict[str, AreaRain]:
    """Decode the archived Pass 2 hour and extract the requested area means."""
    try:
        import eccodes as ec
    except ImportError as error:
        raise RuntimeError("MRMS validation requires the optional eccodes package") from error

    handle = ec.codes_new_from_message(gzip.decompress(data))
    try:
        def get(key):
            return ec.codes_get(handle, key)

        if tuple(get(k) for k in ("discipline", "parameterCategory", "parameterNumber")) != PARAMETER:
            raise ValueError("expected NOAA MRMS Multi-Sensor QPE Pass 2")
        label = datetime.strptime(f"{get('validityDate')}{get('validityTime'):04d}", "%Y%m%d%H%M")
        if int(label.replace(tzinfo=timezone.utc).timestamp()) != end:
            raise ValueError("MRMS GRIB timestamp does not match the requested hour")
        flags = ("iScansNegatively", "jScansPositively", "jPointsAreConsecutive", "alternativeRowScanning")
        if get("gridType") != "regular_ll" or any(get(flag) for flag in flags):
            raise ValueError("expected the regular CONUS MRMS latitude-longitude grid")
        west = (get("longitudeOfFirstGridPointInDegrees") + 180.0) % 360.0 - 180.0
        grid = Grid(get("Ni"), get("Nj"), west, get("latitudeOfFirstGridPointInDegrees"),
                    get("iDirectionIncrementInDegrees"), get("jDirectionIncrementInDegrees"))
        ec.codes_set(handle, "missingValue", -9999.0)
        return area_rain(grid, areas, lambda ix: ec.codes_get_double_elements(handle, "values", ix.tolist()))
    finally:
        ec.codes_release(handle)
