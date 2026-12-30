"""Diagnose error floors at fixed visible amount. No oracle enters a prediction."""

from itertools import permutations
import numpy as np
from scipy.optimize import minimize
from rebank_inputs import HERE, GEO, emit, read, sha, scene
from camera_mean import expected
from cell_owner import geometry
from optics216 import visible, APRIL


def bounds(p, y):
    if (
        p.ndim != 1
        or p.shape != y.shape
        or y.dtype != bool
        or not np.isfinite(p).all()
        or not np.all((p >= 0) & (p <= 1))
    ):
        raise ValueError(
            "Bounded predicted share and paired binary observations required"
        )
    n = len(y)
    k = int(y.sum())
    f = float(p.sum())
    permanent = int((p > 0.5).sum())
    errs = int(((p > 0.5) != y).sum())
    miss = abs(k - permanent)
    if not n:
        return dict(n=0)
    # Largest predicted shares to wet labels is optimal as every swap
    # across an inverted pair changes the loss by twice their difference.
    order = np.sort(p)
    perm = float(
        np.square(order[: n - k]).sum() + np.square(1.0 - order[n - k :]).sum()
    )
    # With only total area constrained, equalize the deficit over wet
    # observations or the surplus over dry observations.
    if f < k:
        lower = (k - f) ** 2 / k
    elif f > k:
        lower = (f - k) ** 2 / (n - k)
    else:
        lower = 0.0
    sse = float(np.square(p - y).sum())
    assert -1.0e-8 <= lower <= perm + 1.0e-8 and perm <= sse + 1.0e-8
    assert miss <= errs and (errs - miss) % 2 == 0
    return dict(
        n=n,
        wet=k,
        marked=permanent,
        fraction=f,
        signed=permanent - k,
        wrong=errs,
        count_floor=miss,
        highest_gain=errs - miss,
        square=sse,
        reordered=perm,
        relaxed=lower,
    )


def uncertain(p, truth, agree):
    k = int(truth[agree].sum())
    possible = k + int((~agree).sum())
    above = int((p > 0.5).sum())
    low = max(0, above - possible, k - above)
    return dict(
        n=len(p),
        known=k,
        possible=possible,
        marked=above,
        minimum=low,
        signed_min=above - possible,
        signed_max=above - k,
    )


def checks():
    rng = np.random.default_rng(3388)
    assert bounds(np.array([], float), np.array([], bool)) == dict(n=0)
    reference = 0.0
    for k in range(6):
        y = np.arange(5) < k
        for p in [
            np.zeros(5),
            np.ones(5),
            y.astype(float),
            np.full(5, 0.5),
            rng.random(5),
            rng.random(5),
        ]:
            r = bounds(p, y)
            every = np.array(list(permutations(p)))
            assert r["count_floor"] == int(((every > 0.5) != y).sum(axis=1).min())
            assert (
                abs(r["reordered"] - np.square(every - y).sum(axis=1).min()) < 1.0e-10
            )
            objective = lambda x: float(np.square(x - y).sum())
            exact = minimize(
                objective,
                np.full(len(y), p.mean()),
                method="SLSQP",
                bounds=[(0, 1)] * len(y),
                constraints=[dict(type="eq", fun=lambda x: x.sum() - p.sum())],
                options=dict(ftol=1.0e-11),
            )
            assert exact.success and abs(exact.fun - r["relaxed"]) < 1.0e-8
            reference = max(reference, abs(exact.fun - r["relaxed"]))
    assert (
        uncertain(np.ones(2), np.array([True, False]), np.array([True, False]))[
            "minimum"
        ]
        == 0
    )
    return dict(
        samples=36,
        orderings=120,
        constrained_tolerance=1.0e-8,
        max_difference=reference,
        dry=True,
        wet=True,
        missing=True,
        equality=True,
    )


def run():
    controls = checks()
    g = geometry()
    previous = read(HERE / "combined.json")
    flags = read(GEO / "flags.json")
    modes = {}
    selected = ["center", "symmetric", "area", "cardinal", "independent"]
    for s, views, info in expected(g):
        key = (s["target"], s["rate"])
        stack = modes.setdefault(key, {})
        mask = g["fold"] != s["training"]
        for name in selected:
            stack.setdefault(name, np.full(mask.shape, np.nan))[mask] = views[name][
                mask
            ]
    dry = g["dry"][g["use"]]
    rows = {}
    alternates = {}
    for (target, code), values in modes.items():
        clear, truth = scene(target)
        ok = clear[g["use"]] & dry
        wet = truth[g["use"]]
        plans = rows.setdefault(target, {})[code] = {}
        for name, f in values.items():
            assert np.isfinite(f).all()
            full = bounds(f[ok], wet[ok])
            prior = previous["scores"][code][target][name]["total"]
            assert (full["n"], full["wrong"]) == (prior["n"], prior["wrong"])
            assert abs(full["square"] - prior["square"]) < 1.0e-8
            segments = []
            for zone in ("core", "fringe"):
                for phase in (0, 1):
                    side = ok & g["groups"][zone] & (g["fold"] == phase)
                    segments.append(bounds(f[side], wet[side]))
            part = {
                k: sum(v[k] for v in segments if v["n"])
                for k in ("wrong", "n", "count_floor", "reordered", "relaxed")
            }
            assert all(part[k] >= full[k] - 1.0e-8 for k in part)
            plans[name] = dict(global_support=full, split=part)
        if target not in APRIL:
            continue
        other = alternates.setdefault(target, {})[code] = {}
        options, source = visible(target, g["u"], g["v"], dry)
        assert source == flags["sources"][target]
        for kind, (support, agree, labels) in options.items():
            scores = other[kind] = {}
            for name, f in values.items():
                counts = uncertain(f[support], labels["qa"][support], agree[support])
                stats = {
                    label: bounds(f[support], mask[support])
                    for label, mask in labels.items()
                }
                assert all(
                    r["count_floor"] >= counts["minimum"] for r in stats.values()
                )
                scores[name] = dict(uncertain=counts, methods=stats)
    return dict(
        archive=sha(HERE / "combined.json"),
        controls=controls,
        targets=rows,
        other=alternates,
    )


if __name__ == "__main__":
    result = run()
    for day, methods in result["targets"].items():
        for m, v in methods.items():
            row = v["area"]
            print(day, m, row)
            if day in result["other"]:
                print(
                    "ambiguous",
                    result["other"][day][m]["pair_clear"]["area"]["uncertain"],
                )
    emit(result, "limits")
