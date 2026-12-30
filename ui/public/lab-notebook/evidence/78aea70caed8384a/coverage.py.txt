"""Resolve older TNM metadata, query window support and tabulate the matched profile."""

from xml.etree import ElementTree as ET

import numpy as np
from rasterio.windows import from_bounds
from pyproj import Transformer
from windows import setup, open_source, files
from windows import ROOT, EAST, WEST, SOUTH, NORTH, POS, noaa
from surveys import read


def xmlpath(name, url):
    prefix = url.split("/TIFF/")[0] + "/metadata/"
    suffix = "_meta.xml" if "Sacramento" in name else ".xml"
    return prefix + name + suffix


def fetch():
    for name, item in files().items():
        url = item["downloadURL"]
        tree = ET.fromstring(read(xmlpath(name, url), name + ".xml"))
        print(
            name,
            [
                (e.tag, e.text)
                for e in tree.iter()
                if e.tag in ("begdate", "enddate", "altunits")
            ][:6],
        )
        if (ROOT / (name + ".npz")).is_file():
            continue
        with setup(), open_source(url) as src:
            west = max(WEST, src.bounds.left)
            east = min(EAST, src.bounds.right)
            south = max(SOUTH, src.bounds.bottom)
            north = min(NORTH, src.bounds.top)
            assert src.res == (1, 1) and src.crs.to_epsg() == 26910
            if not src.overviews(1):
                continue
            w = from_bounds(west, south, east, north, src.transform)
            z = src.read(1, window=w, out_shape=(60, 60), masked=True).filled(np.nan)
            print(
                "overview support",
                np.isfinite(z).sum(),
                z.size,
                src.overviews(1),
                flush=True,
            )
            with (ROOT / (name + ".npz")).open("xb") as f:
                np.savez(f, z=z, window=np.asarray([west, south, east, north]))
    for i, url in enumerate(
        [next(noaa())]
        + [v["downloadURL"] for name, v in files().items() if "y424" in name]
    ):
        dest = ROOT / f"north{i}.npz"
        if dest.exists():
            continue
        with setup(), open_source(url) as src:
            crs = 3717 if i == 0 else 26910
            assert src.crs.to_epsg() == crs
            x, y = Transformer.from_crs(4326, crs, always_xy=True).transform(*POS)
            w = (
                from_bounds(x - 720, y + 140, x + 30, y + 240, src.transform)
                .round_offsets()
                .round_lengths()
            )
            z = src.read(1, window=w, boundless=True, masked=True).filled(np.nan)
            print("north edge", i, np.isfinite(z).sum(), z.size)
            with dest.open("xb") as f:
                np.savez_compressed(
                    f,
                    z=z,
                    transform=np.asarray(src.window_transform(w)[:6]),
                    crs=crs,
                    url=url,
                )


if __name__ == "__main__":
    fetch()
