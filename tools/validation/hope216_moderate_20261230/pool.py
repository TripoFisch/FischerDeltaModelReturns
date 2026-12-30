"""Low-flow water occurrence as an observation layer, without hydraulic exchange."""

from collections import Counter
import numpy as np
from scipy.ndimage import distance_transform_edt
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from archives import BASE, TEST, emit, digest
from series import training, recent
from flood import controls
from spatial import survey
from geometry216 import grid, SHAPE, features, masks
from banks216 import majority, score
from wet import stats


def products(rows):
    assert max(rows) < "2020"
    days = [d for d, r in rows.items() if r["discharge"] < 50.0]
    years = sorted(set(d[:4] for d in days))
    assert len(days) >= 8 and len(years) >= 3
    samples = np.array([rows[d]["qa"][0] for d in days], int)
    water = samples * np.array([rows[d]["qa"][1] for d in days], int)
    denom = samples.sum(axis=0)
    freq = water.sum(axis=0) / np.maximum(denom, 1)
    by_year = []
    for year in years:
        take = np.array([d[:4] == year for d in days])
        n = samples[take].sum(axis=0)
        by_year.append((n > 0, water[take].sum(axis=0) / np.maximum(n, 1)))
    nyr = np.stack([v[0] for v in by_year]).sum(axis=0)
    equal = np.stack([v[1] for v in by_year]).sum(axis=0) / np.maximum(1, nyr)
    _, m = masks()
    hydro = majority(m["area"])
    surface = majority(m["surface"])
    out = dict(surface=surface, intersection=surface & hydro, hydro=hydro)
    for name, rate, support in [("days", freq, denom), ("years", equal, nyr)]:
        for choice, criterion in [("majority", rate > 0.5), ("often", rate >= 0.75)]:
            selected = (denom >= 3) & (support >= 3) & criterion
            for label, gate in [("any", True), ("hydro", hydro), ("surface", surface)]:
                wet = selected & gate
                out["_".join((name, choice, label))] = wet
    for key, wet in out.items():
        out[key] = wet & ~majority(m["barrier"])
    return out, days


def sources():
    _, data = features()
    out = {}
    for name in ["flow", "area", "wetlands"]:
        parts = Counter()
        for item in data[name]:
            props = {k.lower(): v for k, v in item["properties"].items()}
            # Restrict the names and classes to features touching this exact grid.
            area = rasterize(
                [(transform_geom(4326, 32610, item["geometry"]), 1)],
                out_shape=SHAPE,
                transform=grid,
                all_touched=True,
                dtype="uint8",
            ).sum()
            if not area:
                continue
            key = (
                str(props.get("ftype", props.get("wetland_type")))
                + " "
                + (props.get("gnis_name") or "unnamed")
            )
            parts[key] += 1
        out[name] = dict(parts)
    return out


def test(rows, proposals):
    view = survey()
    terrain = view["z"]
    distances = 10.0 * distance_transform_edt(~view["channel"])[1::3, 1::3]
    selected = {d: r for d, r in rows.items() if r["discharge"] < 50.0}
    results = {}
    viable = set()
    for op in ("qa", "spectral", "agreement"):
        points = {}
        support = {}
        for day, row in selected.items():
            if op not in row:
                continue
            valid, truth = row[op]
            if valid.mean() < 0.65 or int((valid & truth).sum()) in (0, valid.sum()):
                continue
            original = majority(terrain < row["stage"])
            static = view["static"]
            masks = dict(original=original, static=static, **proposals)
            for name, mask in proposals.items():
                masks[name + "_connected"] = mask | original
            points[day] = {
                k: score(valid, truth, pred)[:4] for k, pred in masks.items()
            }
            bands = {}
            for near, far in zip((-1, 30, 100, 300), (30, 100, 300, np.inf)):
                include = (distances > near) & (distances <= far) & valid
                bands[str(near)] = [
                    int(include.sum()),
                    int((include & truth).sum()),
                    int((include & truth & static).sum()),
                ]
            support[day] = bands
        table = {
            k: [p[k] for p in points.values()] for k in next(iter(points.values()))
        }
        sums = {
            key: np.asarray([a[key] for a in support.values()]).sum(axis=0).tolist()
            for key in next(iter(support.values()))
        }
        pooled = {}
        passed = set()
        for name, rows0 in table.items():
            peers = ("static", "original")
            evaluation = stats(rows0, {base: table[base] for base in peers})
            ok = all(rec["passed"] for rec in evaluation["versus"].values())
            daily = evaluation["annual"] = {}
            for year in sorted(set(d[:4] for d in points)):
                ids = [j for j, d in enumerate(points) if d[:4] == year]

                def counts(arm):
                    a, b, c, d = np.asarray(table[arm])[ids].sum(axis=0).tolist()
                    return [
                        c + d,
                        (b - d) / (b + c),
                        0.5 * ((b - d) / b + 1.0 - c / (a - b)),
                    ]

                current = daily[year] = counts(name)
                for key in peers:
                    ctrl = counts(key)
                    ok &= (
                        current[0] <= ctrl[0]
                        and current[1] >= ctrl[1]
                        and current[2] >= ctrl[2]
                    )
            if ok:
                passed.add(name)
            pooled[name] = evaluation
        if not results:
            viable = passed
        else:
            viable = viable.intersection(passed)
        results[op] = dict(
            n=len(points), bands=sums, estimates=pooled, passing=sorted(passed)
        )
    return dict(eligible=sorted(viable), scores=results)


def run():
    proposals, dates = products(training())
    later = test(recent(TEST, "standard"), proposals)
    final = test(controls(), proposals)
    return dict(
        earlier=dates,
        source=digest(BASE / "wet.json"),
        features=sources(),
        bands=["lower_exclusive_m", "valid", "wet", "wet_in_hydrography"],
        annual=["wrong", "iou", "balanced"],
        alternatives={k: int(v.sum()) for k, v in proposals.items()},
        test=later,
        stress=final,
        supported=sorted(set(later["eligible"]) & set(final["eligible"])),
    )


if __name__ == "__main__":
    out = run()
    print(out["features"], len(out["earlier"]), out["supported"])
    for name in ("test", "stress"):
        print(name, out[name]["eligible"])
        for k, v in out[name]["scores"].items():
            print(k, v["n"], v["bands"])
            print(
                {
                    key: [
                        r["pooled"]["wrong"],
                        round(r["pooled"]["iou"], 3),
                        round(r["pooled"]["balanced"], 3),
                    ]
                    for key, r in v["estimates"].items()
                    if key
                    in (
                        "original",
                        "static",
                        "surface",
                        "intersection",
                        "days_majority_any",
                        "days_majority_hydro",
                        "days_often_any",
                        "years_majority_any",
                        "years_often_any",
                    )
                }
            )
    emit(out, "pool")
