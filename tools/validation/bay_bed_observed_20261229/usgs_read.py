"""USGS Profiler metadata check and pressure-referenced profile selection.

The compressed file stays in private scratch. No extraction to disk.
"""

from datetime import datetime
from zipfile import ZipFile

import numpy as np

from acquire import RAW
from observation import checked, iso, stamp

SITES_USGS = ("CM24", "CM31", "TOL")
MONTHS = ("2021-08", "2022-01", "2022-08")


def name(site, quantity):
    assert site in SITES_USGS
    return "Suisun Bay UL ADCP Data/" + site + " " + quantity + ".csv"


def clock(z, site):
    # Published fixed Pacific standard time, independent of daylight saving.
    rows = z.read(name(site, "Timestamp")).decode("ascii").strip().splitlines()
    data = np.array(
        [stamp(datetime.strptime(t, "%d-%b-%Y %H:%M:%S")) + 8 * 60 for t in rows],
        dtype=int,
    )
    assert len(np.unique(data)) == len(data) and (np.diff(data) > 0).all()
    return data


def selects(z, site):
    t = clock(z, site)
    w = np.loadtxt(z.open(name(site, "Ranges")), delimiter=",")
    assert np.allclose(np.diff(w), 0.30, rtol=0, atol=1e-5)
    want = np.zeros(len(t), bool)
    for month in MONTHS:
        dt = t - stamp(month + "-01")
        want |= (dt >= 0) & (dt < 28 * 1440)
    assert (t[want] % 15 == 0).all()

    def restricted(key):
        with z.open(name(site, key)) as stream:
            rows = []
            count = 0
            for count, line in enumerate(stream, start=1):
                if want[count - 1]:
                    rows.append(line)
            assert count == len(t)
        if not rows:
            return None
        return np.loadtxt(rows, delimiter=",")

    depth = restricted("Water Surface")
    along = restricted("Along-Channel Velocity")
    cross = restricted("Cross-Channel Velocity")
    assert along.shape == cross.shape == (want.sum(), len(w)) and depth.shape == (
        want.sum(),
    )
    # Convert to flood-positive, rotating in both directions for heading tests.
    usable = (
        (abs(along) < 6)
        & (abs(cross) < 6)
        & (depth[:, None] > 0)
        & (w[None, :] < 0.85 * depth[:, None])
    )
    fixed = np.where(usable, -along, np.nan)
    lateral = np.where(usable, cross, np.nan)
    info = {
        "first_utc": iso(t[0]),
        "last_utc": iso(t[-1]),
        "n_clock": len(t),
        "irregular": int((np.diff(t) != 15).sum()),
        "bins": len(w),
        "range_bottom_m": w[0],
        "range_step_m": 0.30,
    }
    windows = {}
    for month in MONTHS:
        period = np.arange(stamp(month + "-01"), stamp(month + "-01") + 28 * 1440, 15)
        window = np.isin(t[want], period)
        j = np.searchsorted(period, t[want][window])
        sub = fixed[window]
        # Use a fixed, contiguous section with >=90% valid readings per bin
        # among rows having at least one wet velocity. Publish weak cases.
        active = np.isfinite(sub).any(1)
        rows = int(active.sum())
        a = {"clock_rows": len(j), "total": len(period), "wet_rows": rows}
        info[month] = a
        if rows == 0:
            continue
        support = np.isfinite(sub[active]).mean(0)
        candidates = np.flatnonzero(support >= 0.90)
        if len(candidates) < 5:
            a["reason"] = "fewer than five reliably wet bins"
            continue
        groups = np.split(candidates, np.flatnonzero(np.diff(candidates) > 1) + 1)
        span = max(groups, key=len)
        if len(span) < 5:
            a["reason"] = "fewer than five contiguous wet bins"
            continue
        A = np.full((len(period), len(span)), np.nan)
        B = A.copy()
        A[j] = sub[:, span]
        B[j] = lateral[window][:, span]
        moving = np.full((len(period), 2), np.nan)
        for i, row in zip(j, sub):
            good = np.flatnonzero(np.isfinite(row))
            if len(good) >= 5 and np.diff(good).max() == 1:
                moving[i] = [row[good[:2]].mean(), row[good[-2:]].mean()]
        valid = np.isfinite(A).all(1)
        a.update(
            valid_rows=valid.sum(),
            thickness_bins=len(span),
            range_bottom_m=w[span[0]],
            range_upper_m=w[span[-1]],
            valid_by_fortnight=[int(j.sum()) for j in np.array_split(valid, 2)],
            moving_valid=np.isfinite(moving).all(1).sum(),
            wet_surface_m=np.percentile(depth[window][active], [5, 50, 95]).tolist(),
        )
        windows[month] = (period, A, B, moving)
    return info, windows


def archive():
    checked("observed.zip")
    with ZipFile(RAW / "observed.zip") as z:
        for site in SITES_USGS:
            a, b = selects(z, site)
            yield site, a, b
