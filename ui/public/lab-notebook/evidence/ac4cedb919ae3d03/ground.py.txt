"""Terrain-only controls for mixed wet/dry pixels over modern Yolo ground."""

import json
import sys
from pathlib import Path

import numpy as np
import rasterio
from memory import estimate, order, painting, spill
from rasterio.transform import Affine
from rasterio.warp import Resampling, reproject
from scipy.ndimage import binary_dilation
from score import D, assemble, save


def network(a, source):
    # Add one virtual source row. Inactive boundary cells are higher than
    # the maximum actual terrain and can't lower any activation head.
    rows, cols = a.shape
    border = np.full((1, cols), a.max() + 1.0)
    if source in ("NW", "SW"):
        border[0, : cols // 2] = a.min()
    if source == "NE":
        border[0, cols // 2 :] = a.min()
    if source == "N":
        border[0] = a.min()
    assert (border == a.min()).any()
    z = a[::-1] if source == "SW" else a
    level = spill(np.vstack([border, z]))[1:]
    assert level.max() <= a.max() and level.shape == (rows, cols)
    return level[::-1] if source == "SW" else level


def mapping(z, h):
    ranks = {"bed": order(z, z)}
    stats = {}
    for source in ("NW", "N", "NE", "SW"):
        coarse = network(z, source)
        fine = network(h, source)
        if source == "N":
            assert np.array_equal(coarse, spill(z))
        cube = fine.reshape(66, 3, 100, 3)
        median = np.median(cube, axis=(1, 3))
        mean = np.mean(cube, axis=(1, 3))
        idx = np.lexsort((z.ravel(), mean.ravel(), median.ravel()))
        inv = np.empty_like(idx)
        inv[idx] = np.arange(len(idx))
        ranks["10-" + source] = inv.reshape(z.shape)
        ranks["30-" + source] = order(coarse, z)
        stats[source] = {
            "blocked_coarse": int((coarse - z > 0.1).sum()),
            "blocked_subcells": int((fine - h > 0.1).sum()),
            "median_fine_head_m": float(np.median(fine - h)),
        }
    # Numerical sensitivity only. Avoid ordering a flat by floating
    # roundoff in elevation and compare opposite tie orientations.
    x = np.rint(100 * z)
    for a in (-1, 1):
        for b in (-1, 1):
            row, col = np.indices(x.shape)
            ranks["cm-" + str(a) + "-" + str(b)] = order(
                x, a * row * x.shape[1] + b * col
            )
    return ranks, stats


def diagnostics(cache, out):
    images, z, s = assemble(cache, (1998, 2006, 2011))
    sub = np.s_[57:123, 40:140]
    bed = z[sub]
    geo = (
        Affine(*s["grid"]["affine"][:6])
        * Affine.translation(40, 57)
        * Affine.scale(1 / 3)
    )
    high = np.full((198, 300), np.nan)
    with rasterio.open(cache / "elevation.tif") as dem:
        reproject(
            rasterio.band(dem, 1),
            high,
            dst_crs=32610,
            dst_transform=geo,
            resampling=Resampling.average,
            dst_nodata=np.nan,
        )
    assert np.isfinite(high).all()
    ranks, stats = mapping(bed, high)
    info = {}
    for k, v in [("30m", bed), ("10m", high)]:
        rows, cols = v.shape
        lev, num = np.unique(np.rint(v * 100), return_counts=True)
        mid = cols // 2
        info[k] = {
            "mode_m": lev[num.argmax()] / 100,
            "at_mode": int(num.max()),
            "n": int(v.size),
            "west_at_mode": int((np.rint(v[:, :mid] * 100) == lev[num.argmax()]).sum()),
            "profile_30m": np.median(v.reshape(rows, 100, -1), axis=(0, 2))
            .round(3)
            .tolist(),
            "west_east_m": [float(np.median(v[:, :mid])), float(np.median(v[:, mid:]))],
        }
    splits = json.loads((D / "details.json").read_bytes())
    results = {}
    for b in (0, 2):

        def extract(key, buf=b):
            from datetime import date

            qa, f = images[date.fromisoformat(key)]
            bad = (qa & 59) != 0
            if buf:
                bad = binary_dilation(bad, structure=np.ones((5, 5)))
            return (qa[sub] & 128) != 0, ~bad[sub], f

        group = {}
        for d, base in splits[f"100-{b}"]["year-full"].items():
            water, good, q = extract(d)
            train = [extract(k) for k in base["train"]]
            frac = [t[v].mean() for t, v, _ in train]
            valid = np.stack([v for _, v, _ in train])
            wet = np.stack([t for t, _, _ in train])
            rate = np.divide(
                (wet & valid).sum(axis=0),
                valid.sum(axis=0),
                out=np.zeros_like(bed),
                where=valid.sum(axis=0) > 0,
            )
            fields = {**ranks, "history": order(-rate, bed)}
            predictions = {"observed": float(water[good].mean())}
            for t in (0, 3):
                predictions["q" + str(t)] = estimate(
                    [f[t] for _, _, f in train], frac, q[t]
                )
            record = {
                "valid": base["n"],
                "observed": base["observed"],
                "predicted": predictions,
                "counts": {},
            }
            for key, f in predictions.items():
                counts = {}
                for shape, rank in fields.items():
                    wet = painting(rank, f)
                    fp = wet & good & ~water
                    fn = ~wet & good & water
                    sides = [
                        int(a[:, s].sum())
                        for s in (slice(0, 50), slice(50, 100))
                        for a in (fp, fn)
                    ]
                    counts[shape] = sides
                    if shape in ("bed", "30-N", "history") and key != "observed":
                        tag = {
                            "bed": "ground",
                            "30-N": "barrier",
                            "history": "history",
                        }[shape]
                        assert [sides[0] + sides[2], sides[1] + sides[3]] == base[
                            "counts"
                        ][key + "-" + tag]
                record["counts"][key] = counts
            group[d] = record
        results[b] = group
    metrics = {}
    for b, group in results.items():
        metrics[b] = {}
        for key in ("observed", "q0", "q3"):
            k = {}
            for shape in next(iter(group.values()))["counts"][key]:
                wrong = [
                    sum(t["counts"][key][shape]) / t["valid"] for t in group.values()
                ]
                k[shape] = float(100 * np.mean(wrong))
            metrics[b][key] = k
    save(out, "terrain.json", {"profiles": info, "sources": stats, "metrics": metrics})
    save(out, "sides.json", results)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    diagnostics(Path(sys.argv[1]), Path(sys.argv[2]))
