"""Compare coarse re-clipping with optically observing a stored bed cell once."""

from functools import lru_cache
import numpy as np

from rebank_inputs import (
    HERE,
    sha,
    read,
    emit,
    geometry_only,
    pixels,
    operators,
    hydrology,
    counter,
    scene,
    DRY,
    INITIAL,
    pins,
)
from compare import back, inside, z, IDS, pixel_area
from terrain import x, y
from margin import survey_lookup
from district import grid


def geometry():
    district, profiles, curves = geometry_only()
    u, v, use, fold, groups = pixels(district)
    groups["far"] &= groups["fringe"]
    dry = use.copy()
    for d in DRY:
        good, water = scene(d)
        dry &= good & ~water
    p = profiles["mapped"]
    apron = np.isfinite(p)
    assert z.shape == inside.shape == p.shape == (800, 1000)
    assert not (apron & inside).any()
    owner = np.isin(grid(x, y), IDS)
    assert (owner[inside]).all() and not owner[apron].any()
    i, j, ok = survey_lookup(x, y)
    assert ok.all() and np.array_equal(
        i, np.broadcast_to(np.arange(800)[:, None], i.shape)
    )
    assert np.array_equal(j, np.broadcast_to(np.arange(1000), i.shape))
    surface = np.where(inside, z, p)
    assert np.array_equal(np.isfinite(surface), inside | apron)
    rows = hydrology(curves["mapped"])
    return dict(
        u=u,
        v=v,
        use=use,
        fold=fold,
        groups=groups,
        dry=dry,
        profile=p,
        surface=surface,
        steps=rows,
    )


def single(g):
    @lru_cache(maxsize=None)
    def raster(dx, dy):
        px, py = back.transform(g["u"] + dx, g["v"] + dy)
        i, j, ok = survey_lookup(px, py)
        occupied = np.isin(grid(px, py), IDS)
        same = inside[i, j] == occupied
        return ok, np.where(ok, g["surface"][i, j], np.inf), same

    def diagnosis(height):
        sample = 0
        lost = 0
        invalid = 0

        def centroid(x0, y0):
            nonlocal sample, lost, invalid
            both = np.zeros(g["u"].shape, int)
            once = both.copy()
            for a in (-10, 0, 10):
                for b in (-10, 0, 10):
                    valid, depth, same = raster(x0 + a, y0 + b)
                    active = depth < height
                    both += active & same
                    once += active
                    sample += int(active.sum())
                    lost += int((active & ~same).sum())
                    invalid += int((~valid).sum())
            return both / 9.0, once / 9.0

        center = centroid(0, 0)
        moves = [centroid(x, y) for x, y in [(-15, 0), (15, 0), (0, -15), (0, 15)]]
        merged = [
            0.5 * value + 0.125 * sum(v[k] for v in moves)
            for k, value in enumerate(center)
        ]
        data = {}
        for probe, (old, new) in [("vote", center), ("symmetric", merged)]:
            assert np.all(old <= new)
            data[probe] = dict(
                changed=int((new != old).sum()),
                increment_m2=float(np.sum(new - old)) * 900.0,
                projected_m2=float(np.sum(new)) * 900.0,
                switches=int(((new > 0.5) != (old > 0.5)).sum()),
            )
        return dict(
            center=center[0],
            once=center[1],
            symmetric=merged[0],
            single_symmetric=merged[1],
        ), dict(support=data, active=sample, removed=lost, invalid=invalid, added=0)

    return diagnosis


def snapshots(g):
    project = operators(g["u"], g["v"])
    render = single(g)
    for step in g["steps"]:
        views, info = render(step["h"])
        old, _ = project(g["profile"], step["h"])
        assert np.array_equal(views["center"], old["vote"])
        assert np.array_equal(views["symmetric"], old["symmetric"])
        area = g["surface"] < step["h"]
        info.update(
            fine_cells=int(area.sum()), planar_m2=float(area.sum() * pixel_area)
        )
        yield step, views, info


def assess(g, provider):
    reference = read(HERE / "baseline.json")
    assert g["steps"] == reference["steps"] and INITIAL == reference["receipts"]
    scopes = g["groups"]
    results = {}
    ledger = []
    for step, views, info in provider:
        rate = step["rate"]
        target = step["target"]
        training = step["training"]
        ledger.append(dict(mode=rate, day=target, training=training, **info))
        ok, water = scene(target)
        mask = (ok & g["dry"])[g["use"]] & (g["fold"] != training)
        output = results.setdefault(rate, {}).setdefault(target, {})
        for name, a in views.items():
            assert np.isfinite(a).all() and a.min() >= 0 and a.max() <= 1
            counter(mask, water[g["use"]], a, scopes, output.setdefault(name, {}))
    for rate, bydate in results.items():
        for target, v in bydate.items():
            for k, name in [("center", "vote"), ("symmetric", "symmetric")]:
                assert reference["scores"][rate][target][name]["mapped"] == v[k]
    assert pins() == INITIAL
    return dict(ledger=ledger, scores=results, baseline=sha(HERE / "baseline.json"))


def gate(r, study, control):
    problems = []
    for rate, h in r["scores"].items():
        for day, b in h.items():
            a = b[control]["total"]
            d = b[study]["total"]
            assert d["n"] == a["n"]
            for k in ("false", "missed", "wrong", "square"):
                better = k in ("wrong", "square") and "-04-" in day
                if d[k] > a[k] or (better and d[k] == a[k]):
                    problems.append([rate, day, k])
    return dict(passed=not problems, failures=problems)


def show(result):
    for mode, days in result["scores"].items():
        for day, views in days.items():
            print(
                mode,
                day,
                [
                    (k, v["total"]["wrong"], round(v["total"]["square"]))
                    for k, v in views.items()
                ],
            )
    print({k: r["passed"] for k, r in result["gates"].items()})


if __name__ == "__main__":
    g = geometry()
    result = assess(g, snapshots(g))
    result["gates"] = {
        k: gate(result, k, o)
        for k, o in [("once", "center"), ("single_symmetric", "symmetric")]
    }
    print(
        "removed",
        [
            (q["day"], q["removed"], q["support"]["vote"]["switches"])
            for q in result["ledger"]
        ],
    )
    show(result)
    emit(result, "owner")
