"""Build a region's seabed for the map (#107): one depth surface from the
region's bathymetry sources, as Terrarium elevation tiles and labelled
isobaths, each in a PMTiles file beside the basemap.

    python tools/seabed.py REGION_DIR OUT_DIR [--cache DIR] [--workers N] [--mesh GEOMETRY.json]

The region's `seabed.toml` lists the sources, finest first wins, each with
the offset that puts it on the one vertical datum the surface is given on;
the zones and their deepest zoom; the isobaths; and the margin for the
model's own bed. The tool writes, in OUT_DIR:

- `<region>.seabed.pmtiles`: Terrarium PNG tiles (elevation, m, on the stated
  datum). Water only: land, and water no source covers, is 0 m exactly. Each
  zone stops at its own deepest zoom; the viewer draws a deeper view from the
  deepest tile there is (ui/src/ui/seabed.ts).
- `<region>.isobaths.pmtiles`: vector tiles, layer `isobaths`, lines with
  `depth` (m, positive down).
- `<region>.seabed.json`: the datum, each source's credit and the outline of
  where it is the one drawn (finest first), and, with --mesh, where the
  model's own bed differs from the survey by more than the margin.

Which pixels are water comes from the basemap's own OpenStreetMap water (ref:osm; the
same Protomaps build the basemap is cut from, fdmr_runner.basemap), so the
depth colours stop where the map's water does.

Downloads are kept in --cache (default OUT_DIR/cache), and so are the tiles
made, so a second run redoes only what is missing (delete cache/tiles to
rebuild them). Needs rasterio, shapely, contourpy, pmtiles, mapbox-vector-tile,
Pillow and numpy (tools/requirements.txt); rasterio's wheels carry GDAL.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import fnmatch
import gzip
import io
import json
import math
import sys
import threading
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tiles as T  # noqa: E402

BUILDS = "https://build-metadata.protomaps.dev/builds.json"  # as fdmr_runner.basemap
BUILD_BASE = "https://build.protomaps.com/"
WATER_KINDS_SKIP = {"stream", "ditch", "drain", "canal"}  # water lines, not areas
MASK_ZOOM_MAX = 15  # the basemap's deepest zoom


@dataclass
class Source:
    id: str
    ref: str
    title: str
    credit: str
    resolution_m: float
    datum: str
    to_datum_m: float  # added to the source's elevations to put them on the surface's datum
    positive: str  # "up" (elevation) or "down" (depth)
    files: list[str]
    bluetopo: str | None  # NOAA BlueTopo's bucket: its tiles in the box, from the latest tile scheme
    member: str | None  # inside a zip: the raster's name (a glob)
    nodata: float | None
    crs: str | None  # the source's CRS where its files do not say it in a form GDAL reads
    paths: list[str]  # what rasterio opens, once fetched


def load(region: Path) -> dict:
    with open(region / "seabed.toml", "rb") as f:
        cfg = tomllib.load(f)
    with open(region / "region.toml", "rb") as f:
        cfg["region_id"] = tomllib.load(f)["id"]
    return cfg


def sources(cfg: dict) -> list[Source]:
    out = [
        Source(
            id=s["id"], ref=s["ref"], title=s["title"], credit=s["credit"], resolution_m=float(s["resolution_m"]),
            datum=s["datum"], to_datum_m=float(s.get("to_datum_m", 0.0)), positive=s.get("positive", "up"),
            files=list(s["files"]), bluetopo=s.get("bluetopo"), member=s.get("member"), nodata=s.get("nodata"), crs=s.get("crs"), paths=[],
        )
        for s in cfg["sources"]
        if not s.get("off")
    ]
    return out  # in the region's order, the finest surveys first: each wins where it overlaps those after it


# --- Fetching -----------------------------------------------------------------------------------


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def _open(url: str):
    """urlopen, following redirects by hand, so a presigned S3 address is sent
    as it was signed."""
    opener = urllib.request.build_opener(_NoRedirect)
    for _ in range(6):
        try:
            return opener.open(urllib.request.Request(url, headers={"User-Agent": T.AGENT}), timeout=300)
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                url = urllib.parse.urljoin(url, e.headers["Location"])
                # A presigned address that names the default port is signed for the host
                # without it (as curl sends it); urllib would send "host:443".
                url = url.replace("https://s3.amazonaws.com:443/", "https://s3.amazonaws.com/", 1)
                continue
            raise
    raise OSError(f"too many redirects: {url}")


def fetch(url: str, dest: Path) -> Path:
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    t0 = time.time()
    for attempt in range(5):  # a dropped connection is tried again, after a pause
        try:
            with _open(url) as r, open(tmp, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            break
        except OSError as e:
            if attempt == 4:
                raise
            print(f"  {dest.name}: {e}; again", flush=True)
            time.sleep(5 * (attempt + 1))
    tmp.replace(dest)
    print(f"  fetched {dest.name}: {dest.stat().st_size / 1e6:.1f} MB in {time.time() - t0:.0f} s", flush=True)
    return dest


def bluetopo_tiles(bucket: str, bbox, cache: Path) -> list[str]:
    """The GeoTIFF of every delivered BlueTopo tile touching bbox, from NOAA's latest tile scheme."""
    import re

    import pyogrio

    prefix = "BlueTopo/_BlueTopo_Tile_Scheme/"
    req = urllib.request.Request(f"{bucket}?prefix={prefix}", headers={"User-Agent": T.AGENT})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                keys = sorted(re.findall(r"<Key>([^<]+\.gpkg)</Key>", r.read().decode()))
            break
        except OSError:
            if attempt == 4:
                raise
            time.sleep(5 * (attempt + 1))
    if not keys:
        raise SystemExit("BlueTopo: no tile scheme found")
    scheme = fetch(bucket + keys[-1], cache / "sources" / "bluetopo" / keys[-1].rsplit("/", 1)[-1])
    df = pyogrio.read_dataframe(scheme, bbox=tuple(bbox))
    links = sorted(str(u) for u in df["GeoTIFF_Link"] if u and str(u).startswith("http"))
    print(f"  BlueTopo: {len(links)} delivered tiles of {len(df)} in the box ({keys[-1].rsplit('/', 1)[-1]})", flush=True)
    return links


def fetch_sources(srcs: list[Source], cache: Path, bbox) -> None:
    for s in srcs:
        if s.bluetopo:
            s.files = bluetopo_tiles(s.bluetopo, bbox, cache)
        print(f"source {s.id}: {len(s.files)} file(s)", flush=True)
        dest = [cache / "sources" / s.id / url.rstrip("/").rsplit("/", 1)[-1] for url in s.files]
        with cf.ThreadPoolExecutor(6) as ex:  # a few at a time: each file waits on its host more than on the line
            got = list(ex.map(fetch, s.files, dest))
        for local in got:
            if local.suffix.lower() == ".zip":
                # Taken out of the zip once: rasters are read in many small windows.
                with zipfile.ZipFile(local) as z:
                    # Not a Mac's resource forks (__MACOSX/, ._name), which some zips carry.
                    names = [n for n in z.namelist() if fnmatch.fnmatch(n, s.member or "*.tif")
                             and "__MACOSX" not in n and not Path(n).name.startswith("._")]
                    if not names:
                        raise SystemExit(f"{s.id}: no {s.member} in {local.name}")
                    for n in names:
                        # The raster and its side files (.prj, .tfw, .aux.xml): GDAL reads them beside it.
                        stem = n.rsplit(".", 1)[0]
                        for m in [n] + [m for m in z.namelist() if m != n and m.rsplit(".", 1)[0] in (stem, n) and "__MACOSX" not in m]:
                            out = local.parent / local.stem / Path(m).name
                            if not out.exists():
                                out.parent.mkdir(parents=True, exist_ok=True)
                                part = out.with_name(out.name + ".part")
                                with z.open(m) as src, open(part, "wb") as dst:
                                    while chunk := src.read(1 << 22):
                                        dst.write(chunk)
                                part.replace(out)
                        s.paths.append(str(local.parent / local.stem / Path(n).name))
            else:
                s.paths.append(str(local))


# --- The water mask -----------------------------------------------------------------------------


class Water:
    """Which pixels of a tile are water, from the basemap build's `water`
    polygons, kept on disk so a rerun asks for none twice."""

    def __init__(self, url: str, cache: Path):
        self.url, self.cache = url, cache / "water"
        self.cache.mkdir(parents=True, exist_ok=True)
        self._reader: T.PMTilesReader | None = None
        self._lock = threading.Lock()

    def reader(self) -> T.PMTilesReader:
        with self._lock:
            if self._reader is None:
                self._reader = T.PMTilesReader(self.url)
            return self._reader

    def polygons(self, z: int, x: int, y: int) -> list:
        """The water polygons of basemap tile (z, x, y), in EPSG:3857 metres."""
        import mapbox_vector_tile
        from shapely.geometry import shape

        f = self.cache / f"{z}-{x}-{y}.mvt"
        if f.exists():
            raw = f.read_bytes()
        else:
            raw = self.reader().get(z, x, y) or b""
            f.write_bytes(raw)
        if not raw:
            return []
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        layer = mapbox_vector_tile.decode(raw, default_options={"y_coord_down": False}).get("water")
        if not layer:
            return []
        ext = layer.get("extent", 4096)
        w, s, e, n = T.tile_mercator(z, x, y)
        out = []
        for ft in layer["features"]:
            g = ft["geometry"]
            if g["type"] not in ("Polygon", "MultiPolygon") or ft["properties"].get("kind") in WATER_KINDS_SKIP:
                continue
            geom = shape(g)
            import shapely

            geom = shapely.transform(geom, lambda c: np.column_stack([w + c[:, 0] / ext * (e - w), s + c[:, 1] / ext * (n - s)]))
            out.append(geom.buffer(0))
        return out

    def mask(self, z: int, x: int, y: int) -> np.ndarray:
        """A boolean (256, 256) array: True where tile (z, x, y) is water."""
        from rasterio.features import rasterize
        from rasterio.transform import from_bounds

        mz = min(z, MASK_ZOOM_MAX)
        k = 2 ** (z - mz)
        polys = self.polygons(mz, x // k, y // k)
        if not polys:
            return np.zeros((T.TILE, T.TILE), bool)
        w, s, e, n = T.tile_mercator(z, x, y)
        tr = from_bounds(w, s, e, n, T.TILE, T.TILE)
        return rasterize([(p, 1) for p in polys], out_shape=(T.TILE, T.TILE), transform=tr, fill=0, dtype="uint8", all_touched=False).astype(bool)


def latest_build() -> str:
    req = urllib.request.Request(BUILDS, headers={"User-Agent": T.AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return BUILD_BASE + json.load(r)[-1]["key"]


# --- The depth surface, tile by tile ------------------------------------------------------------


class Surface:
    def __init__(self, cfg: dict, srcs: list[Source], water: Water, cache: Path):
        self.cfg, self.srcs, self.water = cfg, srcs, water
        self.dir = cache / "tiles"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.bbox = tuple(cfg["bbox"])
        self.zones = sorted(cfg["zones"], key=lambda zn: -zn["maxzoom"])
        self.minzoom = int(cfg.get("minzoom", 6))
        self.local = threading.local()
        self.bounds: dict[str, tuple[float, float, float, float]] = {}
        import rasterio
        from rasterio.warp import transform_bounds

        self.crs: dict[str, object] = {}
        for s in srcs:
            for p in s.paths:
                with rasterio.open(p) as ds:
                    self.crs[p] = s.crs or ds.crs
                    if not self.crs[p]:
                        raise SystemExit(f"{s.id}: {p} has no CRS GDAL reads; give the source's crs in seabed.toml")
                    self.bounds[p] = transform_bounds(self.crs[p], "EPSG:3857", *ds.bounds)

    def datasets(self) -> dict:
        import rasterio

        if not hasattr(self.local, "ds"):
            self.local.ds = {p: rasterio.open(p) for s in self.srcs for p in s.paths}
        return self.local.ds

    def maxzoom(self, z: int, x: int, y: int) -> int:
        """The deepest zoom of any zone the tile touches (or -1: outside them all)."""
        w, s, e, n = T.tile_lonlat(z, x, y)
        for zn in self.zones:
            zw, zs, ze, zn_ = zn["bbox"]
            if w < ze and e > zw and s < zn_ and n > zs:
                return int(zn["maxzoom"])
        return -1

    def render(self, z: int, x: int, y: int) -> tuple[np.ndarray, np.ndarray]:
        """Elevation (m on the datum, NaN where no source) and the index of
        the source drawn at each pixel (-1: none), straight from the sources."""
        import rasterio
        from rasterio.enums import Resampling
        from rasterio.transform import from_bounds
        from rasterio.warp import reproject

        w, s, e, n = T.tile_mercator(z, x, y)
        tr = from_bounds(w, s, e, n, T.TILE, T.TILE)
        elev = np.full((T.TILE, T.TILE), np.nan, np.float32)
        which = np.full((T.TILE, T.TILE), -1, np.int8)
        px = T.pixel_m(z, T.tile_lonlat(z, x, y)[1])
        dss = self.datasets()
        for i, src in enumerate(self.srcs):
            if not np.isnan(elev).any():
                break
            for p in src.paths:
                bw, bs, be, bn = self.bounds[p]
                if bw >= e or be <= w or bs >= n or bn <= s:
                    continue
                ds = dss[p]
                out = np.full((T.TILE, T.TILE), np.nan, np.float32)
                reproject(
                    source=rasterio.band(ds, 1),
                    destination=out, src_transform=ds.transform, src_crs=self.crs[p],
                    src_nodata=src.nodata if src.nodata is not None else ds.nodata,
                    dst_transform=tr, dst_crs="EPSG:3857", dst_nodata=np.nan,
                    resampling=Resampling.average if src.resolution_m < px else Resampling.bilinear,
                )
                if src.positive == "down":
                    out = -out
                out = out + src.to_datum_m
                fill = np.isnan(elev) & np.isfinite(out) & (np.abs(out) < 12000)
                elev[fill] = out[fill]
                which[fill] = i
        return elev, which

    # Tiles are kept as float elevations (NaN on land) in .npy, so lower zooms
    # and the isobaths are made from the values, not from re-decoded PNGs.
    def path(self, z: int, x: int, y: int) -> Path:
        return self.dir / str(z) / f"{x}-{y}.npz"

    def tile(self, z: int, x: int, y: int) -> np.ndarray | None:
        """The water's elevation in tile (z, x, y), NaN off the water, made
        (and kept) if it is not yet; None if the tile is outside every zone."""
        mz = self.maxzoom(z, x, y)
        if mz < z:
            return None
        f = self.path(z, x, y)
        if f.exists():
            with np.load(f) as d:
                return d["e"]
        if z == mz:
            elev = self._wet(z, x, y)
        else:
            kids = [[self.tile(z + 1, 2 * x + dx, 2 * y + dy) for dx in (0, 1)] for dy in (0, 1)]
            full = np.full((2 * T.TILE, 2 * T.TILE), np.nan, np.float32)
            for dy in (0, 1):
                for dx in (0, 1):
                    k = kids[dy][dx]
                    if k is None:  # this quarter's zone stops here: straight from the sources
                        sub = self._quarter(z, x, y, dx, dy)
                    else:
                        sub = k
                    full[dy * T.TILE:(dy + 1) * T.TILE, dx * T.TILE:(dx + 1) * T.TILE] = sub
            blocks = full.reshape(T.TILE, 2, T.TILE, 2)
            wet = np.isfinite(blocks).sum(axis=(1, 3))
            with np.errstate(invalid="ignore"):
                elev = (np.nansum(blocks, axis=(1, 3)) / np.maximum(wet, 1)).astype(np.float32)
            elev[wet < 2] = np.nan  # water where at least half of it is
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f, e=elev)
        return elev

    def _quarter(self, z: int, x: int, y: int, dx: int, dy: int) -> np.ndarray:
        """A child tile's area that no zone takes deeper, at the child's resolution."""
        return self._wet(z + 1, 2 * x + dx, 2 * y + dy)

    def _wet(self, z: int, x: int, y: int) -> np.ndarray:
        """A tile's elevations from the sources, on its water only (the sources are not read for a tile with none)."""
        water = self.water.mask(z, x, y)
        if not water.any():
            return np.full((T.TILE, T.TILE), np.nan, np.float32)
        elev, _ = self.render(z, x, y)
        elev[~water] = np.nan
        return elev

    def tile_list(self, z: int) -> list[tuple[int, int]]:
        return [(x, y) for x, y in T.tiles_in(self.bbox, z) if self.maxzoom(z, x, y) >= z]

    def elevation(self, z: int, x: int, y: int) -> np.ndarray | None:
        """Tile (z, x, y)'s elevations, or, past its zone's deepest zoom, its
        deepest ancestor's, cut out and resampled (bilinear), as the viewer does."""
        for up in range(0, z - self.minzoom + 1):
            az, ax, ay = z - up, x >> up, y >> up
            f = self.path(az, ax, ay)
            if f.exists():
                with np.load(f) as d:
                    e = d["e"]
                if up == 0:
                    return e
                k = 2**up
                size = T.TILE / k
                ox, oy = (x - ax * k) * size, (y - ay * k) * size
                return _resample(e, ox, oy, size)
        return None


def _resample(e: np.ndarray, ox: float, oy: float, size: float) -> np.ndarray:
    """A square of e (from pixel ox, oy, size pixels on a side) at 256 x 256, bilinear;
    NaN where its nearest source pixel is NaN."""
    c = (np.arange(T.TILE) + 0.5) / T.TILE * size
    xs, ys = ox + c - 0.5, oy + c - 0.5
    x0 = np.clip(np.floor(xs).astype(int), 0, T.TILE - 2)
    y0 = np.clip(np.floor(ys).astype(int), 0, T.TILE - 2)
    fx = np.clip(xs - x0, 0, 1)[None, :]
    fy = np.clip(ys - y0, 0, 1)[:, None]
    a, b = e[np.ix_(y0, x0)], e[np.ix_(y0, x0 + 1)]
    c_, d = e[np.ix_(y0 + 1, x0)], e[np.ix_(y0 + 1, x0 + 1)]
    out = (a * (1 - fx) + b * fx) * (1 - fy) + (c_ * (1 - fx) + d * fx) * fy
    near = e[np.ix_(np.clip(np.round(ys).astype(int), 0, T.TILE - 1), np.clip(np.round(xs).astype(int), 0, T.TILE - 1))]
    # Next to land, a mean with NaN is NaN: keep the nearest water pixel's value there.
    out = np.where(np.isnan(out) & np.isfinite(near), near, out)
    out[np.isnan(near)] = np.nan
    return out.astype(np.float32)


# --- Writing the tiles --------------------------------------------------------------------------


def png(elev: np.ndarray) -> bytes:
    """A Terrarium PNG of the water's elevation: 0 m exactly off the water, and
    elevations rounded to 0.1 m (enough for the sand waves; it halves the
    file), never exactly 0 on the water, so 0 means "no water here"."""
    from PIL import Image

    e = np.where(np.isfinite(elev), np.round(elev * 10) / 10, 0.0)
    e = np.where(np.isfinite(elev) & (e == 0), -0.1, e)
    buf = io.BytesIO()
    Image.fromarray(T.terrarium(e), "RGB").save(buf, "PNG", optimize=True)
    return buf.getvalue()


def build_dem(surf: Surface, out: Path, rid: str, workers: int, meta: dict) -> tuple[int, dict]:
    deepest = max(int(zn["maxzoom"]) for zn in surf.zones)
    pngdir = surf.dir.parent / "png"
    made: dict[tuple[int, int, int], Path] = {}
    counts = {}
    for z in range(deepest, surf.minzoom - 1, -1):  # deepest first: each zoom is made from the one below
        todo = surf.tile_list(z)
        t0 = time.time()

        def one(xy, z=z):
            x, y = xy
            e = surf.tile(z, x, y)
            if e is None or not np.isfinite(e).any():
                return None
            f = pngdir / str(z) / f"{x}-{y}.png"
            if not f.exists():
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(png(e))
            return (z, x, y), f

        with cf.ThreadPoolExecutor(workers) as ex:
            for r in ex.map(one, todo):
                if r:
                    made[r[0]] = r[1]
        n = sum(1 for k in made if k[0] == z)
        size = sum(made[k].stat().st_size for k in made if k[0] == z)
        counts[z] = {"tiles": n, "MB": round(size / 1e6, 1)}
        print(f"  z{z}: {n} tiles with water of {len(todo)}, {size / 1e6:.1f} MB, {time.time() - t0:.0f} s", flush=True)
    path = out / f"{rid}.seabed.pmtiles"
    size = T.write_pmtiles(path, made, tile_type="png", metadata=meta, bounds=surf.bbox)
    return size, counts


def contours(e: np.ndarray, levels: list[float], z: int, x: int, y: int) -> list[tuple[float, object]]:
    """Isobath lines (EPSG:3857) of a tile's elevations, on a grid of its pixel
    centres and the first row and column of its east and south neighbours,
    so each line meets the next tile's exactly."""
    import contourpy
    from shapely.geometry import MultiLineString

    w, s, e_, n = T.tile_mercator(z, x, y)
    step = (e_ - w) / T.TILE
    xs = w + (np.arange(e.shape[1]) + 0.5) * step
    ys = n - (np.arange(e.shape[0]) + 0.5) * step
    gen = contourpy.contour_generator(xs, ys, np.ma.masked_invalid(e), line_type="Separate")
    out = []
    for d in levels:
        lines = [ln for ln in gen.lines(-d) if len(ln) >= 2]
        if lines:
            out.append((d, MultiLineString(lines)))
    return out


def build_isobaths(surf: Surface, out: Path, rid: str, levels: list[float], zooms: tuple[int, int], workers: int, meta: dict) -> int:
    vdir = surf.dir.parent / "isobaths"
    made: dict[tuple[int, int, int], Path] = {}
    z0, z1 = zooms
    for z in range(z0, z1 + 1):
        todo = [(x, y) for x, y in T.tiles_in(surf.bbox, z) if surf.maxzoom(z, x, y) >= 0]
        # Shown only from a zoom where the line is drawn finely enough: the
        # shallow lines from deeper zooms, as on a small-scale chart.
        here = [d for d in levels if z >= _min_zoom(d)]

        def one(xy, z=z, here=here):
            x, y = xy
            f = vdir / str(z) / f"{x}-{y}.mvt"
            if f.exists():
                return ((z, x, y), f) if f.stat().st_size else None
            e = surf.elevation(z, x, y)
            if e is None or not np.isfinite(e).any():
                return None
            east = surf.elevation(z, x + 1, y)
            south = surf.elevation(z, x, y + 1)
            se = surf.elevation(z, x + 1, y + 1)
            g = np.full((T.TILE + 1, T.TILE + 1), np.nan, np.float32)
            g[:-1, :-1] = e
            if east is not None:
                g[:-1, -1] = east[:, 0]
            if south is not None:
                g[-1, :-1] = south[0, :]
            if se is not None:
                g[-1, -1] = se[0, 0]
            step = (T.tile_mercator(z, x, y)[2] - T.tile_mercator(z, x, y)[0]) / T.TILE
            feats = []
            for d, geom in contours(g, here, z, x, y):
                geom = geom.simplify(step * 0.5)
                feats.append((geom, {"depth": int(d) if float(d).is_integer() else d}))
            data = T.vector_tile({"isobaths": feats}, z, x, y) if feats else b""
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
            return ((z, x, y), f) if data else None

        with cf.ThreadPoolExecutor(workers) as ex:
            for r in ex.map(one, todo):
                if r:
                    made[r[0]] = r[1]
        print(f"  isobaths z{z}: {sum(1 for k in made if k[0] == z)} tiles", flush=True)
    meta = dict(meta, vector_layers=[{"id": "isobaths", "fields": {"depth": "Number"}, "minzoom": z0, "maxzoom": z1}])
    return T.write_pmtiles(out / f"{rid}.isobaths.pmtiles", made, tile_type="mvt", metadata=meta, bounds=surf.bbox, compressed=True)


def _min_zoom(depth: float) -> int:
    return 10 if depth < 10 else 9 if depth < 50 else 7


# --- Where each source is drawn, and the model's own bed ---------------------------------------


def footprints(srcs: list[Source], bbox, cell_m: float = 150.0) -> list[dict]:
    """Each source's outline where it is the one drawn (finer sources cut out),
    in degrees, simplified to about cell_m: what the depth readout names."""
    import rasterio
    import shapely
    from rasterio.enums import Resampling
    from rasterio.features import shapes
    from rasterio.transform import from_bounds
    from rasterio.warp import reproject
    from shapely.geometry import shape
    from shapely.ops import unary_union

    w, s, e, n = bbox
    lat0 = (s + n) / 2
    nx = int((e - w) * 111320 * math.cos(math.radians(lat0)) / cell_m)
    ny = int((n - s) * 110540 / cell_m)
    tr = from_bounds(w, s, e, n, nx, ny)
    taken = np.zeros((ny, nx), bool)
    out = []
    for src in srcs:
        have = np.zeros((ny, nx), bool)
        for p in src.paths:
            with rasterio.open(p) as ds:
                a = np.full((ny, nx), np.nan, np.float32)
                reproject(rasterio.band(ds, 1), a, src_transform=ds.transform, src_crs=src.crs or ds.crs,
                          src_nodata=src.nodata if src.nodata is not None else ds.nodata,
                          dst_transform=tr, dst_crs="EPSG:4326", dst_nodata=np.nan, resampling=Resampling.max)
                have |= np.isfinite(a)
        mine = have & ~taken
        taken |= have
        polys = [shape(g) for g, v in shapes(mine.astype(np.uint8), mask=mine, transform=tr) if v == 1]
        geom = unary_union(polys).simplify(cell_m / 111000) if polys else None
        out.append({
            "id": src.id, "title": src.title, "credit": src.credit, "ref": src.ref,
            "resolution_m": src.resolution_m, "datum": src.datum,
            "outline": shapely.geometry.mapping(geom) if geom is not None and not geom.is_empty else None,
        })
    return out


class Built:
    """Elevations read back from a built `<region>.seabed.pmtiles`: the deepest
    tile there is at a point, at or above a zoom, as the viewer reads them."""

    def __init__(self, path: Path):
        self.r = T.PMTilesReader(path)
        self.cache: dict[tuple[int, int, int], np.ndarray | None] = {}

    def tile(self, z: int, x: int, y: int) -> np.ndarray | None:
        k = (z, x, y)
        if k not in self.cache:
            from PIL import Image

            raw = self.r.get(z, x, y)
            self.cache[k] = None if raw is None else T.from_terrarium(np.asarray(Image.open(io.BytesIO(raw)).convert("RGB")))
        return self.cache[k]

    def at(self, lon: float, lat: float, z: int) -> float:
        """Elevation (m), NaN off the water."""
        for zz in range(min(z, self.r.header["max_zoom"]), self.r.header["min_zoom"] - 1, -1):
            fx, fy = T.tile_xy(lon, lat, zz)
            e = self.tile(zz, int(fx), int(fy))
            if e is not None:
                v = float(e[min(int((fy % 1) * T.TILE), T.TILE - 1), min(int((fx % 1) * T.TILE), T.TILE - 1)])
                return v if v != 0 else float("nan")
        return float("nan")


def model_bed(built: Built, mesh: dict, to_model_datum: float, margin: float, z: int) -> dict:
    """The mesh's triangles where its bed (`depth_m`, positive down on its own
    datum) and the survey's, read at its nodes, differ by more than margin."""
    lon, lat, d = np.asarray(mesh["lon"]), np.asarray(mesh["lat"]), np.asarray(mesh["depth_m"], float)
    survey = np.full(len(lon), np.nan)
    for i in range(len(lon)):
        v = built.at(float(lon[i]), float(lat[i]), z)
        if np.isfinite(v):
            survey[i] = -(v + to_model_datum)  # depth below the model's datum
    feats = []
    for tri in mesh["triangles"]:
        sv, md = survey[list(tri)], d[list(tri)]
        if not np.isfinite(sv).all():
            continue
        diff = float(md.mean() - sv.mean())
        if abs(diff) <= margin:
            continue
        ring = [[round(float(lon[k]), 5), round(float(lat[k]), 5)] for k in (*tri, tri[0])]
        feats.append({"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [ring]},
                      "properties": {"model": round(float(md.mean()), 1), "survey": round(float(sv.mean()), 1), "diff": round(diff, 1)}})
    checked = int(sum(np.isfinite(survey[list(t)]).all() for t in mesh["triangles"]))
    return {"margin_m": margin, "triangles_checked": checked, "type": "FeatureCollection", "features": feats}


def bed(cfg: dict, pmtiles: Path, mesh_path: str) -> dict:
    mesh = json.loads(Path(mesh_path).read_text(encoding="utf-8"))
    mb = cfg["model_bed"]
    out = model_bed(Built(pmtiles), mesh, float(mb["to_model_datum_m"]), float(mb["margin_m"]), int(mb.get("zoom", 13)))
    return dict(out, reach=mb.get("reach", ""), note=mb.get("note", ""), mesh_nodes=len(mesh["lon"]))


# --- The command --------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("out")
    ap.add_argument("--cache", help="downloads and tiles made (default OUT/cache)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--mesh", help="a 2D reach's published geometry (docs/format.md), to set its bed against the survey")
    ap.add_argument("--water", help="the Protomaps build to take the water from (default: the latest)")
    ap.add_argument("--only", choices=["dem", "isobaths", "json", "model_bed"], action="append",
                    help="build only these (default all). model_bed alone needs no sources: it reads OUT's built tiles and seabed.json")
    ap.add_argument("--fetch-only", action="store_true", help="fetch the sources and stop")
    args = ap.parse_args(argv)
    region, out = Path(args.region), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    cache = Path(args.cache) if args.cache else out / "cache"
    cfg = load(region)
    rid = cfg["region_id"]
    only = set(args.only or ["dem", "isobaths", "json"])
    if only == {"model_bed"}:  # against the built tiles only: for a new mesh, on the runner
        if not args.mesh:
            raise SystemExit("--only model_bed needs --mesh")
        p = out / f"{rid}.seabed.json"
        doc = json.loads(p.read_text(encoding="utf-8"))
        doc["model_bed"] = bed(cfg, out / f"{rid}.seabed.pmtiles", args.mesh)
        p.write_text(json.dumps(doc, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        print(f"{p}: {len(doc['model_bed']['features'])} triangles of {doc['model_bed']['triangles_checked']} differ by more than {doc['model_bed']['margin_m']} m", flush=True)
        return 0
    srcs = sources(cfg)
    fetch_sources(srcs, cache, cfg["bbox"])
    if args.fetch_only:
        for s in srcs:
            print(s.id, len(s.paths), "rasters", flush=True)
        return 0
    water_url = args.water or cfg.get("water_build") or latest_build()
    print(f"water from {water_url}", flush=True)
    surf = Surface(cfg, srcs, Water(water_url, cache), cache)
    credit = "; ".join(s.credit for s in srcs)
    meta = {"name": f"{rid} seabed", "attribution": credit, "datum": cfg["datum"], "built": time.strftime("%Y-%m-%d", time.gmtime())}
    sizes = {}
    t0 = time.time()
    if "dem" in only:
        size, counts = build_dem(surf, out, rid, args.workers, dict(meta, encoding="terrarium"))
        sizes["seabed.pmtiles"] = {"MB": round(size / 1e6, 1), "zooms": counts}
        print(f"{rid}.seabed.pmtiles: {size / 1e6:.1f} MB ({time.time() - t0:.0f} s)", flush=True)
    if "isobaths" in only:
        t1 = time.time()
        levels = [float(v) for v in cfg["isobaths"]["depths_m"]]
        zr = tuple(cfg["isobaths"].get("zooms", [7, 14]))
        size = build_isobaths(surf, out, rid, levels, zr, args.workers, meta)
        sizes["isobaths.pmtiles"] = {"MB": round(size / 1e6, 2)}
        print(f"{rid}.isobaths.pmtiles: {size / 1e6:.2f} MB ({time.time() - t1:.0f} s)", flush=True)
    if "json" in only:
        doc = {
            "datum": cfg["datum"], "datum_note": cfg.get("datum_note", ""), "built": meta["built"],
            "water": "OpenStreetMap water, from " + water_url,
            "sources": footprints(srcs, surf.bbox),
            "readout": cfg.get("readout", {}),
        }
        if args.mesh:
            doc["model_bed"] = bed(cfg, out / f"{rid}.seabed.pmtiles", args.mesh)
        p = out / f"{rid}.seabed.json"
        p.write_text(json.dumps(doc, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        sizes["seabed.json"] = {"MB": round(p.stat().st_size / 1e6, 2)}
    (out / f"{rid}.seabed-sizes.json").write_text(json.dumps(sizes, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(sizes), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
