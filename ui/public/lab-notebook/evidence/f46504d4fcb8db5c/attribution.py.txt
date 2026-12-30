"""Do the gains require labeling each source trajectory with the correct site?"""

import sys
from itertools import permutations
from pathlib import Path

import numpy as np
from coherent import DAY, panel, prior
from inputs import KEYS, SITES, database, load, readings, save
from kinship import predict as kinship
from kinship import water, window
from score import features

NAMES = ("plain", "replaced", "kinship", "weighted", "half")


def predict(x):
    earlier, details = kinship(x)
    y = x["pair"]
    i = x["index"]
    peers, _, n = prior(x["panel"], i)
    if n < 400:
        return {m: y for m in NAMES}, {"n": n}
    slow = x["slow"]
    u = slow[:, peers]
    p = u.mean(axis=1)
    z = x["sources"][:, :, 1:]
    affinity = window(np.minimum(z[:, peers], z[:, i : i + 1]).sum(axis=2)) ** 2
    norm = affinity.sum(axis=1)
    q = np.divide((u * affinity).sum(axis=1), norm, out=p.copy(), where=norm > 0)
    scale = -0.5 * np.expm1(-np.maximum(np.arange(1, len(y) + 1) / DAY - 1, 0.0))
    return {
        "plain": y + scale * (p - slow[:, i]),
        "replaced": y + scale * (q - slow[:, i]),
        **{k: earlier[k] for k in ("kinship", "weighted", "half")},
    }, details


def relabelled(key, out, db, orders):
    """Use exactly the same hydraulic permutations through an entire study."""
    folder = out / "matched"
    info = load(folder / (key + ".json"))
    with np.load(folder / (key + ".npz")) as f:
        data = {k: f[k] for k in f.files}
    t = data["clock"][7 * DAY :]
    z = water(key, folder, info, t, data)["sources"]
    w = np.stack(
        [
            window(np.minimum(z, z[:, j : j + 1]).sum(axis=-1)) ** 2
            for j in range(len(SITES))
        ]
    )
    w = np.moveaxis(w, 2, 1)
    controls = load(out / "attribution.json")["rows"]
    station_scores = []
    for j, s in enumerate(SITES):
        x = features(data, j)
        if x is None:
            continue
        x.update(
            panel(data["past"], data["depth"][: 7 * DAY], data["pair"], data["base"], j)
        )
        peers, _, n = prior(x["panel"], j)
        assert n >= 400
        y = x["pair"]
        u = x["slow"][:, peers].T
        local = x["slow"][:, j]
        scale = -0.5 * np.expm1(-np.maximum(np.arange(1, len(y) + 1) / DAY - 1, 0.0))
        catalog = readings(db, s, t[0], t[-1])
        if len(catalog) < 48:
            continue
        obs = np.array([catalog.get(int(i), (np.nan,))[0] for i in t])
        valid = np.isfinite(obs)
        late = valid & (t - info["issue"] > 7 * 86400)
        scores = []
        for g in np.array_split(orders, 30):
            weights = w[g[:, j, None], g[:, peers]]
            sums = weights.sum(axis=1)
            mean = np.divide(
                np.einsum("pjt,jt->pt", weights, u),
                sums,
                out=np.broadcast_to(local, sums.shape).copy(),
                where=sums > 0,
            )
            sq = (y + scale * (mean - local) - obs) ** 2
            scores.append(
                np.stack(
                    [np.sqrt(sq[:, v].mean(axis=1)) for v in (valid, late)], axis=-1
                )
            )
        errors = np.vstack(scores)
        baseline = next(
            q["scores"]["weighted"]
            for q in controls
            if q["site"] == s and q["start"] == key
        )
        np.testing.assert_allclose(
            errors[0], [baseline[1], baseline[5]], rtol=0, atol=1e-11
        )
        station_scores.append(errors)
    return np.mean(station_scores, axis=0)


def run(out, dbfile):
    orders = np.asarray(list(permutations(range(len(SITES)))))
    assert orders.shape == (720, 6)
    db = database(dbfile)
    try:
        all_dates = np.asarray([relabelled(k, out, db, orders) for k in KEYS])
    finally:
        db.close()
    logs = {}
    for j, label in enumerate(("all", "days_8_14")):
        values = all_dates.mean(axis=0)[:, j]
        control = float(values[0])
        rest = values[1:]
        logs[label] = {
            "correct": control,
            "at_least_as_good": int((rest <= control).sum()),
            "percentiles": np.percentile(rest, [0, 5, 25, 50, 75, 95, 100]).tolist(),
        }
    print(logs)
    save(
        out / "relabelled.json",
        {
            "stations": SITES,
            "dates": KEYS,
            "note": "Lexicographic order of all permutations. Axis order is start, assignment, and lead band.",
            "scores_C": all_dates.tolist(),
            "results": logs,
        },
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
