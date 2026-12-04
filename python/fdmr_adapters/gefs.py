"""NOAA GEFS 0.5-degree precipitation, archived as coherent forecast issues.

The public NOAA S3 GRIB indexes allow fetching only APCP (about 100 kB per
member/6-hour interval). We retain control + 30 perturbed members through
384 hours. APCP is total precipitation in liquid-water-equivalent mm,
including snow: using it as immediate liquid rain is a separate assumption.

No missing interval/member becomes zero. A cycle is eligible operationally
only after this archive has actually captured the complete ensemble. Source
Last-Modified is provenance, not evidence that we held a past forecast then.
Hourly allocation preserves interval depth but assumes uniform within-interval
intensity; it adds no forecast information about hourly storm timing.

Product: https://www.nco.ncep.noaa.gov/pmb/products/gens/
Public archive: https://registry.opendata.aws/noaa-gefs/
"""

from __future__ import annotations

import hashlib
import io
import json
import math
import re
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from . import areas as area_geometry
from . import http

HOUR = 3600
MEMBERS = ("c00", *(f"p{i:02d}" for i in range(1, 31)))
BASE_URL = "https://noaa-gefs-pds.s3.amazonaws.com"
SCHEMA = 1
MAX_MESSAGE_BYTES = 2_000_000
MAX_INDEX_BYTES = 256_000


@contextmanager
def _collection_lock(path: Path):
    """An OS lock releases even if a timed-out collector is terminated."""
    with path.open("a+b") as lock:
        if lock.tell() == 0:
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        try:
            if __import__("os").name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise RuntimeError(f"GEFS collection already running (lock: {path})") from error
        yield


def _json(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = NamedTemporaryFile(dir=path.parent, delete=False)
    scratch = Path(temp.name)
    try:
        with temp:
            temp.write(data)
        scratch.replace(path)
    finally:
        scratch.unlink(missing_ok=True)


def _areas(areas: list[dict]) -> list[dict]:
    if not isinstance(areas, list) or any(not isinstance(a, dict) for a in areas):
        raise ValueError("GEFS areas must be a list of objects")
    result = json.loads(_json(areas))
    sites = [a["site"] for a in result]
    if not sites or any(not isinstance(site, str) or not site for site in sites) or len(set(sites)) != len(sites):
        raise ValueError("GEFS areas need distinct site identifiers")
    # Do not invent a nearest-cell fallback; the caller must request it.
    for area in result:
        if "box" in area:
            west, south, east, north = area["box"]
            if not (-180 <= west <= east <= 180 and -90 <= south <= north <= 90):
                raise ValueError("GEFS area box must use ordered -180..180 longitudes")
        elif not area.get("points") or area.get("radius_m", -1) < 0:
            raise ValueError("GEFS point areas need points and a nonnegative radius")
    return result


def _stamp(issue: int) -> str:
    if issue % (6 * HOUR):
        raise ValueError("GEFS issue must be a 00/06/12/18 UTC cycle")
    return datetime.fromtimestamp(issue, timezone.utc).strftime("%Y%m%d%H")


def areas_fingerprint(areas: list[dict], members=MEMBERS) -> str:
    """Stable archive directory key for ordered areas and ensemble members."""
    return _sha(_json({"areas": _areas(areas), "members": list(members)}))


def source_url(issue: int, member: str, lead: int) -> str:
    stamp = _stamp(issue)
    if member not in MEMBERS or not 0 < lead <= 384 or lead % 3:
        raise ValueError("invalid GEFS member or forecast lead")
    return (f"{BASE_URL}/gefs.{stamp[:8]}/{stamp[8:]}/atmos/pgrb2ap5/"
            f"ge{member}.t{stamp[8:]}z.pgrb2a.0p50.f{lead:03d}")


def apcp_range(index: bytes) -> tuple[int, int, str]:
    """Return exclusive byte range of the one surface accumulation record."""
    if len(index) > MAX_INDEX_BYTES:
        raise ValueError("GEFS index exceeds size limit")
    rows = [line.split(":") for line in index.decode("ascii").splitlines() if line]
    if not rows or any(len(row) < 6 for row in rows):
        raise ValueError("malformed GEFS index")
    offsets = [int(row[1]) for row in rows]
    if offsets[0] < 0 or any(b <= a for a, b in zip(offsets, offsets[1:])):
        raise ValueError("GEFS index offsets are not increasing")
    selected = [i for i, row in enumerate(rows) if row[3:5] == ["APCP", "surface"]]
    if len(selected) != 1 or selected[0] + 1 == len(rows):
        raise ValueError("GEFS index must bound exactly one APCP surface record")
    ix = selected[0]
    start, end = offsets[ix:ix + 2]
    if not 16 <= end - start <= MAX_MESSAGE_BYTES:
        raise ValueError("GEFS APCP record size outside bounds")
    return start, end, ":".join(rows[ix])


def _grib_frame(data: bytes) -> None:
    if (len(data) < 20 or data[:4] != b"GRIB" or data[7] != 2
            or int.from_bytes(data[8:16], "big") != len(data) or data[-4:] != b"7777"):
        raise ValueError("invalid or concatenated GEFS GRIB2 message")


def step_seconds(value: float, unit: int) -> int:
    """GRIB code table 4.4 fixed-duration units (months/years rejected)."""
    scales = {0: 60, 1: HOUR, 2: 24 * HOUR, 10: 3 * HOUR, 11: 6 * HOUR, 12: 12 * HOUR, 13: 1}
    if unit not in scales:
        raise ValueError(f"unsupported GEFS time unit {unit}")
    seconds = float(value) * scales[unit]
    if not math.isfinite(seconds) or seconds < 0 or not seconds.is_integer():
        raise ValueError("invalid GEFS accumulation step")
    return int(seconds)


@dataclass(frozen=True)
class Sample:
    start: int  # seconds since issue
    end: int
    values: np.ndarray  # selected native cells, before spatial averaging
    weights: np.ndarray  # latitude area weights for those cells
    selections: dict[str, np.ndarray]  # site -> positions in values
    grid_sha256: str


@lru_cache(maxsize=8)
def _selection(geometry: tuple, area_bytes: bytes):
    """Reuse fixed spatial selection across thousands of forecast messages."""
    nx, ny, west, north, dx, dy = geometry
    lon = ((west + np.arange(nx) * dx + 180) % 360) - 180
    lat = north - np.arange(ny) * dy
    xx, yy = np.meshgrid(lon, lat)
    selected = {a["site"]: np.flatnonzero(area_geometry.members(yy, xx, a)) for a in json.loads(area_bytes)}
    indices = np.unique(np.concatenate(list(selected.values())))
    weights = np.cos(np.deg2rad(lat[indices // nx]))
    selections = {site: np.searchsorted(indices, cells) for site, cells in selected.items()}
    return indices, weights, selections, _sha(_json([geometry, indices.tolist()]))


def decode(data: bytes, issue: int, member: str, lead: int, areas: list[dict]) -> Sample:
    """Validate the actual GRIB metadata, then sparsely decode selected cells."""
    import eccodes as ec  # optional GRIB dependency; tested before any collection

    _grib_frame(data)
    handle = ec.codes_new_from_message(data)
    try:
        def get(key):
            return ec.codes_get(handle, key)

        if tuple(get(k) for k in ("discipline", "parameterCategory", "parameterNumber")) != (0, 1, 8):
            raise ValueError("expected GEFS APCP total precipitation")
        if get("typeOfLevel") != "surface" or get("stepType") != "accum":
            raise ValueError("expected GEFS surface accumulated precipitation")
        if get("units") not in ("kg m**-2", "kg m-2", "mm"):
            raise ValueError("unsupported GEFS precipitation units")
        stamp = datetime.strptime(f"{get('dataDate')}{int(get('dataTime')):04d}", "%Y%m%d%H%M")
        if int(stamp.replace(tzinfo=timezone.utc).timestamp()) != issue:
            raise ValueError("GEFS GRIB issue mismatch")
        if get("perturbationNumber") != int(member[1:]) or get("numberOfForecastsInEnsemble") != 30:
            raise ValueError("GEFS GRIB member/ensemble mismatch")
        start = step_seconds(get("startStep"), int(get("stepUnits")))
        end = step_seconds(get("endStep"), int(get("stepUnits")))
        valid = datetime.strptime(f"{get('validityDate')}{int(get('validityTime')):04d}", "%Y%m%d%H%M")
        if end != lead * HOUR or start >= end or int(valid.replace(tzinfo=timezone.utc).timestamp()) != issue + end:
            raise ValueError("GEFS GRIB accumulation validity mismatch")
        flags = ("iScansNegatively", "jScansPositively", "jPointsAreConsecutive", "alternativeRowScanning")
        if get("gridType") != "regular_ll" or any(get(k) for k in flags):
            raise ValueError("unsupported GEFS grid scanning")
        keys = ("Ni", "Nj", "longitudeOfFirstGridPointInDegrees", "latitudeOfFirstGridPointInDegrees",
                "iDirectionIncrementInDegrees", "jDirectionIncrementInDegrees")
        geometry = [get(k) for k in keys]
        nx, ny, west, north, dx, dy = geometry
        if (nx, ny, west, north, dx, dy) != (720, 361, 0, 90, 0.5, 0.5):
            raise ValueError("expected GEFS global 0.5-degree grid")
        indices, weights, selections, grid_hash = _selection(tuple(geometry), _json(areas))
        ec.codes_set(handle, "missingValue", -9999.0)
        values = np.asarray(ec.codes_get_double_elements(handle, "values", indices.tolist())) if indices.size else np.array([])
        values = np.where(np.isfinite(values) & (values >= 0), values, np.nan)
        return Sample(start, end, values, weights, selections, grid_hash)
    finally:
        ec.codes_release(handle)


def intervals(samples: list[Sample]) -> tuple[np.ndarray, np.ndarray, np.ndarray, dict]:
    """Deaccumulate per native cell before area averaging; never bridge a gap.

    Repeated accumulation starts are cumulative totals. A reset must begin at
    the preceding end. A decrease in a cumulative cell rejects the sequence:
    treating such a decrease as a reset would fabricate water.
    """
    if not samples:
        raise ValueError("no GEFS precipitation samples")
    ordered = sorted(samples, key=lambda item: item.end)
    first = ordered[0]
    sites = list(first.selections)
    starts, ends, depths, valid_counts = [], [], [], []
    previous = None
    for item in ordered:
        if (item.grid_sha256 != first.grid_sha256 or list(item.selections) != sites
                or item.values.shape != first.values.shape):
            raise ValueError("GEFS grid or selection changed within a member")
        start = item.start
        values = item.values.copy()
        if item.end <= item.start:
            raise ValueError("nonpositive GEFS accumulation interval")
        if previous is None:
            if start != 0:
                raise ValueError("GEFS member lacks its initial precipitation interval")
        else:
            if item.end <= previous.end:
                raise ValueError("duplicate GEFS accumulation end")
            if item.start == previous.start:
                start = previous.end
                values = item.values - previous.values
                if np.any(values[np.isfinite(values)] < 0):
                    raise ValueError("GEFS cumulative precipitation decreased")
            elif item.start != previous.end:
                raise ValueError("GEFS accumulation gap or ambiguous overlap")
        row, counts = [], []
        for site in sites:
            ix = item.selections[site]
            valid = np.isfinite(values[ix]) & (values[ix] >= 0)
            counts.append(int(valid.sum()))
            # Partial spatial coverage is recorded, not silently renormalized.
            row.append(float(np.average(values[ix], weights=item.weights[ix])) if len(ix) and valid.all() else np.nan)
        starts.append(start)
        ends.append(item.end)
        depths.append(row)
        valid_counts.append(counts)
        previous = item
    coverage = {"selected_cells": {site: len(first.selections[site]) for site in sites},
                "valid_cells": valid_counts, "grid_sha256": first.grid_sha256}
    return np.array(starts), np.array(ends), np.array(depths), coverage


@dataclass(frozen=True)
class Cycle:
    directory: Path
    manifest: dict
    interval_start: np.ndarray
    interval_end: np.ndarray
    precipitation_mm: np.ndarray
    selection_errors: tuple[dict, ...] = ()

    @property
    def issue(self) -> int:
        return self.manifest["issue"]

    @property
    def members(self) -> tuple[str, ...]:
        return tuple(self.manifest["members"])

    @property
    def areas(self) -> list[dict]:
        return self.manifest["areas"]

    @property
    def complete(self) -> bool:
        return self.manifest["status"] == "complete"

    @property
    def complete_at(self) -> int | None:
        return self.manifest["complete_at"]

    def eligible(self, as_of: int, required_end: int, max_issue_age_s: int = 48 * HOUR) -> bool:
        available = max(self.complete_at or 0, self.manifest.get("imported_at", self.complete_at) or 0)
        return bool(self.complete and self.members == MEMBERS and self.manifest["horizon_hours"] == 384
                    and self.complete_at is not None and self.issue <= self.complete_at <= available <= as_of
                    and 0 <= as_of - self.issue <= max_issue_age_s
                    and self.interval_start[0] <= as_of and self.interval_end[-1] >= required_end)

    def hourly(self, area_site: str, start: int, hours: int) -> np.ndarray:
        """Uniform within-interval hourly depths; missing support stays NaN."""
        if not isinstance(hours, int) or hours < 0:
            raise ValueError("GEFS hourly length must be a nonnegative integer")
        site = [area["site"] for area in self.areas].index(area_site)
        target = start + np.arange(hours) * HOUR
        result = np.zeros((len(self.members), hours))
        support = np.zeros((len(self.members), hours))
        for ix, (a, b) in enumerate(zip(self.interval_start, self.interval_end)):
            overlap = np.maximum(0, np.minimum(target + HOUR, b) - np.maximum(target, a))
            depths = self.precipitation_mm[:, ix, site]
            valid = np.isfinite(depths)
            result += np.where(valid, depths, 0)[:, None] * overlap / (b - a)
            support += valid[:, None] * overlap
        result[support != HOUR] = np.nan
        return result


def load_cycle(directory: Path) -> Cycle:
    """Read a compact consumer archive; raw GRIBs need not be on this host."""
    directory = Path(directory)
    manifest = json.loads((directory / "manifest.json").read_bytes())
    if not isinstance(manifest, dict):
        raise ValueError("GEFS manifest must be an object")
    issue, members, areas, horizon = (manifest[key] for key in ("issue", "members", "areas", "horizon_hours"))
    if (not isinstance(issue, int) or isinstance(issue, bool) or not isinstance(horizon, int)
            or isinstance(horizon, bool) or not isinstance(members, list)
            or any(not isinstance(member, str) for member in members)):
        raise ValueError("invalid GEFS manifest field types")
    _stamp(issue)
    try:
        _areas(areas)
    except (TypeError, IndexError) as error:
        raise ValueError("invalid GEFS area definitions") from error
    if (manifest["schema"] != SCHEMA or not members or len(set(members)) != len(members)
            or any(m not in MEMBERS for m in members) or horizon <= 0 or horizon > 384 or horizon % 6):
        raise ValueError("invalid GEFS manifest identity")
    for key in ("first_seen_at", "collected_at", "complete_at", "imported_at"):
        value = manifest.get(key)
        if value is not None and (not isinstance(value, int) or isinstance(value, bool) or value < issue):
            raise ValueError(f"invalid GEFS {key}")
    data = (directory / "precipitation.npz").read_bytes()
    if _sha(data) != manifest["arrays_sha256"]:
        raise ValueError("GEFS precipitation archive hash mismatch")
    expected_size = 4096 + len(members) * (horizon // 6) * len(areas) * 8
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        entries = package.infolist()
        if (sorted(item.filename for item in entries) != ["interval_end.npy", "interval_start.npy", "precipitation_mm.npy"]
                or any(item.file_size > expected_size for item in entries)):
            raise ValueError("GEFS array package exceeds expected structure/size")
    with np.load(io.BytesIO(data), allow_pickle=False) as arrays:
        starts, ends, depths = arrays["interval_start"], arrays["interval_end"], arrays["precipitation_mm"]
    expected = issue + np.arange(6, horizon + 1, 6) * HOUR
    if (starts.dtype.kind not in "iu" or ends.dtype.kind not in "iu" or depths.dtype.kind != "f"
            or not np.array_equal(ends, expected) or not np.array_equal(starts, expected - 6 * HOUR)
            or depths.shape != (len(members), len(expected), len(areas))
            or np.any(np.isinf(depths)) or np.any(depths[np.isfinite(depths)] < 0)
            or manifest["status"] not in ("complete", "incomplete")
            or (manifest["status"] == "complete" and (not np.isfinite(depths).all() or manifest["complete_at"] is None))):
        raise ValueError("invalid GEFS cycle coverage or depths")
    return Cycle(directory, manifest, starts, ends, depths)


class _Budget:
    def __init__(self, get, max_requests: int, max_bytes: int):
        self.get, self.max_requests, self.max_bytes = get, max_requests, max_bytes
        self.requests = self.bytes = 0
        self.lock = threading.Lock()

    def request(self, url, **kwargs):
        with self.lock:
            if self.requests >= self.max_requests or self.bytes >= self.max_bytes:
                raise RuntimeError("GEFS collection request/byte budget exhausted")
            self.requests += 1
        data = self.get(url, timeout=30, retries=1, backoff_s=1, max_wait_s=3, **kwargs)
        with self.lock:
            self.bytes += len(data)
            if self.bytes > self.max_bytes:
                raise RuntimeError("GEFS collection byte budget exceeded")
        return data


class Archive:
    def __init__(self, directory: Path, get=http.request, clock=time.time, decoder=decode):
        self.directory, self.get_file, self.clock, self.decoder = Path(directory), get, clock, decoder
        self._blob_lock = threading.Lock()
        self.read_errors: list[dict] = []

    def _directory(self, issue: int, areas: list[dict], horizon_hours: int, members=MEMBERS) -> Path:
        # Nonstandard member selections are useful for tests, never eligible.
        key = areas_fingerprint(areas, members)
        return self.directory / _stamp(issue) / f"{key}-h{horizon_hours}"

    def load(self, issue: int, areas: list[dict], horizon_hours: int = 384, members=MEMBERS) -> Cycle | None:
        directory = self._directory(issue, _areas(areas), horizon_hours, members)
        path = directory / "manifest.json"
        if not path.exists():
            return None
        cycle = load_cycle(directory)
        manifest = cycle.manifest
        if (manifest["schema"] != SCHEMA or manifest["issue"] != issue or manifest["areas"] != areas
                or manifest["members"] != list(members) or manifest["horizon_hours"] != horizon_hours):
            raise ValueError("GEFS cycle manifest identity mismatch")
        return cycle

    def latest(self, areas: list[dict], *, as_of: int, required_end: int, max_issue_age_s: int = 48 * HOUR) -> Cycle | None:
        """Latest *captured* eligible cycle; never downloads or mixes issues."""
        areas = _areas(areas)
        self.read_errors = []
        current = as_of // (6 * HOUR) * (6 * HOUR)
        for issue in range(current, as_of - max_issue_age_s - 1, -6 * HOUR):
            try:
                cycle = self.load(issue, areas)
            except (ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
                self.read_errors.append({"issue": issue, "directory": str(self._directory(issue, areas, 384)),
                                         "error": f"{type(error).__name__}: {error}", "observed_at": int(self.clock())})
                continue
            if cycle is not None and cycle.eligible(as_of, required_end, max_issue_age_s):
                return replace(cycle, selection_errors=tuple(self.read_errors))
        return None

    def _record(self, issue: int, member: str, lead: int, budget: _Budget) -> tuple[bytes, dict]:
        directory = self.directory / _stamp(issue) / "records"
        receipt_path = directory / f"{member}-{lead:03d}.json"
        url = source_url(issue, member, lead)
        if receipt_path.exists():
            receipt = json.loads(receipt_path.read_bytes())
            if receipt["url"] != url or receipt["issue"] != issue or receipt["member"] != member:
                raise ValueError("GEFS source receipt identity mismatch")
            for name, suffix in (("index_sha256", ".idx"), ("sha256", ".grib2")):
                digest = receipt[name]
                if not re.fullmatch(r"[a-f0-9]{64}", digest):
                    raise ValueError("invalid GEFS source digest")
                data = (directory / f"{digest}{suffix}").read_bytes()
                if _sha(data) != digest:
                    raise ValueError("GEFS cached source hash mismatch")
            _grib_frame(data)
            return data, receipt
        headers = {}
        index = budget.request(url + ".idx", reply_headers=headers)
        start, end, line = apcp_range(index)
        reply = {}
        data = budget.request(url, byte_range=(start, end), reply_headers=reply)
        expected = f"bytes {start}-{end - 1}/"
        if len(data) != end - start or not reply.get("content-range", "").startswith(expected):
            raise ValueError("NOAA did not return the requested GEFS byte range")
        _grib_frame(data)
        modified = reply.get("last-modified")
        try:
            modified_at = int(parsedate_to_datetime(modified).timestamp()) if modified else None
        except (ValueError, TypeError, OverflowError):
            modified_at = None
        now = int(self.clock())
        receipt = {"issue": issue, "member": member, "lead_hours": lead, "url": url,
                   "index_url": url + ".idx", "index_sha256": _sha(index), "index_line": line,
                   "byte_range_exclusive": [start, end], "sha256": _sha(data), "bytes": len(data),
                   "fetched_at": now, "first_seen_at": now, "source_modified_at": modified_at,
                   "source_last_modified": modified, "source_etag": reply.get("etag")}
        # Identical messages/indexes may share a hash. Avoid replacing a blob
        # while another worker is reading it (Windows denies that replacement).
        with self._blob_lock:
            for digest, suffix, payload in ((receipt["index_sha256"], ".idx", index),
                                             (receipt["sha256"], ".grib2", data)):
                path = directory / f"{digest}{suffix}"
                if path.exists():
                    if _sha(path.read_bytes()) != digest:
                        raise ValueError("GEFS existing source blob is corrupt")
                else:
                    _write(path, payload)
        _write(receipt_path, _json(receipt))
        return data, receipt

    def collect(self, issue: int, areas: list[dict], *, horizon_hours: int = 384, members=MEMBERS,
                workers: int = 4, max_requests: int = 4500, max_bytes: int = 500_000_000) -> Cycle:
        """Resume one issue, bounded to <=4 parallel requests; retain failures.

        Reduced horizons/member sets are diagnostic only. Operational selection
        requires all31 members through384h. An incomplete member's whole series
        stays missing, so a damaged cumulative input cannot leak partial totals.
        """
        areas, members = _areas(areas), tuple(members)
        _stamp(issue)
        if (not members or len(set(members)) != len(members) or any(m not in MEMBERS for m in members)
                or horizon_hours <= 0 or horizon_hours > 384 or horizon_hours % 6
                or not 1 <= workers <= 4 or max_requests <= 0 or max_bytes <= 0):
            raise ValueError("invalid GEFS collection configuration")
        if issue > self.clock():
            raise ValueError("cannot collect a future GEFS issue")
        if self.decoder is decode:
            try:
                import eccodes  # noqa: F401
            except ImportError as error:
                raise RuntimeError("GEFS collection requires the optional eccodes package") from error
        directory = self._directory(issue, areas, horizon_hours, members)
        directory.mkdir(parents=True, exist_ok=True)
        lock = directory / "collect.lock"
        with _collection_lock(lock):
            previous = self.load(issue, areas, horizon_hours, members)
            if previous is not None and previous.complete:
                return previous
            budget = _Budget(self.get_file, max_requests, max_bytes)
            leads = list(range(6, horizon_hours + 1, 6))
            depths = np.full((len(members), len(leads), len(areas)), np.nan)
            receipts, coverage, errors = {}, {}, []
            grid_hashes = set()

            def read(spec):
                member, lead = spec
                try:
                    data, receipt = self._record(issue, member, lead, budget)
                    return spec, self.decoder(data, issue, member, lead, areas), receipt, None
                except Exception as error:
                    return spec, None, None, f"{type(error).__name__}: {error}"

            tasks = [(member, lead) for member in members for lead in leads]
            samples = {member: [] for member in members}
            with ThreadPoolExecutor(max_workers=workers) as pool:
                for (member, lead), sample, receipt, error in pool.map(read, tasks):
                    if error:
                        errors.append({"member": member, "lead_hours": lead, "error": error})
                    else:
                        receipts[f"{member}-{lead:03d}"] = receipt
                        samples[member].append(sample)
            for im, member in enumerate(members):
                if len(samples[member]) != len(leads):
                    continue
                try:
                    starts, ends, member_depths, member_coverage = intervals(samples[member])
                    if not np.array_equal(starts, (np.array(leads) - 6) * HOUR) or not np.array_equal(ends, np.array(leads) * HOUR):
                        raise ValueError("GEFS member does not cover the requested six-hour intervals")
                    depths[im] = member_depths
                    coverage[member] = member_coverage
                    grid_hashes.add(member_coverage["grid_sha256"])
                except ValueError as error:
                    errors.append({"member": member, "error": str(error)})
            if len(grid_hashes) > 1:
                errors.append({"error": "GEFS grid differs across ensemble members"})
                depths[:] = np.nan
            if not np.isfinite(depths).all():
                errors.append({"error": "GEFS cycle lacks complete member/time/area coverage"})
            complete = not errors and np.isfinite(depths).all()
            now = int(self.clock())
            first_seen = min((r["first_seen_at"] for r in receipts.values()), default=now)
            starts = issue + (np.array(leads) - 6) * HOUR
            ends = issue + np.array(leads) * HOUR
            buffer = io.BytesIO()
            np.savez_compressed(buffer, interval_start=starts, interval_end=ends, precipitation_mm=depths)
            data = buffer.getvalue()
            manifest = {"schema": SCHEMA, "product": "NOAA GEFS pgrb2ap5 APCP", "issue": issue,
                        "members": list(members), "horizon_hours": horizon_hours, "areas": areas,
                        "status": "complete" if complete else "incomplete", "first_seen_at": first_seen,
                        "collected_at": now, "complete_at": now if complete else None,
                        "availability_basis": "observed complete archive capture, not source issue time",
                        "units": "mm liquid-water-equivalent precipitation (including snow)",
                        "hourly_assumption": "uniform intensity within each six-hour accumulation",
                        "spatial_method": "cos(latitude) weighted native cell centres; complete selected coverage required",
                        "sources": receipts, "coverage": coverage, "errors": errors,
                        "arrays_sha256": _sha(data), "download_requests": budget.requests, "download_bytes": budget.bytes}
            _write(directory / "precipitation.npz", data)
            _write(directory / "manifest.json", _json(manifest))
            return Cycle(directory, manifest, starts, ends, depths)
