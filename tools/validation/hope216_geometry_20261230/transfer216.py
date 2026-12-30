"""Prediction tests. Issue geometry is held separate from verifying scene masks."""

from functools import lru_cache

import numpy as np
from scipy.ndimage import binary_dilation
import shapely

from boundary216 import geometry_lines
from storage216 import Storage, saddle
from margin import survey_lookup, BOX_ALL, test_metrics
from district import grid, landsat, clip
from compare import (
    ROOT,
    HERE,
    IDS,
    z,
    x,
    y,
    inside,
    pixel_area,
    report,
    back,
    sha,
    imagery,
    scale,
)
from fields import geometry, inputs, read, loss_rates
from forward import fit
from frame import block, tile
from terrain import water


def geometry_only():
    previous = read(HERE / "district.json")
    assert sha(ROOT / "county.geojson") == previous["source_sha256"]
    geo = read(ROOT / "county.geojson")["features"][0]["geometry"]
    district = shapely.geometry.shape(geo)
    masks, sources = geometry_lines(district)
    assert sources == read(HERE / "conservative.json")["lines"]
    extra = clip(district, x, y) & ~water & ~np.isin(grid(x, y), IDS)
    profiles = dict(
        base=np.full(z.shape, np.inf), unrestricted=np.where(extra, z, np.inf)
    )
    for name in ("mapped", "wide"):
        profiles[name] = saddle(z, inside, extra, masks[name])
    curves = {
        k: Storage(z[inside], p[np.isfinite(p)], pixel_area)
        for k, p in profiles.items()
    }
    return district, profiles, curves


def pixels(district):
    u, v = np.meshgrid(
        np.arange(BOX_ALL[0] + 15, BOX_ALL[2], 30),
        np.arange(BOX_ALL[3] - 15, BOX_ALL[1], -30),
    )
    lon, lat = back.transform(u, v)
    ids = grid(lon, lat)
    model = np.isin(ids, IDS)
    member = clip(district, lon, lat)
    a, b, good = survey_lookup(lon, lat)
    core = member & model & good & inside[a, b]
    outer = member & ~model & good & (clip(district, x, y) & ~water)[a, b]
    far = outer & ~binary_dilation(model, np.ones((3, 3), bool))
    use = core | outer
    # Extend the already defined 10x10 checker beyond the original active cells.
    i = np.floor((lon - block.lon0) * scale / block.dx).astype(int)
    j = np.floor((lat - block.lat0) * imagery.KY / block.dx).astype(int)
    fold = (i // 10 + j // 10) % 2
    assert np.array_equal(fold[model], tile[np.searchsorted(IDS, ids[model])])
    groups = {
        name: mask[use]
        for name, mask in [
            ("core", core),
            ("fringe", outer),
            ("far", far),
            ("total", use),
        ]
    }
    return u[use], v[use], use, fold[use], groups


def footprint(u, v):
    @lru_cache(None)
    def sample(du, dv):
        lon, lat = back.transform(u + du, v + dv)
        a, b, good = survey_lookup(lon, lat)
        return a, b, good, np.isin(grid(lon, lat), IDS)

    def observe(pr, h):
        def at(du, dv):
            a, b, good, model = sample(du, dv)
            return good & np.where(model, inside[a, b] & (z[a, b] < h), pr[a, b] < h)

        votes = sum(at(x, y).astype(int) for x in [-10, 0, 10] for y in [-10, 0, 10])
        return dict(
            centre=at(0, 0),
            vote=votes >= 5,
            west=at(-15, 0),
            east=at(15, 0),
            south=at(0, -15),
            north=at(0, 15),
        )

    return observe


def issue_inputs(info, labels, clock):
    model, beds, curve = geometry()
    previous = read(HERE / "shoreline.json")
    for row in previous["rows"]:
        if row["definition"] != "majority":
            continue
        before, issue, target = row["earlier"], row["issue"], row["test"]
        assert clock[before] < clock[issue] < clock[target]
        phase = row["training_half"]
        observed = [
            np.where(tile == phase, labels[day][0], -1) for day in (before, issue)
        ]
        h0, h1, n = fit(beds[0], *observed, phase)
        assert (h1, n) == (row["initial_level_m"], row["n"])
        elapsed = (clock[issue] - clock[before]).total_seconds()
        lead = (clock[target] - clock[issue]).total_seconds()
        q = (
            loss_rates()["jones"][1]
            if row["rate"] == "jones"
            else model.estimate("volume", h0, h1, elapsed)
        )
        assert q == row["loss_m3s"]
        yield dict(
            earlier=before,
            issue=issue,
            target=target,
            rate=row["rate"],
            training=phase,
            q_m3s=q,
            initial_m=h1,
            lead_s=lead,
            initial_m3=curve.volume(h1),
            base_level_m=row["head_m"],
        )


def forecast(steps, profiles, curves):
    for inputs_record in steps:
        desired = max(0.0, inputs_record["q_m3s"]) * inputs_record["lead_s"]
        issue = inputs_record["initial_m"]
        vol = inputs_record["initial_m3"]
        assert abs(curves["base"].volumes(issue)[0] - vol) < 1e-4
        records = {}
        for key, p in profiles.items():
            curve = curves[key]
            extra = curve.volumes(issue)[1]
            for start in ["budget"] if key == "base" else ["budget", "stage"]:
                adjustment = 0.0 if start == "budget" else extra
                supplied = vol + adjustment
                withdrawn = min(supplied, desired)
                target = supplied - withdrawn
                h = curve.level(target)
                if key == "base" and target > 0:
                    assert abs(h - inputs_record["base_level_m"]) < 1e-6
                main, fringe = curve.volumes(h)
                residual = abs(main + fringe + withdrawn - supplied)
                assert residual < 1e-4
                assert h <= issue + 1.0e-8
                records[key + "_" + start] = dict(
                    profile=key,
                    adjustment_m3=adjustment,
                    removed_m3=withdrawn,
                    remaining_m3=target,
                    fringe_m3=fringe,
                    level_m=h,
                    residual_m3=residual,
                )
        yield dict(**inputs_record, curves=records)


def verify():
    district, profiles, curves = geometry_only()
    u, v, use, fold, groups = pixels(district)
    observe = footprint(u, v)
    data, labels, clock = inputs()
    steps = list(forecast(issue_inputs(data, labels, clock), profiles, curves))
    assert len(steps) == 12
    # Define all mass balances before comparison with target pixels.
    records = {
        r["acquisition"][:10]: r
        for r in read(HERE.parent / "new_hope_events_20261230/baseline.json")["earlier"]
    }
    records.update(data["photos"])

    @lru_cache(None)
    def scene(day):
        ok, obs = landsat(day, records[day], BOX_ALL)
        return ok[use], obs[use]

    dry = np.ones_like(fold, bool)
    for day in ("1985-09-26", "1985-11-06"):
        ok, obs = scene(day)
        dry &= ok & ~obs
    scores = {}
    for s in steps:
        ok, truth = scene(s["target"])
        known = ok & dry & (fold != s["training"])
        prev, obs = scene(s["issue"])
        common = known & prev
        summary = scores.setdefault(s["rate"], {}).setdefault(s["target"], {})

        def add(name, y):
            stats = summary.setdefault(name, {})
            for g, m in groups.items():
                r = test_metrics(truth, y, m & (common if name == "hold" else known))
                r["paired_n"] = int(np.sum(m & common))
                d = stats.setdefault(g, {})
                r["paired_error"] = int(np.sum(m & common & (truth != y)))
                for label, value in r.items():
                    if label != "iou":
                        d[label] = d.get(label, 0) + value

        add("hold", obs)
        for key, r in s["curves"].items():
            readings = observe(profiles[r["profile"]], r["level_m"])
            assert r["remaining_m3"] > 0 or all(not a.any() for a in readings.values())
            for k, a in readings.items():
                # Keep shift diagnostics compact. No change to the common support.
                if k in ("centre", "vote") or key in (
                    "base_budget",
                    "mapped_budget",
                    "mapped_stage",
                ):
                    add(key + "_" + k, a)
    return dict(
        steps=steps, groups={k: int(a.sum()) for k, a in groups.items()}, scores=scores
    )


if __name__ == "__main__":
    assert __debug__
    out = verify()
    report(out, HERE / "future.json")
    print(out["groups"])
