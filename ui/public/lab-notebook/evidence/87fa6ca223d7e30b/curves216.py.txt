"""Use independently observed occupied area to allocate a hydro-flattened shelf.

The output is an activation map, not a replacement bed surface.
"""

from heapq import heappop, heappush
from collections import defaultdict

import numpy as np
from scipy.ndimage import distance_transform_edt, binary_propagation
from scipy.optimize import isotonic_regression

from banks216 import inputs, majority, score
from geometry216 import relief, geometry, masks
from sources216 import HERE, read, report, digest
from activation216 import upscale


def ranks(training, flat, source):
    valid, y = (np.stack(v) for v in zip(*(r["qa"] for r in training.values())))
    frequency = upscale(((valid & y).sum(axis=0) + 1.0) / (valid.sum(axis=0) + 2))
    near = distance_transform_edt(~source)

    def position(index):
        order = np.full(flat.size, np.inf)
        assert len(index) == int(flat.sum()) and np.unique(index).size == len(index)
        order[index] = (np.arange(len(index)) + 0.5) / len(index)
        grid = order.reshape(flat.shape)
        assert np.array_equal(np.isfinite(grid), flat)
        return grid

    def spread():
        # All tied terrain patches must be visited from a mapped origin.
        # If a separate patch has no internal origin, give it the last ranks.
        # Its only possible connection is over independently wet higher land.
        pending = []
        seen = np.zeros_like(flat)

        def add(i, j):
            if (
                0 <= i < flat.shape[0]
                and 0 <= j < flat.shape[1]
                and flat[i, j]
                and not seen[i, j]
            ):
                seen[i, j] = True
                heappush(pending, (-frequency[i, j], near[i, j], i, j))

        for i, j in zip(*np.where(flat & source)):
            add(i, j)
        order = []
        while pending:
            _, _, i, j = heappop(pending)
            order.append(i * flat.shape[1] + j)
            for a, b in [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]:
                add(a, b)
        external = flat & ~seen
        rest = np.flatnonzero(external)
        return position(np.r_[order, rest].astype(int)), len(rest)

    ix = np.flatnonzero(flat)
    pos = np.lexsort((near[flat], -frequency[flat]))
    dist = np.argsort(near[flat], kind="stable")
    front, unreached = spread()
    return dict(
        distance=position(ix[dist]), frequency=position(ix[pos]), priority=front
    ), unreached


def calibration(training, flat, driver):
    support = majority(flat)
    records = []
    for day, v in sorted(training.items()):
        ok, y = v["qa"]
        n = int((support & ok).sum())
        if n >= 0.65 * support.sum():
            frac = (y & support & ok).sum() / n
            records.append((v[driver], float(frac), day))
    records.sort()
    x = np.asarray([r[0] for r in records])
    y = np.asarray([r[1] for r in records])
    xx, ix, n = np.unique(x, return_inverse=True, return_counts=True)
    yy = isotonic_regression(np.bincount(ix, weights=y) / n, weights=n).x
    assert xx.size >= 2 and np.all(np.diff(yy) >= 0)
    return xx, yy, dict(records=records, knots=list(zip(xx.tolist(), yy.tolist())))


def routes(z, flat, mask, tule, rank, stage, x, xx, yy):
    wet_fraction = float(np.interp(x, xx, yy))
    eligible = rank <= wet_fraction
    # Equivalent to a generalized inverse at the queried argument. Assign
    # no artificial depth to the permanently active or unobserved tails.
    j = np.searchsorted(yy, rank, side="left")
    activation = np.full(z.shape, np.inf)
    activation[j == 0] = -np.inf
    interior = (j > 0) & (j < len(xx))
    idx = j[interior]
    activation[interior] = xx[idx - 1] + (xx[idx] - xx[idx - 1]) * (
        rank[interior] - yy[idx - 1]
    ) / (yy[idx] - yy[idx - 1])
    assert not np.any(
        ((activation <= x) != eligible) & (abs(rank - wet_fraction) > 1.0e-9)
    )
    wet = np.where(flat, eligible, z < stage) & ~mask
    reachable = binary_propagation(tule & wet, mask=wet)
    assert not np.any(reachable & ~wet) and not np.any(reachable & mask)
    assert abs((eligible & flat).sum() - flat.sum() * wet_fraction) <= 0.50001
    return (
        majority(reachable),
        majority(wet),
        dict(fraction=wet_fraction, blocked=int((wet & ~reachable).sum())),
    )


def run():
    data = inputs()
    _, m = masks()
    z = relief()["median"]
    surface = geometry(z, m)[0]
    flat = (np.rint(z * 100) == 389) & np.isfinite(surface)
    prior = read(HERE / "activation.json")
    out = dict(
        plateau=int(flat.sum()),
        qa_footprints=int(majority(flat).sum()),
        prior=digest(HERE / "activation.json"),
        training={},
        days={},
        summary={},
        passes=[],
    )
    for year in ("2017", "2019", "2023"):
        training = {k: v for k, v in data.items() if k[:4] != year}
        testing = {k: v for k, v in data.items() if k[:4] == year}
        assert not set(testing) & set(training) and len(testing) + len(training) == 20
        rank, missed = ranks(training, flat, m["tule"])
        fit = out["training"][year] = dict(outside_fringe=missed)
        for driver in ("stage", "discharge"):
            xx, yy, fit[driver] = calibration(training, flat, driver)
            for day, r in testing.items():
                entry = out["days"].setdefault(day, dict(ambiguity={}, errors={}))
                for tag, map_rank in rank.items():
                    name = driver + "_" + tag
                    for view, delta in [
                        ("qa", 0.0),
                        ("lower", -0.12),
                        ("higher", 0.12),
                    ]:
                        h = r["stage"] + delta
                        x = h if driver == "stage" else r[driver]
                        visible, direct, counts = routes(
                            z, flat, m["barrier"], m["tule"], map_rank, h, x, xx, yy
                        )
                        if not delta:
                            entry["ambiguity"][name] = counts
                        for key, pred in [(name, visible), (name + "_free", direct)]:
                            for obs in (
                                ["qa", "spectral", "buffer"] if not delta else [view]
                            ):
                                op = "qa" if delta else obs
                                s = score(*r[op], pred)
                                baseline = prior["tests"][day]["scores"][obs]
                                assert s[0] == baseline["placed"][0]
                                entry["errors"].setdefault(obs, {})[key] = s[4]
                                for check in (
                                    "connected",
                                    "static",
                                    "placed",
                                    "offset",
                                ):
                                    entry["errors"][obs][check] = baseline[check][4]
    seasons = out["summary"]
    for season in ("2017", "2019", "2023", "high", "low", "all"):
        dates = [
            k
            for k, r in data.items()
            if k.startswith(season)
            or season == "all"
            or (season == "high" and r["discharge"] > 100)
            or (season == "low" and r["discharge"] <= 100)
        ]
        branch = seasons[season] = {}
        for view in ("qa", "spectral", "buffer", "lower", "higher"):
            sums = defaultdict(int)
            n = 0
            for day in dates:
                n += prior["tests"][day]["scores"][view]["placed"][0]
                for arm, e in out["days"][day]["errors"][view].items():
                    sums[arm] += e
            branch[view] = dict(
                n=n,
                wrong=dict(sums),
                rate={k: round(v / n, 6) for k, v in sums.items()},
            )
    for name in seasons["all"]["qa"]["wrong"]:
        if name.endswith("_free") or "_" not in name:
            continue

        def win(s, v, b):
            scores = seasons[s][v]["wrong"]
            return scores[name] < scores[b]

        if (
            all(
                win(s, "qa", b)
                for s in ("2017", "2019", "2023")
                for b in ("placed", "connected", "offset")
            )
            and all(
                win("2023", "spectral", base)
                for base in ("placed", "connected", "offset")
            )
            and all(win(s, "qa", "connected") for s in ("high", "low"))
        ):
            out["passes"].append(name)
    return out


if __name__ == "__main__":
    assert __debug__
    o = run()
    print(o["passes"], o["plateau"], o["qa_footprints"])
    for season, j in o["summary"].items():
        print(
            season,
            [
                round(v * 100, 2)
                for k, v in j["qa"]["rate"].items()
                if not k.endswith("_free")
            ],
        )
    print([k for k in o["summary"]["all"]["qa"]["rate"] if not k.endswith("_free")])
    report(o, "curves")
