"""NASA JPL's OPERA surface-water maps (DSWx), 30 m on the Sentinel-2 (MGRS)
tiles in UTM, through NASA PO.DAAC: DSWx-S1 from Sentinel-1's radar, which
sees through cloud, every few days. A global adapter. Finding passes is open
(NASA's CMR); downloading needs the Earthdata login token
(~/.config/fdmr/earthdata-token).

Of each pass its original classification (layer B01_WTR: 0 not water,
1 open water, 3 inundated vegetation; 250 HAND mask, 251 layover/shadow,
255 no data) over the boxes asked for is kept, a tile per pass in a tile cache
(fdmr_store.tiles): raw `wtr` and `water` (1 for classes 1 or 3, 0 for class 0,
255 for masked or unrecognized classes), the tile's UTM origin, pixel size and zone, the crop's
offset (`row0`, `col0`), the MGRS `tile` and the pass time `t`. When a pass was processed more than once, only the
latest processing is used. Cache version 2 preserves the source URL, product,
processing identifier and original GeoTIFF SHA-256. Older binary-only tiles
cannot recover class 3: readers exclude them and fetch replaces them only after
a successful download. A failed refresh therefore cannot revive old classifications.
Class 0 can include land-cover masking; it is not proof of dry ground.

References: ref:opera_dswx_s1 (references.toml).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
from fdmr_geo import utm
from fdmr_store.tiles import TileCache

from . import cmr, http
from .ecostress import TOKEN_FILE, _download, read_tif
from .units import iso_utc

S1 = "OPERA_L3_DSWX-S1_V1"
CLASSIFICATION_VERSION = 2
NOT_SEEN = 255
PER_RUN = 24  # tiles downloaded per fetch at most, newest first


def search(short_name: str, box: tuple[float, float, float, float], start: int, end: int, client: cmr.Client | None = None) -> list[dict]:
    """Passes over a box: {id, tile, t (acquisition), url of B01_WTR}, the latest
    processing of each tile and acquisition."""
    params = {"short_name": short_name, "bounding_box": ",".join(str(v) for v in box), "sort_key": "-start_date"}
    best: dict[tuple[str, int], dict] = {}
    for e in cmr.search(params, start, end, client):
        url = next((lk["href"] for lk in e.get("links", []) if lk["href"].startswith("https") and lk["href"].endswith("_B01_WTR.tif")), None)
        parts = e["title"].split("_")  # OPERA_L3_DSWx-S1_T10SEG_<acquired>_<processed>_...
        if not url or len(parts) < 6:
            continue
        tile, acquired, processed = parts[3], parts[4], parts[5]
        t = iso_utc(acquired)  # ISO 8601's basic form, 20261125T140000Z
        key = (tile, t)
        if key not in best or processed > best[key]["processed"]:
            best[key] = {"id": f"{tile}_{acquired}", "tile": tile, "t": t, "url": url, "processed": processed}
    return sorted(best.values(), key=lambda g: -g["t"])


def crop_rows_cols(where: dict, shape: tuple[int, int], box: tuple[float, float, float, float]) -> tuple[int, int, int, int] | None:
    """The tile's rows and columns covering a box (west, south, east, north)."""
    w, s, e, n = box
    lons = np.array([w, e, w, e])
    lats = np.array([s, s, n, n])
    x, y = utm(lons, lats, where["zone"])
    c = (np.asarray(x) - where["x0"]) / where["dx"]
    r = (where["y0"] - np.asarray(y)) / where["dx"]
    r0, r1 = max(0, int(np.floor(r.min()))), min(shape[0], int(np.ceil(r.max())) + 1)
    c0, c1 = max(0, int(np.floor(c.min()))), min(shape[1], int(np.ceil(c.max())) + 1)
    return None if r0 >= r1 or c0 >= c1 else (r0, r1, c0, c1)


def classify(wtr: np.ndarray) -> np.ndarray:
    """OPERA's classes to 1 water, 0 not, NOT_SEEN where it could not see."""
    out = np.full(wtr.shape, NOT_SEEN, np.uint8)
    out[wtr == 0] = 0
    out[(wtr == 1) | (wtr == 3)] = 1
    return out


def current_tile(tile: dict) -> bool:
    """Whether a cached tile has recoverable S1 classes and versioned provenance.

    Never infer raw classes from a legacy binary mask. This guard is shared by
    readers and fetch, so a stale summary cannot outlive a failed migration.
    """
    try:
        wtr = np.asarray(tile["wtr"])
        return (int(tile["classification_version"]) == CLASSIFICATION_VERSION
                and str(tile["product"]) == S1
                and bool(str(tile["source_url"]))
                and len(str(tile["source_sha256"])) == 64
                and bool(str(tile["processed"]))
                and wtr.dtype == np.uint8
                and wtr.ndim == 2
                and np.array_equal(tile["water"], classify(wtr)))
    except (KeyError, ValueError, TypeError):
        return False


class OperaAdapter:
    def __init__(self, cache: Path, token: str | None = None, download=_download, client: cmr.Client | None = None) -> None:
        self.tiles = TileCache(cache)
        self.token = token if token is not None else TOKEN_FILE.read_text(encoding="utf-8").strip()
        self.download = download
        self.client = client

    def fetch(self, box: tuple[float, float, float, float], windows: list[tuple[int, int]], per_run: int = PER_RUN,
              short_name: str = S1) -> int:
        """Keep the water over the box from the passes in any of `windows`
        ((start, end) pairs) not yet kept, newest first, at most `per_run`;
        drop kept passes outside every window. Returns how many tiles were kept."""
        if short_name != S1:
            raise ValueError("This adapter classifies only OPERA DSWx-S1 WTR, not HLS or CONF")
        inside = lambda t: any(a <= t <= b for a, b in windows)
        for old in self.tiles.ids():
            try:
                t_old = self.tiles.time(old)
            except (OSError, ValueError, KeyError, TypeError):
                t_old = -1
            if not inside(t_old):
                self.tiles.drop(old)
        todo = [g for a, b in windows for g in search(short_name, box, a, b, self.client)]
        todo = sorted({g["id"]: g for g in todo}.values(), key=lambda g: -g["t"])
        kept = 0
        errors: list[str] = []
        def needs_fetch(g):
            if not self.tiles.has(g["id"]):
                return True
            try:
                old = self.tiles.get(g["id"])
            except (OSError, ValueError, KeyError):
                return True
            return not current_tile(old) or str(old["processed"]) != g["processed"]

        for g in [g for g in todo if needs_fetch(g)][:per_run]:
            try:
                raw = self.download(g["url"], self.token)
                wtr, where = read_tif(raw)
                if wtr.dtype != np.uint8 or wtr.ndim != 2:
                    raise ValueError("Expected the UInt8 two-dimensional S1 WTR layer")
            except Exception as e:  # noqa: BLE001  one tile's failure does not stop the rest; named, tried again next run (#91)
                errors.append(f"{g['id']}: {e}")
                continue
            rc = crop_rows_cols(where, wtr.shape, box)
            if rc is None:
                continue
            r0, r1, c0, c1 = rc
            crop = wtr[r0:r1, c0:c1]
            self.tiles.put(g["id"], wtr=crop, water=classify(crop),
                           classification_version=CLASSIFICATION_VERSION, product=S1,
                           source_url=g["url"], source_sha256=hashlib.sha256(raw).hexdigest(),
                           processed=g["processed"], granule_id=g["id"],
                           t=g["t"], tile=g["tile"], row0=r0, col0=c0, **where)
            kept += 1
        if errors:
            raise http.PartialFetch(kept, errors)
        return kept
