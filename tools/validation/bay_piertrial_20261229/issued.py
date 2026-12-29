"""CO-OPS site coordinates sampled directly from the already staged GEFS messages."""

from datetime import timedelta

import numpy as np
from rasterio.io import MemoryFile
from rasterio.windows import Window
from scipy.interpolate import PchipInterpolator

from pier_sources_fixed import (
    COORDS,
    HY,
    SPAWNWORK,
    YEARS,
    digest,
    label,
    raw,
    save,
    start,
    target,
)

H = 3600


def corners(g, x, y):
    base_x = np.floor(x * 2.0) * 0.5
    base_y = np.ceil(y * 2.0) * 0.5
    i, j = g.index(base_x, base_y)
    assert g.xy(i, j) == (base_x, base_y)
    assert g.xy(i + 1, j + 1) == (base_x + 0.5, base_y - 0.5)
    dx, dy = (x - base_x) * 2, (base_y - y) * 2
    assert 0 <= dx <= 1 and 0 <= dy <= 1
    a = g.read(1, window=Window(j, i, 2, 2)).astype(float)
    assert np.isfinite(a).all() and abs(a).max() < 70.0
    u = np.array([1.0 - dy, dy]) @ a @ np.array([1.0 - dx, dx])
    nearest = a[int(dy > 0.5), int(dx > 0.5)]
    return [float(u), float(nearest)], {
        "northwest": [base_x, base_y],
        "dx": dx,
        "dy": dy,
    }


def sample(dt, source, lead):
    q = source["checks"][str(lead)]
    t = int(dt.timestamp())
    issue = t - 18 * H
    assert (
        source["source_issue"] == issue
        and source["start"] == t + 2 * H
        and source["complete"]
    )
    assert q["status"] == "supported" and q["lead"] == lead
    assert all(issue <= q[key]["modified"] <= t for key in ("field", "index"))
    expected = (dt - timedelta(days=1)).strftime("%Y%m%d")
    assert (
        q["url"]
        == f"https://noaa-gefs-pds.s3.amazonaws.com/gefs.{expected}/12/atmos/pgrb2ap5/gec00.t12z.pgrb2a.0p50.f{lead:03d}"
    )
    file = SPAWNWORK / f"air-{t + 2 * H}-{lead}.bin"
    receipt = raw(file.with_suffix(".receipt"))
    assert q["url"] == receipt["url"] and q["range"] == receipt["range"]
    assert file.stat().st_size == q["range"][1] - q["range"][0]
    assert q["field"]["sha256"] == digest(file) == receipt["sha256"]
    assert q["field"]["modified"] == receipt["modified"]
    blob = file.read_bytes()
    assert blob[:4] == b"GRIB" and blob[-4:] == b"7777"
    with MemoryFile(blob) as m, m.open() as g:
        tags = g.tags(1)
        assert g.count == 1 and g.shape == (361, 720) and g.res == (0.5, 0.5)
        assert (
            tags["GRIB_ELEMENT"] == "TMP"
            and tags["GRIB_SHORT_NAME"] == "2-HTGL"
            and tags["GRIB_UNIT"] == "[C]"
        )
        assert (
            int(tags["GRIB_REF_TIME"]) == issue
            and int(tags["GRIB_VALID_TIME"]) == issue + lead * H
        )
        repeat = abs(corners(g, -121.6, 38.05)[0][0] - q["air"])
        assert repeat < 1.0e-4
        pairs = {s: corners(g, *xy) for s, xy in COORDS.items()}
    record = {
        "issue": issue,
        "lead": lead,
        "valid": issue + lead * H,
        "domain_error_C": repeat,
        "name": file.name,
        "url": q["url"],
        "range": q["range"],
        "digest": receipt["sha256"],
        "retrieved": receipt["retrieved"],
        "modified": receipt["modified"],
        "index_modified": q["index"]["modified"],
        "index_digest": q["index"]["sha256"],
    }
    return (
        record,
        {s: v[0] for s, v in pairs.items()},
        {s: v[1] for s, v in pairs.items()},
    )


def piecewise(clock, points):
    x = np.arange(0, 337, 3)
    lookup = dict(zip(clock, points, strict=True))
    filled = points.tolist()
    hours = list(clock)
    for h in range(6, 336, 24):
        # 12 UTC equals 06 UTC plus 18 UTC minus 00 UTC for a pure daily sinusoid.
        filled.append(lookup[h - 6] + lookup[h + 6] - lookup[h - 12])
        hours.append(h)
    order = np.argsort(hours)
    curves = {
        "linear": np.interp(x, clock, points),
        "pchip": PchipInterpolator(clock, points)(x),
        "harmonic": np.interp(x, np.asarray(hours)[order], np.asarray(filled)[order]),
    }
    for v in curves.values():
        assert np.isfinite(v).all() and abs(v).max() < 75.0
        assert np.allclose(v[clock[1:] // 3], points[1:], atol=1.0e-10, rtol=0)
    return curves


def forecast(dt):
    path = HY / f"may-air-{dt.year}.json"
    source = raw(path)[label(dt)[:8]]
    hours = [
        24 * i + h - 18
        for i in range(15)
        for h in (6, 12, 18)
        if -6 <= 24 * i + h - 18 <= 336
    ]
    assert (
        hours[0] == -6
        and hours[1] == 0
        and hours[-1] == 336
        and max(np.diff(hours)) == 12
    )
    observations = []
    all_values = {s: [] for s in COORDS}
    corners = None
    for h in hours:
        record, values, location = sample(dt, source, h + 18)
        if corners is None:
            corners = location
        assert corners == location
        for site, value in values.items():
            all_values[site].append(value)
        observations.append(record)
    cutoff = int(dt.timestamp())
    last = max(max(r["modified"], r["index_modified"]) for r in observations)
    assert last < cutoff and observations[-1]["valid"] == cutoff + 336 * H
    data = {
        "launch": cutoff,
        "source_file": path.name,
        "source_sha": digest(path),
        "geography": corners,
        "receipts": observations,
        "raw_hours": hours,
        "raw_samples": all_values,
        "latest_modified": last,
        "seconds_before_launch": cutoff - last,
        "lead_hours": list(range(0, 337, 3)),
        "curves": {},
    }
    for site, values in all_values.items():
        variants = [piecewise(np.asarray(hours), a) for a in np.asarray(values).T]
        for k in variants[0]:
            data["curves"].setdefault(k, {})[site] = np.column_stack(
                [q[k] for q in variants]
            ).tolist()
    print(
        label(dt),
        len(observations),
        "lead pairs, margin hours",
        (cutoff - last) / 3600,
        flush=True,
    )
    return data


if __name__ == "__main__":
    cases = {label(t): forecast(t) for y in YEARS for t in (start(y), target(y))}
    save("issued", {"coords": COORDS, "cases": cases})
