"""NOAA Operational Forecast Systems (OFS) on AWS: hourly field files of its
coastal and bay models. A national adapter.

Files live in NOAA's open bucket, one folder per day:

    <ofs>/netcdf/YYYY/MM/DD/<ofs>.tHHz.YYYYMMDD.fields.<n|f>NNN.nc

Each cycle (HH) has nowcasts n000-n006, the six hours up to the cycle, and
forecasts f000-f048, the 48 hours after it (San Francisco Bay, checked
25 Nov 2026: cycles at 03, 09, 15 and 21 UTC; the archive reaches back to
September 2024). Every hour of the past is a nowcast of the first cycle at or
after it; hours after the latest cycle come from its forecast.

Files are fetched as byte ranges (only the variables wanted), so the bytes
never pass through the store: this adapter hands them to the FVCOM plug-in.

The West Coast model (WCOFS, a ROMS model; issue #113) has one cycle a day,
at 03 UTC: a 24-hour nowcast and a 72-hour forecast, its 3D `fields` files
every 3 hours (n003-n024, f003-f072) and its 2D surface `2ds` files hourly
(checked 29 Nov 2026, #105). Its files are 354 MB (fields) and 74 MB (2ds),
and a coastal reach wants a box a few dozen cells a side, so the box is cut
out on the server: by OPeNDAP from CO-OPS's THREDDS (`fetch_dap`; it keeps
about the last 30 days), 0.7 MB a fields file; and for the archive older
than that, by byte ranges of the AWS files (`chunk_layout`, `rows_of`),
whose 2D variables are each one uncompressed chunk, so a run of rows is one
contiguous range.

References: ref:noaa_ofs, ref:wcofs, ref:wcofs_thredds, ref:dap2 (references.toml).
"""

from __future__ import annotations

import struct
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .http import USER_AGENT

BASE = "https://noaa-nos-ofs-pds.s3.amazonaws.com"
THREDDS = "https://opendap.co-ops.nos.noaa.gov/thredds/dodsC/NOAA"  # CO-OPS's OPeNDAP: <OFS>/MODELS/YYYY/MM/DD/<file>
HOUR = 3600


def file_name(ofs: str, cycle: int, kind: str, n: int, product: str = "fields") -> str:
    """One file's name: cycle time (s since 1970 UTC), kind "n" or "f", hour n,
    and the product ("fields"; WCOFS has "2ds" too)."""
    d = datetime.fromtimestamp(cycle, timezone.utc)
    return f"{ofs}.t{d:%H}z.{d:%Y%m%d}.{product}.{kind}{n:03d}.nc"


def file_url(ofs: str, cycle: int, kind: str, n: int, product: str = "fields") -> str:
    """The URL of one file on AWS (see `file_name`)."""
    d = datetime.fromtimestamp(cycle, timezone.utc)
    return f"{BASE}/{ofs}/netcdf/{d:%Y/%m/%d}/{file_name(ofs, cycle, kind, n, product)}"


def dap_url(ofs: str, cycle: int, kind: str, n: int, product: str = "fields") -> str:
    """The same file's OPeNDAP address on CO-OPS's THREDDS."""
    d = datetime.fromtimestamp(cycle, timezone.utc)
    return f"{THREDDS}/{ofs.upper()}/MODELS/{d:%Y/%m/%d}/{file_name(ofs, cycle, kind, n, product)}"


def source_of(t: int, cycles: list[int], latest: int, nowcast_h: int = 6) -> tuple[int, str, int]:
    """Which file holds hour t: (cycle, kind, n). The past from the first cycle at
    or after t (a nowcast, `nowcast_h` hours long: 6 for a model cycled four
    times a day, 24 for WCOFS); after the latest cycle, its forecast."""
    if t > latest:
        return latest, "f", (t - latest) // HOUR
    day = t // 86_400 * 86_400
    for c in sorted(day + h * HOUR for h in cycles) + [day + 86_400 + h * HOUR for h in sorted(cycles)]:
        if c >= t:
            return c, "n", nowcast_h - (c - t) // HOUR
    raise ValueError("no cycle")


class OutOfTime(RuntimeError):
    """A request not made, or given up, because its run's time for fetching is spent."""


def _request(url: str, method: str = "GET", byte_range: tuple[int, int] | None = None, retries: int = 4,
             timeout: float = 300.0, deadline: float | None = None):
    """The server's answer, asked again up to `retries` times after a failure
    (5 s, 10 s, 20 s ... apart). Each wait for the server is at most `timeout`
    seconds; with `deadline` (time.time()), no attempt starts after it, and
    none waits past it, so a slow server costs a run at most its own budget."""
    headers = {"User-Agent": USER_AGENT}
    if byte_range:
        headers["Range"] = f"bytes={byte_range[0]}-{byte_range[1] - 1}"
    last: Exception | None = None
    for attempt in range(retries + 1):
        wait = timeout
        if deadline is not None:
            left = deadline - time.time()
            if left <= 1.0:
                raise OutOfTime(f"out of time for {url}" + (f" after {last}" if last else ""))
            wait = min(timeout, left)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=headers, method=method), timeout=wait)
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                raise
            last = e
        except (urllib.error.URLError, TimeoutError) as e:
            last = e
        if attempt < retries:
            pause = 5 * 2**attempt
            if deadline is not None:
                pause = min(pause, max(0.0, deadline - time.time()))
            time.sleep(pause)
    raise RuntimeError(f"giving up on {url}: {last}")


def _read(r, deadline: float | None) -> bytes:
    """The whole answer, given up if it is still arriving at `deadline` (a
    timeout bounds each wait for the next bytes, not the whole answer)."""
    if deadline is None:
        return r.read()
    parts = []
    while chunk := r.read(1 << 16):
        parts.append(chunk)
        if time.time() > deadline:
            raise OutOfTime(f"out of time reading {r.geturl() if hasattr(r, 'geturl') else 'an answer'}")
    return b"".join(parts)


def size(url: str, **lim) -> int | None:
    """A file's size in bytes, or None if it is not there (yet). `lim`:
    `_request`'s retries, timeout and deadline."""
    try:
        with _request(url, "HEAD", **lim) as r:
            return int(r.headers["Content-Length"])
    except urllib.error.HTTPError:
        return None


def fetch_range(url: str, start: int, end: int) -> bytes:
    """Bytes [start, end) of a file."""
    with _request(url, byte_range=(start, end)) as r:
        if r.status != 206:
            raise ValueError(f"{url}: no byte range served (status {r.status})")
        data = r.read()
    if len(data) != end - start:
        raise ValueError(f"{url}: {len(data)} bytes, expected {end - start}")
    return data


def download(url: str, path: Path) -> None:
    tmp = path.with_suffix(".part")
    with _request(url) as r, open(tmp, "wb") as out:
        while chunk := r.read(1 << 20):
            out.write(chunk)
    tmp.replace(path)


def latest_cycle(ofs: str, cycles: list[int], now: int, last_hour: int = 48, lim: dict | None = None) -> int | None:
    """The latest cycle whose whole forecast is out (its last file listed).
    `lim`: `_request`'s retries, timeout and deadline."""
    day = now // 86_400 * 86_400
    candidates = sorted((d + h * HOUR for d in (day - 86_400, day) for h in cycles), reverse=True)
    for c in candidates:
        if c <= now and size(file_url(ofs, c, "f", last_hour), **(lim or {})):
            return c
    return None


# OPeNDAP (DAP 2.0, ref:dap2): a server-side cut of named variables, read from
# the binary answer (`.dods`): the cut's description in text, then "Data:" and
# each variable's values in XDR (big-endian), an array's preceded by its
# length twice. Only plain arrays of numbers are read here.
DAP_TYPES = {"Float32": ">f4", "Float64": ">f8", "Int32": ">i4", "UInt32": ">u4"}


def dap_constraint(wants: Mapping[str, Sequence[tuple[int, int]]]) -> str:
    """The constraint for variables cut to index ranges, {name: [(first, last),
    ...] per dimension}, both ends included, as OPeNDAP writes them."""
    return ",".join(name + "".join(f"[{a}:{b}]" for a, b in dims) for name, dims in wants.items())


def parse_dods(raw: bytes) -> dict[str, np.ndarray]:
    """The arrays in a DAP2 binary answer, by name, in their shapes (native byte order)."""
    head, sep, body = raw.partition(b"\nData:\n")
    if not sep:
        raise ValueError("not an OPeNDAP binary answer: " + raw[:200].decode("latin-1", "replace"))
    out: dict[str, np.ndarray] = {}
    pos = 0
    for line in head.decode("ascii").splitlines():
        line = line.strip()
        if not line or line.startswith(("Dataset", "}")):
            continue
        typ, rest = line.split(None, 1)
        name = rest.split("[", 1)[0].rstrip(";").strip()
        shape = tuple(int(part.split("]")[0].split("=")[1]) for part in rest.split("[")[1:])
        dt = DAP_TYPES.get(typ)
        if dt is None:
            raise ValueError(f"OPeNDAP type {typ} of {name} is not read here")
        n = int(np.prod(shape)) if shape else 1
        if shape:
            n1, n2 = struct.unpack(">II", body[pos:pos + 8])
            if n1 != n2 or n1 != n:
                raise ValueError(f"{name}: {n1} values, expected {n}")
            pos += 8
        out[name] = np.frombuffer(body, dtype=dt, count=n, offset=pos).reshape(shape).astype(dt[1:])
        pos += n * np.dtype(dt).itemsize
    if pos != len(body):
        raise ValueError(f"OPeNDAP answer: {len(body) - pos} bytes left over")
    return out


def fetch_dap(url: str, wants: Mapping[str, Sequence[tuple[int, int]]], retries: int = 4, timeout: float = 300.0,
              deadline: float | None = None) -> tuple[dict[str, np.ndarray], int]:
    """Variables cut to index ranges on the server (`dap_constraint`), and the
    bytes the answer took. The brackets are sent percent-encoded: CO-OPS's
    server refuses them raw (HTTP 400, #105). `retries`, `timeout`,
    `deadline`: as `_request`'s."""
    q = urllib.parse.quote(dap_constraint(wants), safe=",:")
    with _request(f"{url}.dods?{q}", retries=retries, timeout=timeout, deadline=deadline) as r:
        raw = _read(r, deadline)
    return parse_dods(raw), len(raw)


# Byte ranges of a netCDF-4 (HDF5) file on AWS, for the archive older than
# CO-OPS's OPeNDAP keeps. The file's metadata is read by h5py through a file
# object that fetches only the blocks h5py asks for; then a 2D variable's
# rows, in WCOFS's files one uncompressed chunk, are one range.
BLOCK = 1 << 16


class RangeFile:
    """A remote file read by byte ranges, BLOCK bytes at a time, each block
    kept once read. `fetched` counts the bytes asked for."""

    def __init__(self, url: str) -> None:
        n = size(url)
        if n is None:
            raise FileNotFoundError(url)
        self.url, self.length, self.pos, self.blocks, self.fetched = url, n, 0, {}, 0

    def seekable(self) -> bool:
        return True

    def readable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, off: int, whence: int = 0) -> int:
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.length + off
        return self.pos

    def _block(self, k: int) -> bytes:
        if k not in self.blocks:
            lo, hi = k * BLOCK, min((k + 1) * BLOCK, self.length)
            self.blocks[k] = fetch_range(self.url, lo, hi)
            self.fetched += hi - lo
        return self.blocks[k]

    def read(self, n: int = -1) -> bytes:
        end = self.length if n is None or n < 0 else min(self.length, self.pos + n)
        if end <= self.pos:
            return b""
        first = self.pos // BLOCK
        data = b"".join(self._block(k) for k in range(first, (end - 1) // BLOCK + 1))
        out = data[self.pos - first * BLOCK:end - first * BLOCK]
        self.pos = end
        return out

    def readinto(self, b) -> int:
        data = self.read(len(b))
        b[:len(data)] = data
        return len(data)


def chunk_layout(url: str, names: Sequence[str]) -> tuple[dict[str, tuple[int, tuple[int, ...], str]], int]:
    """Where each named variable's values lie in a netCDF-4 file on AWS:
    {name: (byte offset, shape, dtype)}, each refused unless stored whole and
    uncompressed (contiguous, or one chunk); and the bytes read to learn it."""
    import h5py

    rf = RangeFile(url)
    out = {}
    with h5py.File(rf, "r") as f:
        for name in names:
            d = f[name]
            if d.compression or d.chunks not in (None, d.shape):
                raise ValueError(f"{name} in {url} is compressed or in several chunks")
            off = d.id.get_offset() if d.chunks is None else d.id.get_chunk_info(0).byte_offset
            out[name] = (int(off), tuple(int(s) for s in d.shape), d.dtype.str)
    return out, rf.fetched


def rows_of(url: str, layout: Mapping[str, tuple[int, tuple[int, ...], str]], name: str, rows: tuple[int, int]) -> np.ndarray:
    """Rows [first, last) of a 2D variable (its last two dimensions; any leading
    dimensions of length 1) as one byte range, by `chunk_layout`."""
    off, shape, dt = layout[name]
    if int(np.prod(shape[:-2])) != 1:
        raise ValueError(f"{name}: not one 2D field")
    ncol, item = shape[-1], np.dtype(dt).itemsize
    lo = off + rows[0] * ncol * item
    data = fetch_range(url, lo, lo + (rows[1] - rows[0]) * ncol * item)
    return np.frombuffer(data, dtype=dt).reshape(rows[1] - rows[0], ncol).astype(dt[1:])


def dap_shapes(url: str, retries: int = 4, timeout: float = 300.0, deadline: float | None = None) -> dict[str, tuple[int, ...]]:
    """Every variable's shape in a file on an OPeNDAP server, from its
    description (`.dds`). `retries`, `timeout`, `deadline`: as `_request`'s."""
    with _request(f"{url}.dds", retries=retries, timeout=timeout, deadline=deadline) as r:
        text = _read(r, deadline).decode("ascii", "replace")
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if "[" not in line and not line.endswith(";"):
            continue
        parts = line.rstrip(";").split(None, 1)
        if len(parts) != 2 or parts[0] not in DAP_TYPES and parts[0] not in ("Int16", "UInt16", "Byte", "String"):
            continue
        name = parts[1].split("[", 1)[0].strip()
        out[name] = tuple(int(p.split("]")[0].split("=")[1]) for p in parts[1].split("[")[1:])
    return out
