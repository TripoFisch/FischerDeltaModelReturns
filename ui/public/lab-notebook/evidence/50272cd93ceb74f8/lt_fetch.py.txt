"""Public Landsat windows only. Never persist or log the provider's signed link."""

import json
import re
import struct
import sys
import time
from datetime import UTC, date, datetime
from hashlib import sha256
from urllib.parse import parse_qs

import numpy as np
import requests
from pyproj import Transformer
from rasterio.io import MemoryFile
from rasterio.windows import Window

from lt_catalog import BOX, CACHE, COLLECTION, check, digest, read
from lt_select import ASSETS, HOST

LINK = "https://planetarycomputer.microsoft.com/api/sas/v1/token/" + COLLECTION
MAX_REQUESTS = 250
MAX_BYTES = 65_000_000
HEADER = 65536


def temporary(session):
    # Anonymous public read access. No user account or subscription.
    try:
        with session.get(LINK, allow_redirects=False, timeout=(10, 25)) as r:
            if r.status_code != 200:
                raise RuntimeError(f"Stop public data access, HTTP {r.status_code}")
            value = r.json()["token"].lstrip("?")
    except (ValueError, KeyError, requests.RequestException, OSError):
        raise RuntimeError("Anonymous public link unavailable") from None
    scope = parse_qs(value)
    assert set(scope.get("sp", [""])[0]) <= {"r", "l"} and "r" in scope["sp"][0]
    assert "sig" in scope and "#" not in value
    return value


def accounting():
    track = [json.loads(p.read_bytes()) for p in CACHE.glob("tile-*.receipt")]
    assert not any(r.get("status") != "ok" for r in track)
    return {
        "n": sum(r["requests"] for r in track),
        "bytes": sum(r["transferred"] for r in track),
    }


def download(session, token, path, offset, size, budget, ledger):
    assert path.startswith("/landsat-c2/level-2/standard/oli-tirs/")
    assert re.fullmatch(r"[a-zA-Z0-9/_.\-]+", path) and ".." not in path
    assert 0 < size <= 2_500_000 and 0 <= offset < 250_000_000
    assert budget["n"] < MAX_REQUESTS and budget["bytes"] + size <= MAX_BYTES
    time.sleep(1.0)
    stop = offset + size - 1
    head = {"Range": f"bytes={offset}-{stop}", "Accept-Encoding": "identity"}
    entry = {
        "offset": offset,
        "length": size,
        "utc": datetime.now(UTC).isoformat(),
        "status": 0,
    }
    ledger.append(entry)
    budget["n"] += 1
    try:
        with session.get(
            "https://" + HOST + path + "?" + token,
            headers=head,
            allow_redirects=False,
            stream=True,
            timeout=(10, 45),
        ) as r:
            entry["status"] = r.status_code
            if r.status_code != 206:
                raise RuntimeError(f"Stop imagery, HTTP {r.status_code}")
            value = r.headers.get("Content-Range", "")
            assert value.startswith(f"bytes {offset}-{stop}/")
            length = int(value.split("/")[-1])
            assert stop < length < 250_000_000
            payload = r.raw.read(size + 1)
            assert len(payload) == size
            entry.update(
                total=length,
                modified=r.headers.get("Last-Modified"),
                etag=r.headers.get("ETag"),
                sha256=sha256(payload).hexdigest(),
            )
    except Exception:  # noqa: BLE001 - suppress all URLs from HTTP client failures
        raise RuntimeError(f"Stop imagery access, status {entry['status']}") from None
    budget["bytes"] += len(payload)
    return payload


def tiff_table(header):
    # Read only the main, full-resolution tile index from a classic TIFF.
    assert header[:4] == b"II*\x00"
    offset = struct.unpack_from("<I", header, 4)[0]
    n = struct.unpack_from("<H", header, offset)[0]
    out = {}
    for i in range(n):
        p = offset + 2 + i * 12
        tag, fmt, count, start = struct.unpack_from("<HHII", header, p)
        if tag not in (256, 257, 322, 323, 324, 325):
            continue
        assert count < 4096 and fmt in (3, 4)
        unit = "H" if fmt == 3 else "I"
        location = p + 8 if count * struct.calcsize(unit) <= 4 else start
        out[tag] = struct.unpack_from("<" + unit * count, header, location)
    return out


def rectangle(scene):
    a, b, c, d, e, f = scene["transform"]
    assert (a, b, d, e) == (30, 0, 0, -30)
    transform = Transformer.from_crs(4326, scene["epsg"], always_xy=True)
    x, y = transform.transform(
        [BOX[0], BOX[2], BOX[0], BOX[2]], [BOX[1], BOX[1], BOX[3], BOX[3]]
    )
    west = int(np.floor((min(x) - c) / 30))
    east = int(np.ceil((max(x) - c) / 30))
    north = int(np.floor((f - max(y)) / 30))
    south = int(np.ceil((f - min(y)) / 30))
    assert (
        west > 0 and north > 0 and 0 < east - west <= 450 and 0 < south - north <= 450
    )
    return west, north, east, south


def segments(table, window):
    tw = table[322][0]
    th = table[323][0]
    nx = (table[256][0] + tw - 1) // tw
    left, top, right, bottom = window
    pieces = []
    for row in range(top // th, (bottom - 1) // th + 1):
        for col in range(left // tw, (right - 1) // tw + 1):
            i = row * nx + col
            start, n = table[324][i], table[325][i]
            assert n > 0
            pieces.append((start, n))
    assert 1 <= len(pieces) <= 12
    runs = []
    for start, n in sorted(pieces):
        if runs and start - runs[-1][1] <= 32:
            runs[-1][1] = start + n
        else:
            runs.append([start, start + n])
    return runs


def image(session, key, token, scene, budget, ledger):
    window = rectangle(scene)
    x0, y0, x1, y1 = window
    path = scene["bands"][key]["path"]
    header = download(session, token, path, 0, HEADER, budget, ledger)
    table = tiff_table(header)
    dims = [table[257][0], table[256][0]]
    assert dims == scene["shape"]
    buf = bytearray(ledger[0]["total"])
    buf[:HEADER] = header
    for lo, hi in segments(table, window):
        buf[lo:hi] = download(session, token, path, lo, hi - lo, budget, ledger)
    assert len({r["etag"] for r in ledger}) == 1
    # GDAL opens an in-memory file with only the requested blocks populated.
    with MemoryFile(bytes(buf)) as m, m.open() as ds:
        assert ds.crs.to_epsg() == scene["epsg"]
        np.testing.assert_array_equal(tuple(ds.transform)[:6], scene["transform"])
        assert ds.count == 1
        data = ds.read(1, window=Window(x0, y0, x1 - x0, y1 - y0))
        assert data.shape == (y1 - y0, x1 - x0)
    return data


def acquire(session, token, item, scene, budget):
    meta = CACHE / f"tile-{item}.receipt"
    data = CACHE / f"tile-{item}.npz"
    assert not meta.exists() and not data.exists()
    before = budget.copy()
    ledger = {
        "id": scene["id"],
        "product": scene["product"],
        "window": rectangle(scene),
        "status": "incomplete",
        "transactions": {},
    }
    try:
        arrays = {}
        for key in ASSETS:
            track = []
            ledger["transactions"][key] = track
            arrays[key] = image(session, key, token, scene, budget, track)
        np.savez_compressed(data, **arrays)
        ledger.update(status="ok", sha256=digest(data), size=data.stat().st_size)
        print(item, ledger["size"], budget, flush=True)
    finally:
        ledger["requests"] = budget["n"] - before["n"]
        ledger["transferred"] = budget["bytes"] - before["bytes"]
        meta.write_text(json.dumps(ledger, indent=1) + "\n")


def run(mode):
    check("chosen")
    assert datetime.now(UTC).date() == date(2026, 12, 29)
    scenes = read("scenes")
    assert 0 < len(scenes) <= 15
    budget = accounting()
    with requests.Session() as session:
        session.headers.update(
            {"User-Agent": "Sturgeon/2.1.3 Afterbay temperature windows"}
        )
        key = temporary(session)
        selected = list(scenes.items())
        for item, scene in selected[:1] if mode == "pilot" else selected[1:]:
            acquire(session, key, item, scene, budget)


if __name__ == "__main__":
    if sys.argv[1:] in (["pilot"], ["later"]):
        run(sys.argv[1])
    else:
        raise RuntimeError("Expected pilot or later")
