"""Check partial interval energy inside the two September daylight samples."""

from datetime import datetime, timezone
import json
from pathlib import Path
from statistics import fmean
import sys

import rasterio

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from collect import case, parents, digest, get
from driver import emit, read

TESTS = [(18, 1), (336, 3)]


def partial(cache, cycle, end, width, records):
    target = end - width
    idx = cache / f"{cycle:%Y%m%d%H}-{target:03}.surface.idx"
    url, version = records[target, ".idx"]
    lines = get(idx, url, 80000, {"If-Match": version}).decode().splitlines()
    token = f":d={cycle:%Y%m%d%H}:DSWRF:surface:{end - 6}-{target} hour ave fcst:"
    pair = [(a, b) for a, b in zip(lines, lines[1:]) if token in a]
    assert len(pair) == 1
    start, stop = [int(s.split(":")[1]) for s in pair[0]]
    assert 0 < stop - start < 6500000
    base, etag = records[target, ""]
    field = cache / f"{cycle:%Y%m%d%H}-{target:03}-DSWRF.grib"
    where = f"{start}-{stop - 1}"
    data = get(
        field, base, stop - start, {"Range": "bytes=" + where, "If-Match": etag}, where
    )
    assert len(data) == stop - start
    return field, dict(
        url=base,
        sha256=digest(field),
        index_sha256=digest(idx),
        index_row=pair[0][0],
        offset=start,
        bytes=len(data),
        etag=etag,
    )


def validate(path, cycle, end, hours):
    flux, unit = read(path, cycle, end, "DSWRF")
    with rasterio.open(path) as file:
        tags = file.tags(1)
        assert tags["GRIB_SHORT_NAME"] == "0-SFC" and tags["GRIB_PDS_PDTN"] == "8"
        # Template 4.8. Lead offset at field 8, window end in fields 15..20.
        v = list(map(int, tags["GRIB_PDS_TEMPLATE_ASSEMBLED_VALUES"].split()))
        assert v[7] == 1 and v[8] == end - hours
        assert (
            datetime(*v[15:21], tzinfo=timezone.utc).timestamp()
            == cycle.timestamp() + 3600 * end
        )
        assert v[21:24] == [1, 0, 0] and v[25:27] == [1, hours]
    return flux, unit


def compare(folder, live=False):
    _, origin, cycle = case("09-18")
    meta, records = parents(folder, "09-18")
    if live:
        for end, width in TESTS:
            partial(folder, cycle, end, width, records)
        return
    main = json.loads((HERE.parent / "driver.json").read_bytes())
    issued = folder / "driver.json"
    assert digest(issued) == main["driver_sha256"]
    item = main["coverage"]["09-18"]
    assert meta == item["metadata"]
    series = json.loads(issued.read_bytes())["09-18"]
    points = series["points"]
    assert (
        series["origin"] == origin.timestamp() and series["cycle"] == cycle.timestamp()
    )
    assert len(points) == 336
    for h, p in enumerate(points):
        assert (
            p["from_s"] == origin.timestamp() + 3600 * h
            and p["t"] == p["from_s"] + 3600
        )
        assert p["shortwave_wm2"] >= 0
    out = []
    for end, width in TESTS:
        earlier, receipt = partial(folder, cycle, end, width, records)
        before, unit = validate(earlier, cycle, end - width, 6 - width)
        whole = folder / f"{cycle:%Y%m%d%H}-{end:03}-DSWRF.grib"
        original = next(c for c in item["checks"] if c["end_h"] == end)
        assert digest(whole) == original["sha256"]
        after, units = validate(whole, cycle, end, 6)
        assert unit == units
        reference = (6 * after - (6 - width) * before) / width
        assert reference >= 0
        a = int(cycle.timestamp()) + 3600 * (end - width)
        b = a + 3600 * width
        means = []
        for shift in (-3600, 0, 3600):
            selected = [
                p["shortwave_wm2"]
                for p in points
                if a + shift <= p["from_s"] < b + shift
            ]
            assert len(selected) == width
            means.append(fmean(selected))
        error = means[1] - reference
        limit = max(5.0, 0.03 * reference)
        out.append(
            dict(
                partial=receipt,
                whole_block=original["sha256"],
                partial_mean=before,
                whole_mean=after,
                interval_hours=width,
                interval_end_model_h=end,
                unit=unit,
                interval_utc=[
                    datetime.fromtimestamp(t, timezone.utc).isoformat() for t in (a, b)
                ],
                interval_mean=reference,
                driver_mean=means[1],
                difference=error,
                shifted_one_hour_earlier=means[0] - reference,
                shifted_one_hour_later=means[2] - reference,
                tolerance=limit,
                passes=abs(error) <= limit,
            )
        )
    result = dict(
        driver=main["driver_sha256"],
        source=digest(Path(__file__)),
        verified=all(c["passes"] for c in out),
        windows=out,
    )
    emit(
        HERE / "checked.json",
        (json.dumps(result, indent=2, allow_nan=False) + "\n").encode(),
    )
    print(result)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions")
    compare(Path(sys.argv[1]).resolve(), sys.argv[2:] == ["fetch"])
