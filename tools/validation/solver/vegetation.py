"""A flooded island's mapped vegetation cover, from a classified map: a
GeoTIFF of land-cover classes on a UTM grid, such as UC Davis CSTARS's
maps of the Delta from airborne imaging spectroscopy (ref:khanna2025delta).

The map's pixels are counted in square bins over the area of a measured bed
(bathymetry.py's output for the same place): in each bin, the share of the
water's surface (the pixels of the `--of` classes) that is the type's class.
The bins' centres are turned to longitude and latitude (fdmr_geo, Karney
2011). The result is read by fdmr_plugins.flooded.cover_from_bins.

usage: vegetation.py NAME TIF BED_JSON OUT_JSON --reference KEY --type TYPE --class N --of N,N,...
e.g.   vegetation.py franks_tract D202107_class_v7cls11_oldmsk.tif regions/sf-bay-delta/bathymetry/franks_tract.json \\
           regions/sf-bay-delta/vegetation/franks_tract.json --reference khanna2025delta --type sav --class 3 --of 2,3,5,6,7,10
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import tifffile

from fdmr_geo import lonlat_from_utm, utm


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("tif", type=Path)
    ap.add_argument("bed", type=Path, help="the place's measured bed (bathymetry.py), whose extent is mapped")
    ap.add_argument("out", type=Path)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--type", required=True, help="the vegetation type the class is")
    ap.add_argument("--class", dest="cls", type=int, required=True, help="the map's pixel value for the type")
    ap.add_argument("--of", required=True, help="the pixel values that make the water's surface, comma separated")
    ap.add_argument("--bin", type=float, default=50.0, help="bin size, m")
    ap.add_argument("--margin", type=float, default=200.0, help="m mapped beyond the bed's extent")
    a = ap.parse_args()
    of = [int(x) for x in a.of.split(",")]
    if a.cls not in of:
        raise SystemExit("the type's class must be one of the water's surface")

    with tifffile.TiffFile(a.tif) as t:
        page = t.pages[0]
        scale = page.tags["ModelPixelScaleTag"].value
        tie = page.tags["ModelTiepointTag"].value
        geo = page.tags["GeoKeyDirectoryTag"].value
    keys = {geo[i]: geo[i + 3] for i in range(4, len(geo), 4)}
    epsg = keys.get(3072)  # ProjectedCSTypeGeoKey: 326zz is WGS84 UTM zone zz north
    if not epsg or not 32601 <= epsg <= 32660:
        raise SystemExit(f"not a northern WGS84 UTM map (EPSG {epsg})")
    zone = epsg - 32600
    px, x0, y0 = scale[0], tie[3], tie[4]  # the top-left corner of the top-left pixel
    img = tifffile.memmap(a.tif)

    bed = json.loads(a.bed.read_text(encoding="utf-8"))
    lon, lat = np.array([b[0] for b in bed["bins"]]), np.array([b[1] for b in bed["bins"]])
    e, n = utm(lon, lat, zone)
    e0, e1 = (np.floor((e.min() - a.margin) / a.bin) * a.bin, np.ceil((e.max() + a.margin) / a.bin) * a.bin)
    n0, n1 = (np.floor((n.min() - a.margin) / a.bin) * a.bin, np.ceil((n.max() + a.margin) / a.bin) * a.bin)
    c0, c1 = int((e0 - x0) / px), int((e1 - x0) / px)
    r0, r1 = int((y0 - n1) / px), int((y0 - n0) / px)
    win = np.asarray(img[r0:r1, c0:c1])
    # Each pixel's bin, by its centre.
    pe = x0 + (np.arange(c0, c1) + 0.5) * px
    pn = y0 - (np.arange(r0, r1) + 0.5) * px
    bi = ((pe - e0) // a.bin).astype(int)
    bj = ((pn - n0) // a.bin).astype(int)
    nbx, nby = int((e1 - e0) / a.bin), int((n1 - n0) / a.bin)
    flat = (bj[:, None] * nbx + bi[None, :]).ravel()
    vals = win.ravel()
    surface = np.isin(vals, of)
    total = np.bincount(flat[surface], minlength=nbx * nby)
    typed = np.bincount(flat[vals == a.cls], minlength=nbx * nby)
    keep = np.nonzero(total)[0]
    ce = e0 + (keep % nbx + 0.5) * a.bin
    cn = n0 + (keep // nbx + 0.5) * a.bin
    blon, blat = lonlat_from_utm(ce, cn, zone)
    bins = [[round(float(x), 6), round(float(y), 6), round(float(typed[k] / total[k]), 4), int(total[k])]
            for x, y, k in zip(blon, blat, keep)]
    share = float(typed[keep].sum() / total[keep].sum())
    out = {
        "name": a.name, "source": a.tif.name, "reference": a.reference, "type": a.type,
        "class": a.cls, "of": of, "pixel_m": px, "bin_m": a.bin, "crs": f"EPSG:{epsg}",
        "columns": ["lon", "lat", "cover", "pixels"], "bins": bins,
    }
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"{a.name}: {len(bins)} bins of {a.bin:g} m; {a.type} {share:.1%} of the water's surface "
          f"({int(typed[keep].sum())} of {int(total[keep].sum())} pixels of {px:g} m)")


if __name__ == "__main__":
    main()
