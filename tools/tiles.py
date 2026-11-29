"""Web map tiles for the build tools (tools/seabed.py, tools/enc.py): the
web-Mercator tile grid, Terrarium elevation encoding, PMTiles reading (local
or by HTTP byte range) and writing, and Mapbox vector tiles.

Nothing here names a place; the tools that use it read their regions' data.
Needs numpy, pmtiles and mapbox-vector-tile (tools/requirements.txt).
"""

from __future__ import annotations

import gzip
import json
import math
import threading
import urllib.request
from collections import OrderedDict
from pathlib import Path

import numpy as np

TILE = 256  # pixels on a raster tile's side
R_EARTH = 6378137.0  # the spherical Mercator's radius (EPSG:3857), m
HALF = math.pi * R_EARTH  # half the world's width in EPSG:3857 metres
AGENT = "fdmr-tools/0.1 (+https://github.com/TripoFisch/FischerDeltaModelReturns)"


# --- The tile grid ------------------------------------------------------------------------------


def tile_xy(lon: float, lat: float, z: int) -> tuple[float, float]:
    """Fractional tile column and row of a point at zoom z (rows count down from the north)."""
    n = 2**z
    lat = max(-85.05112878, min(85.05112878, lat))
    x = (lon + 180.0) / 360.0 * n
    y = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n
    return x, y


def tiles_in(bbox: tuple[float, float, float, float], z: int) -> list[tuple[int, int]]:
    """Every tile (x, y) at zoom z that touches bbox (west, south, east, north)."""
    w, s, e, n = bbox
    x0, y0 = tile_xy(w, n, z)
    x1, y1 = tile_xy(e, s, z)
    return [(x, y) for x in range(int(x0), int(math.ceil(x1))) for y in range(int(y0), int(math.ceil(y1)))]


def tile_lonlat(z: int, x: int, y: int) -> tuple[float, float, float, float]:
    """A tile's bounds in degrees: west, south, east, north."""
    n = 2**z

    def lat(row: float) -> float:
        return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * row / n))))

    return x / n * 360 - 180, lat(y + 1), (x + 1) / n * 360 - 180, lat(y)


def tile_mercator(z: int, x: int, y: int) -> tuple[float, float, float, float]:
    """A tile's bounds in EPSG:3857 metres: west, south, east, north."""
    size = 2 * HALF / 2**z
    w = -HALF + x * size
    n = HALF - y * size
    return w, n - size, w + size, n


def pixel_m(z: int, lat: float) -> float:
    """A raster tile pixel's width on the ground at zoom z and latitude lat, m."""
    return 2 * HALF / 2**z / TILE * math.cos(math.radians(lat))


def mercator(lon: np.ndarray, lat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    return np.radians(lon) * R_EARTH, np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) * R_EARTH


# --- Terrarium elevation tiles ----------------------------------------------------------------
# Terrarium encodes elevation (m) as R * 256 + G + B / 256 - 32768, the format
# MapLibre's raster-dem sources read with encoding "terrarium".


def terrarium(elev: np.ndarray) -> np.ndarray:
    """Elevations (m, float) to an RGB array (uint8, shape + (3,))."""
    v = np.clip(np.asarray(elev, np.float64) + 32768.0, 0, 65535.996)
    r = np.floor(v / 256)
    g = np.floor(v - r * 256)
    b = np.floor((v - r * 256 - g) * 256)
    return np.stack([r, g, b], axis=-1).astype(np.uint8)


def from_terrarium(rgb: np.ndarray) -> np.ndarray:
    rgb = np.asarray(rgb, np.float64)
    return rgb[..., 0] * 256 + rgb[..., 1] + rgb[..., 2] / 256 - 32768


# --- PMTiles ------------------------------------------------------------------------------------


class PMTilesReader:
    """Read tiles from a PMTiles file on disk or at a URL (by HTTP byte range),
    keeping its directories, so each tile costs one request after the first."""

    def __init__(self, where: str | Path):
        self.where = str(where)
        self.remote = self.where.startswith(("http://", "https://"))
        self._dirs: OrderedDict[tuple[int, int], list] = OrderedDict()
        self._lock = threading.Lock()
        if not self.remote:
            self._f = open(self.where, "rb")
        from pmtiles.tile import deserialize_header

        self.header = deserialize_header(self._bytes(0, 127))

    def _bytes(self, offset: int, length: int) -> bytes:
        if self.remote:
            req = urllib.request.Request(self.where, headers={"Range": f"bytes={offset}-{offset + length - 1}", "User-Agent": AGENT})
            for attempt in range(4):
                try:
                    with urllib.request.urlopen(req, timeout=120) as r:
                        return r.read()
                except OSError:
                    if attempt == 3:
                        raise
            raise AssertionError
        with self._lock:
            self._f.seek(offset)
            return self._f.read(length)

    def _directory(self, offset: int, length: int) -> list:
        from pmtiles.tile import Compression, deserialize_directory

        key = (offset, length)
        with self._lock:
            if key in self._dirs:
                self._dirs.move_to_end(key)
                return self._dirs[key]
        raw = self._bytes(offset, length)
        if self.header["internal_compression"] == Compression.GZIP:
            raw = gzip.decompress(raw)
        entries = deserialize_directory(raw)
        with self._lock:
            self._dirs[key] = entries
            while len(self._dirs) > 256:
                self._dirs.popitem(last=False)
        return entries

    def metadata(self) -> dict:
        from pmtiles.tile import Compression

        raw = self._bytes(self.header["metadata_offset"], self.header["metadata_length"])
        if self.header["internal_compression"] == Compression.GZIP:
            raw = gzip.decompress(raw)
        return json.loads(raw)

    def get(self, z: int, x: int, y: int) -> bytes | None:
        """The tile's bytes as stored (still compressed if the file's tiles are), or None."""
        from pmtiles.tile import find_tile, zxy_to_tileid

        tid = zxy_to_tileid(z, x, y)
        h = self.header
        off, length = h["root_offset"], h["root_length"]
        for _ in range(4):
            e = find_tile(self._directory(off, length), tid)
            if e is None:
                return None
            if e.run_length == 0:
                off, length = h["leaf_directory_offset"] + e.offset, e.length
                continue
            return self._bytes(h["tile_data_offset"] + e.offset, e.length)
        return None


def write_pmtiles(path: Path, tiles: dict[tuple[int, int, int], Path] | list, *, tile_type: str, metadata: dict,
                  bounds: tuple[float, float, float, float], compressed: bool = False) -> int:
    """Write tiles ({(z, x, y): file holding the tile's bytes}) into one PMTiles
    file, in tile-id order (a clustered archive), and return its size in bytes.
    tile_type is "png", "webp" or "mvt"; mvt tiles given gzipped set compressed."""
    from pmtiles.tile import Compression, TileType, zxy_to_tileid
    from pmtiles.writer import Writer

    items = sorted(((zxy_to_tileid(*k), k, f) for k, f in dict(tiles).items()), key=lambda t: t[0])
    zs = [k[0] for _, k, _ in items]
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "wb") as f:
        w = Writer(f)
        for tid, _, src in items:
            w.write_tile(tid, Path(src).read_bytes())
        west, south, east, north = bounds
        w.finalize(
            {
                "tile_type": {"png": TileType.PNG, "webp": TileType.WEBP, "mvt": TileType.MVT}[tile_type],
                "tile_compression": Compression.GZIP if compressed else Compression.NONE,
                "min_zoom": min(zs), "max_zoom": max(zs),
                "min_lon_e7": int(west * 1e7), "min_lat_e7": int(south * 1e7),
                "max_lon_e7": int(east * 1e7), "max_lat_e7": int(north * 1e7),
                "center_zoom": min(zs) + 2,
                "center_lon_e7": int((west + east) / 2 * 1e7), "center_lat_e7": int((south + north) / 2 * 1e7),
            },
            metadata,
        )
    tmp.replace(path)  # in one step, so a reader never sees half a file
    return path.stat().st_size


# --- Vector tiles -------------------------------------------------------------------------------


def vector_tile(layers: dict[str, list[tuple[object, dict]]], z: int, x: int, y: int, extent: int = 4096, buffer: int = 64) -> bytes:
    """One gzipped Mapbox vector tile from shapely geometries in EPSG:3857
    metres, by layer: {layer: [(geometry, properties), ...]}. Each geometry is
    clipped to the tile and its buffer."""
    import mapbox_vector_tile
    import shapely
    from shapely.geometry import box

    w, s, e, n = tile_mercator(z, x, y)
    pad = (e - w) * buffer / extent
    clip = box(w - pad, s - pad, e + pad, n + pad)
    out = []
    for name, feats in layers.items():
        fs = []
        for geom, props in feats:
            g = shapely.intersection(geom, clip) if not clip.contains(geom) else geom
            if g.is_empty:
                continue
            # Tile coordinates: 0..extent from the west and from the south (y_coord_down False).
            g = shapely.transform(g, lambda c: np.column_stack([(c[:, 0] - w) / (e - w) * extent, (c[:, 1] - s) / (n - s) * extent]))
            fs.append({"geometry": g, "properties": props})
        if fs:
            out.append({"name": name, "features": fs})
    if not out:
        return b""
    raw = mapbox_vector_tile.encode(out, default_options={"extents": extent, "quantize_bounds": None, "on_invalid_geometry": None})
    return gzip.compress(raw, mtime=0)
