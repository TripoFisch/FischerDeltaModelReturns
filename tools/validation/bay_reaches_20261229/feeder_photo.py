"""Photograph and geometry registration for the western supply footprint."""

import sys, json, hashlib, os
from pathlib import Path
import numpy as np
from pyproj import Transformer
from PIL import Image, ImageDraw
from flow_truth import channels
from sherman import SCR, HERE, save
import requests

GROUPS = dict(south=[470, 465, 474], north=[476, 463, 462, 477], wide=[522])
BASE = {
    "naip": "https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer/exportImage",
    "usgs": "https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/export",
}
MAP = Transformer.from_crs(26910, 3857, always_xy=True).transform


def picture(g, keys, name):
    pts = np.array([pt for j in keys for pt in g[j][1].coords])
    xy = np.column_stack(MAP(*pts.T))
    size = 1590
    step = max(np.ptp(xy, axis=0) + 750) / size
    center = (xy.max(0) + xy.min(0)) / 2
    xmin, ymin = center - 0.5 * size * step
    xmax, ymax = center + 0.5 * size * step
    bbox = ",".join(f"{x:.5f}" for x in [xmin, ymin, xmax, ymax])
    return dict(bbox=bbox, step=step, size=size, keys=keys)


def download():
    data = {}
    g = channels()
    for name, keys in GROUPS.items():
        frame = picture(g, keys, name)
        for label, base in BASE.items():
            key = name + "-" + label
            file = SCR / ("wet-" + key + ".jpg")
            q = f"?bbox={frame['bbox']}&bboxSR=3857&imageSR=3857&size={frame['size']},{frame['size']}&format=jpg&f=image"
            try:
                if not file.exists():
                    r = requests.get(base + q, timeout=35)
                    r.raise_for_status()
                    assert (
                        r.content.startswith(b"\xff\xd8") and len(r.content) < 6000000
                    )
                    file.write_bytes(r.content)
                im = Image.open(file)
                assert im.size == (frame["size"],) * 2
                data[key] = dict(
                    **frame,
                    url=base + q,
                    sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                )
            except (AssertionError, requests.RequestException) as e:
                data[key] = dict(**frame, url=base + q, error=type(e).__name__)
            save("west-photo.json", data)
            print(key, data[key].get("error", "ok"), flush=True)


if __name__ == "__main__":
    download()
