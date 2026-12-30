"""Only declared overpasses. Later seasons require a separate signed-off method."""

from datetime import datetime
import logging
import sys
from time import sleep
from urllib.parse import urlencode
import numpy as np
from scipy.ndimage import distance_transform_edt
from archives import (
    BASE,
    EXTRA,
    TEST,
    period,
    location,
    digest,
    read,
    capture,
    acquire,
    packet,
    emit,
)
from images216 import FRAME, CROP, BANDS, image

STAC = "https://planetarycomputer.microsoft.com/api/stac/v1/search?"
BOX = "-121.664,38.667,-121.625,38.688"


def catalogue(years):
    items = {}
    src = {}
    for year in years:
        url = STAC + urlencode(
            dict(
                collections="landsat-c2-l2",
                bbox=BOX,
                datetime=f"{year}-01-01T08:00:00Z/{year}-05-31T23:59:59Z",
                limit=100,
            )
        )
        root = location(years)
        raw, receipt = capture(url, root / f"catalog-{year}.json", 9_000_000)
        assert not any(v["rel"] == "next" for v in raw["links"])
        for i in raw["features"]:
            key = i["id"]
            if key[:4] not in ("LC08", "LC09"):
                continue
            assert key[10:16] == "044033"
            t = datetime.fromisoformat(i["properties"]["datetime"])
            assert t.year == year and 1 <= t.month <= 5 and t.tzinfo
            day = t.date().isoformat()
            assert day not in items
            items[day] = i
        src[str(year)] = receipt
    return dict(sorted(items.items())), src


def file(item, years, name):
    return location(years) / (
        item["id"] + ("" if name == "qa_pixel" else "-" + name) + ".npz"
    )


def check_lock(years):
    if tuple(years) == TEST:
        lock = read(BASE / "frozen.json")
        assert lock["training_end"] == "2019-12-31"
        for name, expected in lock["methods"].items():
            assert digest(BASE / name) == expected
        assert lock["verification"] == "2020-2022"


def values(item, years, band):
    check_lock(years)
    p = file(item, years, band)
    with np.load(p, allow_pickle=False) as f:
        a = f["qa"]
        assert a.shape == (181, 181) and a.dtype == np.uint16
        assert f["transform"].tolist() == FRAME["affine"]
    prop = item["assets"][band]
    assert "?" not in prop["href"]
    return a, dict(url=prop["href"], sha256=digest(p))


def qa(item, years):
    data, proof = values(item, years, "qa_pixel")
    clear = (data & 63) == 0
    buffer = distance_transform_edt(np.pad(clear, 1))[1:-1, 1:-1] > 2
    return clear[CROP], buffer[CROP], (data[CROP] & 128) != 0, proof


def targets(item, years):
    ok, buffer, wet, proof = qa(item, years)
    support = ok.copy()
    refs = {"qa_pixel": proof}
    bands = {}
    for name in BANDS:
        a, refs[name] = values(item, years, name)
        if name == "qa_radsat":
            support &= a[CROP] == 0
        else:
            meta = item["assets"][name]["raster:bands"][0]
            assert (
                meta["scale"] == 0.0000275
                and meta["offset"] == -0.2
                and meta["nodata"] == 0
            )
            v = a[CROP].astype(float) * meta["scale"] + meta["offset"]
            support &= (v >= 0) & (v <= 1)
            bands[name] = v
    g, s = bands["green"], bands["swir16"]
    support &= g + s > 0
    contrast = g > s
    return {
        "qa": (ok, wet),
        "spectral": (support, contrast),
        "agreement": (support & buffer & (contrast == wet), wet),
    }, refs


def dates(years):
    items, _ = catalogue(years)
    return [k for k in items if not k.endswith("05-31")]


def pull(years):
    check_lock(years)
    logging.disable(logging.CRITICAL)
    items, _ = catalogue(years)
    for key in dates(years):
        i = items[key]
        try:
            for band in ["qa_pixel", *BANDS]:
                path = file(i, years, band)
                if not path.is_file():
                    assert "fetch" in sys.argv
                    image(i, location(years), band)
                    sleep(0.55)
                if band == "qa_pixel" and qa(i, years)[0].mean() < 0.65:
                    break
        except (OSError, ValueError, AssertionError, RuntimeError) as e:
            print(
                "Stopped", key, type(e).__name__, getattr(e, "code", None), flush=True
            )
            break


def boundaries(years):
    from california import both, ZONES

    check_lock(years)
    items, metadata = catalogue(years)
    records = {}
    for day, item in items.items():
        t = datetime.fromisoformat(item["properties"]["datetime"])
        row = records[day] = dict(item=item["id"], utc=t.isoformat())
        if day.endswith("05-31"):
            row.update(reason="following midnight outside declared month")
            continue
        if not (location(years) / (day + "-joint.json")).exists():
            row.update(reason="station file unavailable")
            continue
        if not file(item, years, "qa_pixel").is_file():
            row.update(reason="QA unavailable")
            continue
        values, row["source"] = packet(day, years)
        row["clock"] = {k: both(t, values, v) for k, v in ZONES.items()}
        visible, buffered, water, row["optical"] = qa(item, years)
        row["clear"] = int(visible.sum())
        if visible.mean() < 0.65:
            row.update(reason="clear fraction")
            continue
        if not all(file(item, years, b).is_file() for b in BANDS):
            row.update(reason="spectral bands unavailable")
            continue
        data, row["sources"] = targets(item, years)
        row["counts"] = {
            k: [int(m.sum()), int((m & wet).sum())] for k, (m, wet) in data.items()
        }
        if not row["clock"]["standard"]["supported"]:
            row.update(reason="stage or flow bracket")
    return dict(period=period(years), catalogue=metadata, records=records)


if __name__ == "__main__":
    years = TEST if "later" in sys.argv else EXTRA
    if "catalogue" in sys.argv:
        rows, _ = catalogue(years)
        print(period(years), len(rows), len(dates(years)))
    elif "stations" in sys.argv:
        acquire(dates(years), years)
    elif "imagery" in sys.argv:
        pull(years)
    else:
        out = boundaries(years)
        print(
            {
                k: (round(r["clock"]["standard"]["discharge"], 1), r["counts"]["qa"])
                for k, r in out["records"].items()
                if "reason" not in r
            }
        )
        emit(out, period(years) + "-sources")
