"""Infer conditional wet-count intervals. Never prescribe an inferred outflow."""

import numpy as np
from rebank_inputs import HERE, GEO, sha, read, emit, scene, INITIAL, pins, FIXED
from area_receipt import footprint, fraction
from cell_owner import geometry
from optics216 import visible, APRIL
from storage216 import Storage
from compare import pixel_area


def first_majority(weights, levels):
    """The pixel activates for h strictly above this weighted elevation."""
    if not np.isfinite(levels).all() or len(levels) != weights.shape[1]:
        raise ValueError("Invalid activation surface")
    if not (weights.data >= 0.0).all() or not np.isfinite(weights.data).all():
        raise ValueError("Invalid area")
    a = weights.tocsr()
    count = np.diff(a.indptr)
    result = np.full(a.shape[0], np.inf)
    if not a.nnz:
        return result
    longest = int(count.max())
    if longest > 256:
        raise ValueError("Subdivide very broad footprints")
    for offset in range(0, a.shape[0], 8192):
        stop = min(a.shape[0], offset + 8192)
        n = stop - offset
        group = a[offset:stop]
        count = np.diff(group.indptr)
        which = np.repeat(np.arange(n), count)
        order = np.arange(len(which)) - group.indptr[which]
        head = np.full((n, longest), np.inf)
        w = np.zeros((n, longest))
        head[which, order] = levels[group.indices]
        w[which, order] = group.data
        p = np.argsort(head, axis=1, kind="stable")
        cdf = np.cumsum(np.take_along_axis(w, p, axis=1), axis=1)
        assert not (cdf > 1.00000001).any()
        # A tied level may enter at several adjacent positions. Its entire
        # mass enters at once, so the first strictly larger sum has that level.
        full = cdf[:, -1] > 0.5
        indices = (cdf > 0.5).argmax(axis=1)
        above = p[np.arange(n), indices]
        result[offset:stop][full] = head[np.arange(n), above][full]
    return result


def critical_volume(terrain, h):
    v = np.full(h.shape, np.inf)
    mask = np.isfinite(h)
    index = np.searchsorted(terrain.elevations, h[mask])
    assert np.array_equal(terrain.elevations[index], h[mask])
    v[mask] = terrain.capacity[index]
    return v


def feasible(q, low, high):
    """Wet if candidate rate is strictly less than a pixel's critical rate."""
    if not 0 <= low <= high <= len(q) or np.isnan(q).any() or np.isposinf(q).any():
        raise ValueError("Incompatible support or critical rates")
    measured = np.sort(q[np.isfinite(q)])[::-1]
    out = dict(cells=len(q), minimum=low, maximum=high, reachable=len(measured))
    if low > len(measured):
        return dict(out, reason="insufficient area")
    # Include the lower endpoint (equal critical rate already dries the cell).
    a = float(measured[high]) if high < len(measured) else None
    b = float(measured[low - 1]) if low > 0 else None
    if a is not None and b is not None and a >= b:
        return dict(out, reason="inseparable levels")
    trial = (
        min(0.0, b - 1.0) if a is None and b is not None else (0.0 if a is None else a)
    )
    assert low <= int((q > trial).sum()) <= high
    return dict(
        out,
        lower=a,
        upper=b,
        nonnegative=b is None or b > 0.0,
        nonnegative_lower=max(0.0, a or 0.0) if b is None or b > 0.0 else None,
    )


def permitted(bounds, value):
    return (
        "reason" not in bounds
        and (bounds["lower"] is None or value >= bounds["lower"])
        and (bounds["upper"] is None or value < bounds["upper"])
    )


def intersection(rows):
    if any("reason" in v for v in rows):
        return dict(reason="an individual limit is empty")
    a = max([v["lower"] for v in rows if v["lower"] is not None], default=None)
    b = min([v["upper"] for v in rows if v["upper"] is not None], default=None)
    if a is not None and b is not None and b <= a:
        return dict(reason="empty intersection")
    return dict(lower=a, upper=b, nonnegative=b is None or b > 0.0)


def check():
    from scipy.sparse import csr_matrix

    levels = np.array([2.0, 1.0, 2.0])
    w = csr_matrix(
        [[0.1, 0.5, 0.4], [0.0, 0.8, 0.05], [0.0, 0.2, 0.3], [0.0, 0.0, 0.0]]
    )
    assert np.array_equal(first_majority(w, levels), [2.0, 1.0, np.inf, np.inf])
    rates = np.array([2.0, 2.0, 1.0, -1.0, -np.inf])
    for k in range(6):
        for n in range(k, 6):
            test = feasible(rates, k, n)
            for v in (-3.0, -1.0, 0.0, 0.9, 1.0, 1.5, 2.0, 2.1):
                assert permitted(test, v) == (k <= (rates > v).sum() <= n)
    assert feasible(rates, 1, 1)["reason"] == "inseparable levels"
    assert feasible(rates, 5, 5)["reason"] == "insufficient area"
    assert "reason" in intersection([feasible(rates, 0, 0), feasible(rates, 2, 3)])
    return dict(
        ties=True,
        zero=True,
        negative=True,
        unequal=True,
        strict_threshold=True,
        interval_checks=168,
    )


def run():
    tests = check()
    g = geometry()
    setup = footprint(g)
    active, w, _, _ = setup
    elevations = g["surface"][active]
    terrain = Storage(elevations, np.empty(0), pixel_area)
    h = first_majority(w, elevations).reshape(g["use"].shape)[g["use"]]
    volumes = critical_volume(terrain, h)
    references = read(GEO / "flags.json")
    dry = g["dry"][g["use"]]
    groups = {}
    for s in g["steps"]:
        d = s["target"]
        p = s["training"]
        mode = s["rate"]
        limit = (s["initial_m3"] - volumes) / s["lead_s"]
        model = s["change_m3s"]
        assert abs(sum(terrain.volumes(s["h"])) - s["remaining_m3"]) < 1.0e-4
        drawn, _ = fraction(g, setup, s["h"])
        assert np.array_equal(h < s["h"], drawn > 0.5)
        assert np.array_equal(model < limit, drawn > 0.5)
        subset = groups.setdefault(d, {}).setdefault(p, {})
        if "critical" in subset:
            assert np.array_equal(subset["critical"], limit)
        subset["critical"] = limit
        subset[mode] = model
        assert mode != "jones" or model == FIXED
    rows = {}
    overall = []
    for d, phases in groups.items():
        ok, truth = scene(d)
        screens = dict(
            only=(ok[g["use"]] & dry, np.ones_like(dry), dict(qa=truth[g["use"]]))
        )
        if d in APRIL:
            options, source = visible(d, g["u"], g["v"], dry)
            assert source == references["sources"][d]
            screens.update(options)
        per = rows[d] = {}
        for mask, (valid, agrees, flags) in screens.items():
            methods = per[mask] = {}
            shared = np.full(len(h), np.nan)
            projected = np.zeros(len(h), bool)
            certain = agrees & flags["qa"]
            for p, est in phases.items():
                verify = g["fold"] != p
                q = est["critical"]
                shared[verify] = q[verify]
                projected[verify] = q[verify] > est["volume"]
                selected = valid & verify
                lower = int((selected & certain).sum())
                upper = lower + int((selected & ~agrees).sum())
                output = feasible(q[selected], lower, upper)
                model = {}
                for k in ("volume", "jones"):
                    value = est[k]
                    n = int((q[selected] > value).sum())
                    good = lower <= n <= upper
                    assert good == permitted(output, value)
                    model[k] = dict(count=n, rate=value, compatible=good)
                methods["train_" + str(p)] = dict(limits=output, prediction=model)
            methods["intersection"] = intersection(
                [q["limits"] for q in methods.values()]
            )
            assert not np.isnan(shared).any()
            low = int((valid & certain).sum())
            high = low + int((valid & ~agrees).sum())
            global_fit = feasible(shared[valid], low, high)
            formed = int(projected[valid].sum())
            fixed = int((shared[valid] > FIXED).sum())
            assert permitted(global_fit, FIXED) == (low <= fixed <= high)
            methods["combined"] = dict(
                limits=global_fit,
                fixed=fixed,
                earlier=formed,
                fixed_in=low <= fixed <= high,
                earlier_in=low <= formed <= high,
            )
            if mask == "pair_clear":
                overall.append(global_fit)
    assert len(overall) == 2 and pins() == INITIAL
    return dict(
        targets=rows,
        across=intersection(overall),
        support=sha(HERE / "projection.json"),
        tests=tests,
        endpoint="lower included, upper excluded, null is unbounded",
        units="m3/s",
    )


if __name__ == "__main__":
    result = run()
    for d, k in result["targets"].items():
        for name, r in k.items():
            print(d, name, r["combined"], r["intersection"])
    print("common", result["across"])
    emit(result, "loss")
