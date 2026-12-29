"""Six prespecified station windows with a previously fixed path optimizer."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from functools import lru_cache

import numpy as np
import rasterio
from ax_line import METHODS, fit
from ax_sources import Water, normal, xy
from ax_valid import checks, shifted
from im_masks import THRESHOLDS, quality

from gp_sources import CRS, LABELS, labels, read, records, save


@lru_cache
def archive(year):
    d = records(year)
    assert all(r["status"] == 200 and "oversize" not in r for r, p in d.values())
    return d


def image(site, year):
    q = read("registry")["grids"][site]
    path = archive(year)[f"tile-{site}-{year}"][1]
    with rasterio.open(path) as f:
        assert f.dtypes == ("uint8",) * 4 and f.width == f.height == q["pixels"]
        assert f.crs.to_epsg() == CRS
        np.testing.assert_allclose(list(f.bounds), q["bounds"], rtol=0, atol=1.0e-5)
        t = f.transform
        assert abs(t.b) + abs(t.d) < 1.0e-10 and t.a > 0 and abs(t.a + t.e) < 1.0e-6
        a = f.read()
    assert quality(a)[1]["usable"]
    return a, t


def water(site, year):
    a, t = image(site, year)
    return {h: Water(a, t, h) for h in THRESHOLDS}


def descriptions(site, year):
    meta = archive(year)
    names = json.loads(meta[f"names-{site}-{year}"][1].read_bytes())
    assert not names.get("exceededTransferLimit")
    tokens = sorted({item["attributes"]["Name"] for item in names.get("features", [])})
    dates = []
    for token in tokens:
        try:
            dates.append(
                datetime.strptime(token.split("_")[-2], "%Y%m%d").date().isoformat()
            )
        except (IndexError, ValueError):
            pass
    flights = []
    if year == 2020:
        index = json.loads(meta[f"index-{site}-{year}"][1].read_bytes())
        assert not index.get("exceededTransferLimit")
        for row in index.get("features", []):
            flights.append(
                datetime.fromtimestamp(row["attributes"]["date"] / 1000, UTC)
                .date()
                .isoformat()
            )
    days = sorted(set(dates + flights))
    assert all(d.startswith(str(year)) for d in days)
    a, t = image(site, year)
    return {
        "pixel_m": t.a,
        "quality": quality(a)[1],
        "primary_names": tokens,
        "name_dates": sorted(set(dates)),
        "flight_dates": sorted(set(flights)),
        "days": days,
    }


def describe(year):
    meta = archive(year)
    save(
        "observations-" + str(year),
        {
            "sources": {k: v[0] for k, v in meta.items()},
            "stations": {k: descriptions(k, year) for k in LABELS},
        },
    )


def segment(site):
    k, centers, q = labels(site)
    x = xy(k, q)
    region = read("registry")["grids"][site]
    b = np.array(region["bounds"])
    assert np.min(np.minimum(x - b[:2], b[2:] - x)) >= 80.0
    active = np.min(abs(q[:, None] - centers[None, :]), axis=1) <= 400.0
    vectors = normal(k, q)
    return {
        "labels": q,
        "origin": x,
        "normal": vectors,
        "use": active,
        "corrections": fit(x, vectors, water(site, 2020)),
    }


def train():
    from gp_lock import check

    check()
    describe(2020)
    save("synthetic", checks())
    paths = {name: segment(name) for name in LABELS}
    topology = {
        key: {name: shifted(p, name) for name in METHODS} for key, p in paths.items()
    }
    save("paths", paths)
    save("topology", topology)


if __name__ == "__main__":
    train()
