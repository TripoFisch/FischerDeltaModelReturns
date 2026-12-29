"""Raw selected COG tile ranges. Leave no full satellite scene on disk."""

import json
import re
import tempfile
import time
from datetime import UTC, datetime

import numpy as np
import rasterio
import requests
from rasterio.windows import from_bounds
from tifffile import TiffFile

from wv_common import BANDS, BBOX, CAP, SCR, SOURCE, check, choose, digest, meta, read

LOG = SCR / "ranges.jsonl"


def used():
    count = sum(p.stat().st_size for p in SCR.glob("catalog-*.json"))
    if LOG.exists():
        count += sum(json.loads(t)["bytes"] for t in LOG.read_text().splitlines())
    return count


def get(url, start, stop):
    # Require a successful ranged response for every compressed block.
    size = stop - start
    assert url.startswith(SOURCE) and 0 < size <= 6_000_000 and used() + size + 1 < CAP
    assert 0 <= start < stop <= 1_000_000_000
    time.sleep(0.8)
    headers = {"Range": f"bytes={start}-{stop - 1}", "Accept-Encoding": "identity"}
    with requests.get(
        url, headers=headers, timeout=(10, 50), allow_redirects=False, stream=True
    ) as response:
        response.raise_for_status()
        assert response.status_code == 206
        content = response.headers["Content-Range"]
        match = re.fullmatch("bytes ([0-9]+)-([0-9]+)/([0-9]+)", content)
        assert match and [int(match[i]) for i in (1, 2)] == [start, stop - 1]
        total = int(match[3])
        assert total <= 1_000_000_000 and stop <= total
        raw = response.raw.read(size + 1, decode_content=False)
        assert len(raw) == size
        note = meta(raw) | {
            "range": content,
            "etag": response.headers.get("ETag"),
            "retrieved": datetime.now(UTC).isoformat(),
        }
        with LOG.open("a") as f:
            f.write(json.dumps(note | {"url": url}) + "\n")
        return raw, total, note


def crop(url, name):
    head, total, receipt = get(url, 0, 131072)
    notes = [receipt]
    # Sparse temporary layout leaves unrelated COG blocks unrequested.
    with tempfile.NamedTemporaryFile(suffix=".tif") as f:
        f.write(head)
        f.truncate(total)
        f.flush()
        with TiffFile(f.name) as tif:
            p = tif.pages[0]
            assert p.is_tiled and p.samplesperpixel == 1
            assert p.tilewidth <= 2048 and p.tilelength <= 2048
            tw, th = p.tilewidth, p.tilelength
            cols = (p.imagewidth + tw - 1) // tw
            offsets = p.dataoffsets
            sizes = p.databytecounts
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
            with rasterio.open(f.name) as raster:
                assert raster.crs.to_epsg() == 32610 and raster.count == 1
                w = from_bounds(*BBOX, raster.transform)
                unit = 20 if name == "scl" else 10
                assert raster.transform.a == unit and raster.transform.e == -unit
                assert w.width == w.height == 1600 // unit
                assert w.row_off % 1 == w.col_off % 1 == 0
                i, j = int(w.row_off), int(w.col_off)
                height = int(w.height)
                for row in range(i // th, (i + height - 1) // th + 1):
                    for col in range(j // tw, (j + height - 1) // tw + 1):
                        k = row * cols + col
                        x = offsets[k]
                        value, end, log = get(url, x, x + sizes[k])
                        assert end == total and log["etag"] == receipt["etag"]
                        notes.append(log)
                        f.seek(x)
                        f.write(value)
                f.flush()
            with rasterio.open(f.name) as raster:
                out = raster.read(1, window=w)
                assert out.shape == (height, height)
                affine = list(raster.window_transform(w))
    return out, {
        "href": url,
        "shape": out.shape,
        "dtype": str(out.dtype),
        "affine": affine,
        "ranges": notes,
        "array_sha256": meta(out.tobytes())["sha256"],
    }


def selected():
    plan = read("chosen")
    assert plan == json.loads(json.dumps(choose()))
    for item in plan["chosen"]:
        ident = item["id"]
        assert re.fullmatch("S2[A-D]_10SFJ_[0-9]{8}_[0-9]+_L2A", ident)
        yield item


def execute():
    check()
    for item in selected():
        code = item["id"]
        p = SCR / (code + ".npz")
        doc = p.with_suffix(".receipt")
        if doc.is_file():
            assert digest(p) == json.loads(doc.read_bytes())["sha256"]
            continue
        assert not p.exists()
        bands = {}
        record = {}
        for key in BANDS:
            bands[key], record[key] = crop(item["assets"][key], key)
        np.savez_compressed(p, **bands)
        doc.write_text(
            json.dumps({"id": code, "bands": record, "sha256": digest(p)}, indent=1)
            + "\n"
        )
        print(code, p.stat().st_size, used(), flush=True)


if __name__ == "__main__":
    execute()
