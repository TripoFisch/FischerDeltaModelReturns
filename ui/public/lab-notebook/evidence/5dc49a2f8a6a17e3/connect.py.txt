"""Priority filling with explicit pressure and open-edge controls."""

import heapq
import json
import sys
from pathlib import Path

import numpy as np
from acquire import SUB, D
from ground import network
from memory import order, painting
from scipy.ndimage import label
from score import assemble, save
from transfer import errors, observations


def front(z, f, mode, seeds=None, diagonal=False):
    """Give every activated pixel a path to an eligible boundary cell."""
    nr, nc = z.shape
    rank = np.full(z.shape, -1)
    waiting = []
    exposed = np.zeros(z.shape, bool)
    active = np.rint(network(z, "NW") * 100) if mode == "crest" else np.zeros(z.shape)

    def add(i, j):
        if i < 0 or i >= nr or j < 0 or j >= nc or exposed[i, j]:
            return
        exposed[i, j] = True
        preference = 0 if mode == "low" else -f[i, j]
        heapq.heappush(waiting, (active[i, j], preference, z[i, j], i, j))

    for j in range(nc // 2):
        add(nr - 1 if mode == "south" else 0, j)
    if seeds is not None:
        for i, j in np.argwhere(seeds):
            add(int(i), int(j))
    for k in range(z.size):
        *_, i, j = heapq.heappop(waiting)
        rank[i, j] = k
        for a, b in [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]:
            add(a, b)
        if diagonal:
            for di, dj in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                add(i + di, j + dj)
    assert np.all(rank >= 0)
    return rank


def isolated(wet, south=False):
    regions, _n = label(wet)
    inlet = np.unique(regions[-1 if south else 0, : wet.shape[1] // 2])
    return wet & ~np.isin(regions, inlet)


def layouts(frame, yr):
    photos, terrain, _ = frame
    bed = terrain[SUB]
    available = {}
    for d, (a, flow) in photos.items():
        clear = (a[SUB] & 59) == 0
        if d.year != yr and clear.mean() >= 0.9:
            available[d] = ((a[SUB] & 128) != 0, clear, flow is not None)
    ranks = {"low": front(bed, None, "low"), "ground": order(bed, bed)}
    training = {}
    for variant in ["gauged", "extra", "prior"]:
        dates = [
            d
            for d, (_, _, ok) in available.items()
            if (ok or variant != "gauged") and (d.year < yr or variant != "prior")
        ]
        assert dates and all(d.year != yr for d in dates)
        training[variant] = [str(d) for d in dates]
        labels = np.stack([available[d][0] for d in dates])
        valid = np.stack([available[d][1] for d in dates])
        freq = np.divide(
            (labels & valid).sum(axis=0),
            valid.sum(axis=0),
            out=np.zeros_like(bed),
            where=valid.sum(axis=0) > 0,
        )
        ranks[variant + "-open"] = order(-freq, bed)
        for mode in ["north", "south", "crest"]:
            ranks[variant + "-" + mode] = front(bed, freq, mode)
    return ranks, training


def replay(source, target, out):
    observations7, _ = observations(source, target)
    terrain = assemble(source, (1998, 2006, 2011))
    trained = {str(y): layouts(terrain, y) for y in [2006, 2011]}
    cases = json.loads((D / "transfer.json").read_bytes())
    results = {}
    for day, e in cases["65"].items():
        obs = observations7[day]
        ranks, train = trained[day[:4]]
        assert train["gauged"] == e["training"]
        results[day] = {}
        for source_area, area in [
            ("estimated", e["fractions"]["q0"]),
            ("known", e["groups"]["all"]["water"] / e["groups"]["all"]["n"]),
        ]:
            rows = {}
            for method, rank in ranks.items():
                field = painting(rank, area)
                off = isolated(field, method.endswith("south"))
                if method != "ground" and not method.endswith("open"):
                    assert not off.any()
                counts = {}
                for k in ["all", "nir", "swir"]:
                    good = obs["ok"] if k == "all" else obs["joint"]
                    truth = obs["flag"] if k == "all" else obs[k]
                    fp, fn = errors(field, truth, good)
                    if source_area == "estimated" and method in (
                        "ground",
                        "gauged-open",
                    ):
                        origin = "q0-history" if method == "gauged-open" else "q0-bed"
                        assert [fp, fn] == e["groups"][k]["counts"][origin]
                    counts[k] = [
                        fp,
                        fn,
                        int((off & good).sum()),
                        int((off & truth & good).sum()),
                    ]
                rows[method] = counts
            results[day][source_area] = rows
    metrics = {}
    for threshold, daily in cases.items():
        output = {}
        for mode in ("estimated", "known"):
            output[mode] = {}
            for method in next(iter(results.values()))[mode]:
                fractions = {}
                for k in ["all", "nir", "swir"]:
                    values = []
                    for d, v in daily.items():
                        fp, fn, _, _ = results[d][mode][method][k]
                        values.append((fp + fn) / v["groups"][k]["n"])
                    fractions[k] = float(np.mean(values) * 100)
                output[mode][method] = fractions
        metrics[threshold] = output
    save(
        out,
        "positions.json",
        {
            "training": {y: r[1] for y, r in trained.items()},
            "metrics": metrics,
            "dated": results,
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    replay(*map(Path, sys.argv[1:]))
