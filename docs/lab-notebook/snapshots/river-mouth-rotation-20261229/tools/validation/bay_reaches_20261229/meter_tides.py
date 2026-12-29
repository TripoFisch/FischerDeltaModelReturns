"""Clock-matched discharge challenge. Held features are computed at or before launch."""

from pathlib import Path
from datetime import datetime, timezone
import os, sys, json, csv, hashlib
from collections import Counter
import numpy as np
from collect_meters import OUT, SITES
from sherman import HERE, SCR, save
from region_review import TR, csv_rows, CASES
from freeport import center

CHANNEL = {106: "11313405", 144: "11312676", 310: "11337080", 430: "11455420"}
BASIC = [24, 25.81934, 12, 12.4206]
DETAILED = [
    12.4206012,
    12.0,
    12.6583475,
    23.93447,
    25.81934,
    26.86835,
    6.2103006,
    1 / (1 / 12.4206012 + 1 / 12),
    4.1402004,
]
PERIODS = {
    "whole": (0, 336),
    "first": (0, 24),
    "d14": (312, 336),
    "week1": (0, 168),
    "week2": (168, 336),
}
DAY = 96


def read(source):
    data = {}
    flags = Counter()
    ids = set()
    coordinates = set()
    seen = {}
    for item in source:
        b = (OUT / item["file"]).read_bytes()
        assert hashlib.sha256(b).hexdigest() == item["sha256"]
        z = json.loads(b)
        for f in z["features"]:
            d = f["properties"]
            ids.add(d["time_series_id"])
            coordinates.add(tuple(f["geometry"]["coordinates"]))
            k = datetime.fromisoformat(d["time"]).timestamp()
            if d["value"] is None:
                continue
            q = float(d["value"]) * 0.3048**3
            assert abs(q) < 20000
            flags[(d["approval_status"], str(d.get("qualifier")))] += 1
            if d["approval_status"] not in ("Approved", "Provisional"):
                continue
            if k in seen and q != seen[k]:
                raise ValueError("conflicting versions")
            seen[k] = q
            data[int(k)] = (q, not d.get("qualifier"))
    return data, dict(
        count=len(data),
        locations=sorted(coordinates),
        time_series=sorted(ids),
        flags={str(k): v for k, v in flags.items()},
    )


def basis(h, cycles):
    phase = 2 * np.pi * np.outer(h, 1 / np.asarray(cycles))
    return np.c_[np.cos(phase), np.sin(phase)]


def fit(v, h, periods):
    residual = v - center(v)
    usable = np.isfinite(residual)
    if usable.sum() < max(len(periods) * 4, 24):
        return None
    return np.linalg.lstsq(basis(h[usable], periods), residual[usable], rcond=None)[0]


def fit_ok(v):
    idx = np.flatnonzero(np.isfinite(v))
    if len(idx) < 0.90 * len(v) or np.diff(np.r_[-1, idx, len(v)]).max() > 49:
        return False
    return True


def estimates(past, h):
    last = past[-21 * DAY :]
    if not fit_ok(last) or np.isfinite(last[-100:]).sum() < 90:
        raise ValueError("history")
    average = np.nanmean(last[-100:])
    hpast = np.arange(1 - len(past), 1) / 4
    hlast = hpast[-len(last) :]
    f = fit(last, hlast, BASIC)
    if f is None:
        raise ValueError("inadequate complete windows")
    osc = basis(h, BASIC) @ f
    out = dict(
        steady=np.full(len(h), last[np.isfinite(last)][-1]),
        mean=np.full(len(h), average),
        clock21=average + osc,
        fade21=average + osc * np.exp(-h / 168),
    )
    # The final 25 h repeated, with no interpolation across a missing sample.
    if np.isfinite(last[-100:]).all():
        out["repeat"] = np.resize(last[-100:], len(h))
    for days in (28, 60):
        v = past[-days * DAY :]
        if not fit_ok(v):
            continue
        cf = fit(v, hpast[-len(v) :], DETAILED)
        if cf is not None:
            out["astro" + str(days)] = average + basis(h, DETAILED) @ cf
    previous = past[-42 * DAY : -21 * DAY]
    data = {}
    if fit_ok(previous):
        early = fit(previous, hpast[-42 * DAY : -21 * DAY], BASIC)
        y = last - center(last)
        train = (hlast > -14 * 24) & np.isfinite(y)
        if early is not None and train.sum() >= 24:
            a = basis(hlast[train], BASIC) @ early
            b = basis(hlast[train], BASIC) @ f
            positive = float(early @ f) > 0 and np.mean((y[train] - a) ** 2) < np.mean(
                y[train] ** 2
            )
            aa = np.linalg.norm(a)
            bb = np.linalg.norm(b)
            similarity = np.clip(float(a @ b) / max(1e-10, aa * bb), 0, 1)
            ratio = min(aa, bb) / max(1e-10, aa, bb)
            data.update(gate=positive, corr=similarity, ratio=ratio)
            for key, weight in [
                ("sign", float(positive)),
                ("agree", similarity),
                ("ratio", ratio),
            ]:
                out[key] = average + osc * weight
    if fit_ok(past):
        cf = [
            fit(x, u, DETAILED) for x, u in zip(np.split(past, 2), np.split(hpast, 2))
        ]
        if all(k is not None for k in cf):
            out["twice"] = average + basis(h, DETAILED) @ np.mean(cf, axis=0)
    assert all(np.isfinite(v).all() for v in out.values())
    return out, data


def hydraulic(id, c, t, out, data):
    if id not in CHANNEL.values():
        return
    ch = next(k for k, v in CHANNEL.items() if v == id)
    attr = json.loads((TR / "public-flow.json").read_text())[str(ch)]
    assert attr["site"] == id
    with np.load(TR / (c + "-usgs.npz")) as z:
        np.testing.assert_array_equal(t, z["t"])
        archived = z["flow"][:, z["keys"].tolist().index(ch)]
    with np.load(SCR / (c + "-original-water.npz")) as z:
        frac = attr["fraction"]
        flux = z["flux"][:, z["keys"].tolist().index(ch)] @ np.array([1 - frac, frac])
        raw = np.interp(t, z["time"] - 150, flux)
    obs = np.array([data.get(v, [np.nan])[0] for v in t])
    both = np.isfinite(obs + archived)
    change = abs(obs[both] - archived[both])
    # Retain the original comparison, with new downloads for revision checks.
    left = np.maximum(np.arange(len(raw)) - 50, 0)
    right = np.minimum(np.arange(len(raw)) + 50, len(raw))
    total = np.r_[0.0, np.cumsum(raw)]
    slow = (total[right] - total[left]) / (right - left)
    h0 = np.arange(len(raw)) / 4
    slope = np.polyval(np.polyfit(h0, slow, 1), h0)
    osc = out["clock21"] - out["mean"]
    out.update(
        solver=raw,
        filtered=slow,
        line=slope,
        solver_mean=np.full_like(slow, slow.mean()),
        filtered_tide=slow + osc,
        line_tide=slope + osc,
        constant_tide=slow.mean() + osc,
    )
    return dict(
        paired=int(len(change)),
        revised=int((change > 1e-6).sum()),
        peak=float(change.max()) if len(change) else None,
    )


def starts(year):
    if year == 2026:
        for c in CASES:
            start = json.loads((TR / (c + "-control.json")).read_text())["issue"]
            yield c, int(start), 332 if c == "nov19" else 336
    elif year == 2024:
        for m in (3, 5, 7, 9):
            yield (
                "month" + str(m),
                int(datetime(year, m, 1, 8, tzinfo=timezone.utc).timestamp()),
                336,
            )
    else:
        raise ValueError("unsupported test year")


def parts(pred, obs, mask):
    a, b = center(pred), center(obs)
    choose = mask & np.isfinite(a + b)
    if choose.sum() < 24:
        return dict(slow=None, swing=None, cross=None, full=None)
    low = (a - b)[choose]
    high = (pred - obs)[choose] - low
    e = (pred - obs)[choose]
    cross = 2 * (low * high).mean()
    np.testing.assert_allclose(
        (low**2).mean() + (high**2).mean() + cross, (e**2).mean(), rtol=1e-8, atol=1e-6
    )
    return dict(
        slow=np.sqrt((low**2).mean()),
        swing=np.sqrt((high**2).mean()),
        cross=cross,
        full=np.sqrt((e**2).mean()),
    )


def score(key, start, hours, d, details, rows, hyd):
    tp = np.arange(start - 60 * 86400 + 900, start + 1, 900)
    t = start + np.arange(1, 4 * hours + 1) * 900
    assert tp[-1] == start and t[0] > tp[-1]
    h = (t - start) / 3600
    x = np.array([d.get(i, (np.nan, False))[0] for i in tp])
    details.update(start=start, source_count=int(np.isfinite(x).sum()), hours=hours)
    try:
        out, marks = estimates(x, h)
    except ValueError as err:
        details.update(skip=str(err))
        return
    details.update(marks)
    id, c = key.split("-")
    if hyd:
        details["revision"] = hydraulic(id, c, t, out, d)
    details["sha256"] = {
        n: hashlib.sha256(v.astype("<f8").tobytes()).hexdigest() for n, v in out.items()
    }
    for case, lag, scale in [
        ("stable", 0, 1),
        ("clean", 0, 1),
        ("early", -900, 1),
        ("late", 900, 1),
        ("high", 0, 1.03),
        ("low", 0, 0.97),
    ]:
        v = np.array([d.get(int(i + lag), (np.nan, False)) for i in t])
        y = v[:, 0] * scale
        if case == "clean":
            y[v[:, 1] == 0] = np.nan
        if np.isfinite(y).mean() < 0.8:
            continue
        for band, (lo, hi) in PERIODS.items():
            s = (h > lo) & (h <= hi)
            good = s & np.isfinite(y)
            if good.sum() < 0.8 * s.sum():
                continue
            if case != "stable" and band not in ("whole", "d14"):
                continue
            for name, z in out.items():
                e = z[good] - y[good]
                r = dict(
                    site=id,
                    date=c,
                    challenge=case,
                    period=band,
                    n=int(good.sum()),
                    method=name,
                    bias=e.mean(),
                    rmse=np.sqrt(np.mean(e * e)),
                    direction=(z[good] * y[good] > 0).mean(),
                )
                r.update(
                    parts(z, y, good)
                    if case == "stable" and band == "whole"
                    else dict(slow=None, swing=None, cross=None, full=None)
                )
                rows.append(r)


def run(year):
    registry = json.loads(
        (HERE / ("discharge-archive-" + str(year) + ".json")).read_text()
    )
    assert set(SITES) == set(registry)
    rows = []
    details = {}
    for id, info in registry.items():
        try:
            data, meta = read(info["sources"])
        except (KeyError, ValueError) as err:
            details[id] = dict(unavailable=str(err))
            continue
        details[id] = meta
        for c, start, hours in starts(year):
            j = meta[c] = {}
            score(id + "-" + c, start, hours, data, j, rows, year == 2026)
    assert rows
    save("meter-support-" + str(year) + ".json", details)
    csv_rows("meter-score-" + str(year), rows)
    print(year, len(rows), len(set((r["site"], r["date"]) for r in rows)))


if __name__ == "__main__":
    run(int(sys.argv[1]))
