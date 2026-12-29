"""Return the geographically chosen pressure samples to the earlier seasons."""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
from atmos import ALTERNATE, DATES
from rasterio.io import MemoryFile
from support_strait import dump, number, timestamp

from archive_shelf import LEADS, LEVELS, ST, H, sha
from offshore import paths
from shelf_fronts import DECAY, departures, distances
from shelf_scores import evaluate_panel

OLDER = Path(os.environ["STRAIT"])
DATA = Path(os.environ["RESEARCH"]) / "build/strait"
SURVIVE = [s for s in LEVELS if s != "9414290"]
CASES = (
    ("original", "control", 0, 24),
    ("original", "full", 0, 24),
    ("original", "short", 0, 6),
    ("connected", "connected", 0, 24),
    ("connected", "connected_wave", 3, 24),
    ("outer", "outer", 0, 24),
    ("outer", "wave", 3, 24),
    ("outer", "reverse", -3, 24),
    ("outer", "slower", 1.5, 24),
    ("outer", "fast", 0, 6),
)


def weather(day, points, ledger):
    earlier = json.loads((OLDER / ("weather-" + day + ".json")).read_bytes())
    origin = timestamp(day) + 9 * H
    name = day + "-pressure"
    raw = (DATA / "raw" / name).read_bytes()
    assert sha(raw) == ledger[name]["sha256"]
    hist = np.full(72, np.nan)
    hours = [[] for _ in hist]
    for row in json.loads(raw)["data"]:
        t = timestamp(row["t"])
        assert origin - 73 * H < t <= origin - H
        if row["f"] == "0,0,0" and np.isfinite(v := number(row["v"])):
            hours[72 - (origin - t) // H].append(v * 100.0)
    for j, x in enumerate(hours):
        if len(x) >= 8:
            hist[j] = np.mean(x)
    keep = hist[np.isfinite(hist)]
    assert len(keep) >= 58 and len(keep) == earlier["earlier"]["hours"]
    np.testing.assert_allclose(
        keep.mean(), earlier["earlier"]["mean_pa"], atol=1e-9, rtol=0
    )
    np.testing.assert_allclose(
        keep[-1], earlier["earlier"]["recent_pa"], atol=1e-9, rtol=0
    )
    fields = []
    for lead, observed in zip(LEADS, earlier["fields"], strict=True):
        assert observed["lead"] == lead and observed["eligible"]
        assert observed["latest_timestamp"] <= origin
        key = day + "-" + str(lead)
        for suffix in ("idx", "p"):
            record = ledger[key + "-" + suffix]
            blob = (DATA / "pressure" / (key + "-" + suffix)).read_bytes()
            assert sha(blob) == record["sha256"] and record["modified"] <= origin
        with MemoryFile(blob) as m, m.open() as g:
            tags = g.tags(1)
            assert (
                g.count == 1
                and tags["GRIB_ELEMENT"] == "PRMSL"
                and tags["GRIB_UNIT"] == "[Pa]"
            )
            assert int(tags["GRIB_REF_TIME"].split()[0]) == timestamp(day)
            assert int(tags["GRIB_VALID_TIME"].split()[0]) == timestamp(day) + lead * H
            grid = [(x + 360 if g.bounds.left >= -1 else x, y) for x, y in points]
            for lon, lat in grid:
                assert np.allclose(g.xy(*g.index(lon, lat)), [lon, lat])
            p = np.asarray(list(g.sample(grid)))[:, 0]
            np.testing.assert_equal(p[6], observed["pressure"][0])
            assert np.all((p > 85000) & (p < 110000))
            fields.append(p)
    xx = np.arange(9, 346)
    hourly = np.column_stack([np.interp(xx, LEADS, f) for f in np.array(fields).T])
    return hourly, hist


def force(cells, prior, gap):
    previous = prior[: 73 - gap]
    earlier = previous[np.isfinite(previous)]
    assert len(earlier) >= 58
    response = {}
    for route, name, speed, tau in CASES:
        x, p = cells[route]
        r = departures(distances(x), p, earlier[-1], earlier.mean(), speed, tau)[:, 6]
        response[name] = r if name == "full" else r * DECAY
    return response


def compute(sample, years, met, path, gap):
    series = np.load(DATA / f"outage-{sample}-{gap}.npz")
    t = [timestamp(day) + 9 * H for day in years]
    j = np.searchsorted(series["origins"], t)
    np.testing.assert_array_equal(series["origins"][j], t)
    q = series["long"][j]
    valid = series["valid"][j]
    masks = valid[:, [LEVELS.index(k) for k in SURVIVE]].all(1)
    model = {"plain": q}
    for i, d in enumerate(years):
        p, prior = met[d]
        cells = {
            k: (pts, p[:, 9 * b : 9 * b + 9]) for b, (k, pts) in enumerate(path.items())
        }
        for k, r in force(cells, prior, gap).items():
            if k not in model:
                model[k] = np.empty_like(q)
            model[k][i] = q[i] + r[:, None]
    for v in model.values():
        np.testing.assert_array_equal(np.isfinite(v).all(1), valid)
    return model, series["obs"][j], series["raw"][j], masks, valid


def check(year, dates, keep, pred, y):
    # Reproduce the earlier six-site score even if an individual short band
    # has fewer than four starts. No new pass can use that short band.
    from score_strait import BANDS, panel

    reference = json.loads((OLDER / f"weight-total-{year}.json").read_bytes())["six"]
    assert reference["issues"] == np.asarray(dates)[keep].tolist()
    j = [LEVELS.index(k) for k in SURVIVE]
    p = {k: v[keep][:, :, j] for k, v in pred.items()}
    scored = panel(y[keep][:, :, j], p, BANDS, SURVIVE)
    errors = []
    for key, item in scored.items():
        names = {"control": "exponential", "plain": "control", "full": "slow"}
        for label, q in names.items():
            original = reference["results"][key]["models"][q]["rmse"]
            errors.extend(
                abs(np.array(item["models"][label]["rmse"]) - original).tolist()
            )
    assert max(errors) < 1e-10
    return max(errors)


def run(year, met, path):
    sample = "develop" if year == 2023 else "transfer"
    dates = sorted(d for d in met if int(d[:4]) == year)
    study = {"dates": dates}
    for gap in (1, 5):
        pred, y, raw, keep, valid = compute(sample, dates, met, path, gap)
        methods = {k: v[keep] for k, v in pred.items()}
        result = {"launches": np.array(dates)[keep].tolist(), "valid": valid.tolist()}
        if gap == 1:
            result["max_score_deviation_m"] = check(year, dates, keep, pred, y)
            result["independent"] = evaluate_panel(y, pred, LEVELS, daily=False)
            result["simultaneous"] = evaluate_panel(
                y[keep], methods, SURVIVE, shared=True, daily=False
            )
            result["finite"] = evaluate_panel(raw[keep], methods, SURVIVE, daily=False)
        result["six"] = evaluate_panel(y[keep], methods, SURVIVE, daily=False)
        study[str(gap)] = result
        np.savez_compressed(
            ST / f"back-{year}-{gap}.npz", dates=np.array(dates), keep=keep, **pred
        )
        m = result["six"]["bands"]["whole"]["metrics"]["models"]
        print(
            year,
            gap,
            len(result["launches"]),
            {k: round(100 * float(v["equal_rmse"]), 3) for k, v in m.items()},
        )
    dump("return-" + str(year), study)


def main():
    old = json.loads((OLDER / "supplement.json").read_bytes())
    ledger = {x["name"]: x for x in old["observations"] + old["atmosphere"]}
    path = paths()
    assert list(path) == ["original", "connected", "outer"]
    points = np.vstack(list(path.values()))
    met = {d: weather(d, points, ledger) for d in sorted(DATES + ALTERNATE)}
    np.savez_compressed(
        ST / "return-pressure.npz",
        days=np.array(list(met)),
        points=points,
        met=np.stack([p for p, q in met.values()]),
        prior=np.stack([q for p, q in met.values()]),
    )
    for year in (2023, 2024):
        run(year, met, path)


if __name__ == "__main__":
    main()
