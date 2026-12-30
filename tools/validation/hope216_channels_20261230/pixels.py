"""Small local Sentinel-2 windows without image resampling or credential storage."""

import logging, sys
from time import sleep

import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.windows import Window
from scipy.ndimage import distance_transform_edt
from inputs import HERE, PRIVATE, digest, emit, read, TRAIN, LATER
from inventory import inventory, BANDS
from metadata import temporary, document
from support import coefficients
from geometry216 import grid as earlier, SHAPE

# Both 10 m and 20 m bands align at these boundaries. A shift of 5 m east
# and 5 m north keeps the footprint count and avoids smoothing a bank.
POSE = Affine(10.0, 0.0, 616400.0, 0.0, -10.0, 4282880.0)
assert (POSE.c - earlier.c, POSE.f - earlier.f) == (5.0, 5.0)
assert SHAPE == (198, 300)


def locked(era):
    assert era in ("first", "later")
    if era == "later":
        fixed = read(HERE / "lock.json")
        assert fixed["later"] == "2020-2023" and fixed["training"] == "through 2019"
        for name, h in fixed["files"].items():
            assert digest(HERE / name) == h


def selected(era):
    locked(era)
    dates = read(HERE / "dates.json")
    records, h = inventory()
    assert read(HERE / "inventory.json") == h
    subset = {}
    for day in dates["selected"]:
        info = dates["observations"][day]
        if info["era"] != era:
            continue
        item = records[day]
        assert item["id"] == info["source"] and int(day[:4]) in (
            TRAIN if era == "first" else LATER
        )
        subset[day] = item
    return subset


def calibration(item):
    body, record = document(item, "product")
    c = coefficients(body)
    k = item["properties"]["s2:processing_baseline"]
    example = read(HERE / "dates.json")["examples"][k]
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


def fine(coarse):
    return np.repeat(np.repeat(coarse, 2, axis=0), 2, axis=1)


def screen(scl):
    assert scl.min() >= 0 and scl.max() <= 11
    ok = np.isin(scl, [4, 5, 6])
    edge = distance_transform_edt(np.pad(ok, 1))[1:-1, 1:-1] > 1.0
    return fine(ok), fine(edge), fine(scl == 6)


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
    info = read(HERE / "dates.json")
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
        source=digest(HERE / "dates.json"),
        era=era,
        pose=list(POSE),
        used=sorted(data),
        receipt=meta,
    ), data


def cases(era):
    evidence, data = inspect(era)
    assert read(HERE / (era + "-images.json")) == evidence
    return data


if __name__ == "__main__":
    era = "later" if "later" in sys.argv else "first"
    if "fetch" in sys.argv:
        acquire(era)
    else:
        meta, data = inspect(era)
        print(era, len(meta["receipt"]), len(data))
        for d, r in meta["receipt"].items():
            print(d, r["group"], r.get("omitted"), r.get("wet"))
        emit(meta, era + "-images")
