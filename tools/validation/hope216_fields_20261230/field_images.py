"""Sentinel-2 window and pairing code carried forward from the frozen channel study.

Limit archive access to the registered dates and keep the new cache separate.
"""

import logging, sys
import xml.etree.ElementTree as ET
from time import sleep
from urllib.request import urlopen

import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.windows import Window
from field_sources import HERE, PREVIOUS, CACHE as PRIVATE, sha as digest, emit, read
from field_lock import frozen
from pixels import POSE, SHAPE, fine, screen
from inventory import inventory, BANDS
from metadata import temporary
from support import coefficients


def selected(era):
    assert era == "transfer"
    frozen()
    rows = read(HERE / "targets.json")["dates"]
    items, meta = inventory()
    assert meta == read(PREVIOUS / "inventory.json")
    output = {}
    for d, r in rows.items():
        assert r["origin"] == items[d]["id"]
        output[d] = items[d]
    return output


def document(item, key):
    assert key in ("product", "granule")
    path = PRIVATE / (item["id"] + "-" + key + ".xml")
    url = item["assets"][key + "-metadata"]["href"]
    if not path.is_file():
        assert "fetch" in sys.argv
        with urlopen(temporary(url), timeout=15) as stream:
            text = stream.read(2500000)
        assert len(text) < 2500000 and b"sig=" not in text.lower()
        assert b"<!ENTITY" not in text.upper() and b"<!DOCTYPE" not in text.upper()
        ET.fromstring(text)
        with path.open("xb") as f:
            f.write(text)
        sleep(0.45)
    return ET.fromstring(path.read_bytes()), dict(url=url, sha256=digest(path))


def calibration(item):
    body, record = document(item, "product")
    c = coefficients(body)
    k = item["properties"]["s2:processing_baseline"]
    example = read(PREVIOUS / "dates.json")["examples"][k]
    assert example["offset"] is not None and all(c[p] == example[p] for p in c)
    return c, record


def filename(item, band):
    return PRIVATE / (item["id"] + "-" + band + ".npz")


def window(item, band):
    target = filename(item, band)
    asset = item["assets"][band]
    assert asset["type"].endswith("cloud-optimized")
    factor = (10 if band == "B04" else BANDS[band]) // 10
    assert factor in (1, 2)
    local = POSE * Affine.scale(factor)
    expected = Affine(*asset["proj:transform"])
    j, i = (~expected) * (local.c, local.f)
    assert i == int(i) and j == int(j)
    rows, cols = (k // factor for k in SHAPE)
    win = Window(int(j), int(i), cols, rows)
    url = asset["href"]
    if not target.is_file():
        signed = temporary(url)
        with (
            rasterio.Env(
                GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                GDAL_HTTP_CONNECTTIMEOUT=8,
                GDAL_HTTP_TIMEOUT=18,
                GDAL_HTTP_MAX_RETRY=0,
                GDAL_CACHEMAX=64000000,
            ),
            rasterio.open("/vsicurl/" + signed) as src,
        ):
            assert (
                src.crs.to_epsg() == 32610
                and src.transform == expected
                and src.count == 1
            )
            assert max(src.block_shapes[0]) <= 1024 and src.nodata in (None, 0.0)
            assert src.window_transform(win) == local
            data = src.read(1, window=win)
            assert data.shape == (rows, cols)
            assert (
                data.dtype in (np.uint8, np.uint16)
                if band == "SCL"
                else data.dtype == np.uint16
            )
            with target.open("xb") as stream:
                np.savez_compressed(
                    stream,
                    values=data,
                    transform=np.array(local),
                    nodata=0.0,
                    window=np.array([i, j]),
                    band=band,
                    epsg=32610,
                )
        sleep(0.55)
    with np.load(target, allow_pickle=False) as f:
        assert (
            np.array_equal(f["transform"], local)
            and f["epsg"] == 32610
            and f["band"] == band
        )
        assert np.array_equal(f["window"], [i, j]) and f["nodata"] == 0.0
        data = f["values"]
        assert data.shape == (rows, cols)
    return data, dict(
        sha256=digest(target), url=url, shape=list(data.shape), dtype=str(data.dtype)
    )


def acquire(era):
    logging.disable(logging.CRITICAL)
    items = selected(era)
    for day, item in items.items():
        try:
            calibration(item)
            mask, _ = window(item, "SCL")
            if screen(mask)[0].mean() >= 0.65:
                for band in ("B03", "B08", "B11"):
                    window(item, band)
            print(day, "ok", flush=True)
        except (
            OSError,
            AssertionError,
            RuntimeError,
            ValueError,
            KeyError,
            FileNotFoundError,
        ) as exc:
            print(day, type(exc).__name__, getattr(exc, "code", None), flush=True)
            break


def inspect(era):
    info = read(PREVIOUS / "dates.json")
    selected_items = selected(era)
    meta = {}
    data = {}
    for day, item in selected_items.items():
        source = info["observations"][day]
        row = meta[day] = dict(identifier=item["id"], group=source["class"], bands={})
        if not filename(item, "SCL").is_file():
            row["omitted"] = "unavailable primary scene classification"
            continue
        calibration0, row["product"] = calibration(item)
        arr, row["bands"]["SCL"] = window(item, "SCL")
        valid, edge, water = screen(arr)
        row["valid"] = int(valid.sum())
        if valid.mean() < 0.65:
            row["omitted"] = "scene classification support"
            continue
        if not all(filename(item, name).is_file() for name in BANDS):
            row["omitted"] = "incomplete bands"
            continue
        controls = {}
        values = {}
        joint = valid.copy()
        for key in ("B03", "B08", "B11"):
            raw, row["bands"][key] = window(item, key)
            if key == "B11":
                raw = fine(raw)
            v = (raw.astype(float) + calibration0["offset"]) / calibration0["scale"]
            joint &= (raw > 0) & (v >= 0) & (v <= 1)
            values[key] = v
            controls[key] = raw
        g, n, s = (values[k] for k in ("B03", "B08", "B11"))
        joint &= (g + n > 0) & (g + s > 0)
        for key in ("B08", "B11"):
            assert np.array_equal(g > values[key], controls["B03"] > controls[key])
        row["joint"] = int(joint.sum())
        if joint.mean() < 0.65:
            row["omitted"] = "paired optical support"
            continue
        labels = dict(green_nir=g > n, green_swir=g > s, scene=water)
        matches = (
            edge
            & joint
            & (labels["green_nir"] == labels["green_swir"])
            & (labels["green_nir"] == water)
        )
        row["wet"] = {k: int((v & joint).sum()) for k, v in labels.items()}
        row["agreement_valid"] = int(matches.sum())
        record = dict(
            stage=source["standard"]["stage"],
            discharge=source["standard"]["discharge"],
            clock=source,
            labels={k: (joint, v) for k, v in labels.items()},
            bands=values,
            agreement=matches,
        )
        data[day] = record
    return dict(
        source=digest(PREVIOUS / "dates.json"),
        era=era,
        pose=list(POSE),
        used=sorted(data),
        receipt=meta,
    ), data


def cases():
    info, data = inspect("transfer")
    assert info == read(HERE / "support.json")
    return data


if __name__ == "__main__":
    if "fetch" in sys.argv:
        acquire("transfer")
    else:
        meta, data = inspect("transfer")
        print(len(meta["receipt"]), len(data))
        for d, v in meta["receipt"].items():
            print(d, v.get("omitted"), v.get("joint"))
        emit(meta, "support")
