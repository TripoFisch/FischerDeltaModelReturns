"""Compare held-instrument maps over exactly matched support."""

import sys
from datetime import date
from pathlib import Path

import numpy as np
import rasterio
from acquire import BANDS, PREVIOUS, SUB, collection, visible
from fetch import digest
from ground import mapping
from memory import estimate, order, painting
from rasterio.transform import Affine
from rasterio.warp import Resampling, reproject
from score import assemble, hydro, save


def observations(source, target):
    q = {}
    for year, folder in [(2006, source / "2006"), (2011, source)]:
        index, _ = hydro(folder, year)
        q.update(index)
    images = {}
    evidence = {}
    for day, item in collection(source):
        path = target / (item["id"] + ".npz")
        ok = visible(path)
        wet = (np.load(path)["qa"][SUB] & 128) != 0
        flow = q.get(date.fromisoformat(day))
        files = {"qa_pixel": digest(path)}
        signs = {}
        joint = ok.copy()
        if ok.mean() >= 0.65:
            bands = {}
            for band in BANDS:
                asset = item["assets"][band]
                p = target / (item["id"] + "-" + band + ".npz")
                a = np.load(p)
                assert np.array_equal(a["transform"], np.load(path)["transform"])
                files[band] = digest(p)
                z = a["qa"][SUB]
                if band == "qa_radsat":
                    joint &= z == 0
                else:
                    spec = asset["raster:bands"][0]
                    assert (
                        spec["scale"] == 0.0000275
                        and spec["offset"] == -0.2
                        and spec["nodata"] == 0
                    )
                    joint &= z != 0
                    bands[band] = z * 0.0000275 - 0.2
            for label, k in [("nir", "nir08"), ("swir", "swir16")]:
                signs[label] = bands["green"] > bands[k]
                joint &= bands["green"] + bands[k] > 0.0001
        images[day] = dict(flag=wet, **signs, ok=ok, joint=joint, flow=flow)
        evidence[day] = {
            "scene": item["id"],
            "href": {k: item["assets"][k]["href"] for k in files},
            "sha256": files,
            "valid": int(ok.sum()),
            "joint": int(joint.sum()) if signs else None,
            "flow_m3s": flow,
        }
    assert len(images) == 18
    return images, evidence


def ground(source):
    images, z, s = assemble(source, (1998, 2006, 2011))
    bed = z[SUB]
    geo = (
        Affine(*s["grid"]["affine"][:6])
        * Affine.translation(40, 57)
        * Affine.scale(1 / 3)
    )
    fine = np.full((198, 300), np.nan)
    with rasterio.open(source / "elevation.tif") as dem:
        reproject(
            rasterio.band(dem, 1),
            fine,
            dst_crs=32610,
            dst_transform=geo,
            resampling=Resampling.average,
            dst_nodata=np.nan,
        )
    assert np.isfinite(fine).all()
    ranks, _ = mapping(bed, fine)
    training = {}
    for d, (qa, idx) in sorted(images.items()):
        ok = (qa[SUB] & 59) == 0
        if idx is not None and ok.mean() >= 0.9:
            training[str(d)] = ((qa[SUB] & 128) != 0, ok, idx)
    assert len(training) == 6
    return bed, {"bed": ranks["bed"], "spill": ranks["10-NW"]}, training


def learn(bed, ranks, training, year):
    records = {d: v for d, v in training.items() if d[:4] != year}
    assert len(records) >= 2
    valid = np.stack([v for _, v, _ in records.values()])
    water = np.stack([w for w, _, _ in records.values()])
    freq = np.divide(
        (valid & water).sum(axis=0),
        valid.sum(axis=0),
        out=np.zeros_like(bed),
        where=valid.sum(axis=0) > 0,
    )
    frac = (valid & water).sum(axis=(1, 2)) / valid.sum(axis=(1, 2))
    return (
        {
            **ranks,
            "ties": order(np.rint(100 * bed), -freq),
            "history": order(-freq, bed),
        },
        frac,
        records,
    )


def errors(guess, truth, good):
    fp = int((guess & ~truth & good).sum())
    fn = int((~guess & truth & good).sum())
    assert 0 <= fp + fn <= good.sum()
    return [fp, fn]


def compare(images, frame, threshold):
    results = {}
    last = {}
    for day, obs in images.items():
        yr = day[:4]
        if obs["ok"].mean() < threshold:
            continue
        prior = last.get(yr)
        last[yr] = day
        if obs["flow"] is None:
            continue
        ranks, frac, records = learn(*frame, yr)
        areas = {"mean": float(frac.mean())}
        for t, x in obs["flow"].items():
            areas["q" + str(t)] = estimate(
                [q[t] for _, _, q in records.values()], frac, x
            )
        preds = {
            k + "-" + v: painting(rank, f)
            for k, f in areas.items()
            for v, rank in ranks.items()
        }
        groups = {}
        for group, label in [
            ("all", "flag"),
            ("flag", "flag"),
            ("nir", "nir"),
            ("swir", "swir"),
            ("paired", "flag"),
        ]:
            good = obs["ok"] if group == "all" else obs["joint"]
            if group == "paired":
                if not prior:
                    continue
                assert prior[:4] == yr and prior < day
                good = obs["ok"] & images[prior]["ok"]
                preds["hold"] = images[prior]["flag"]
            assert good.sum() > 0
            truth = obs[label]
            groups[group] = {
                "n": int(good.sum()),
                "water": int(truth[good].sum()),
                "counts": {key: errors(y, truth, good) for key, y in preds.items()},
            }
        results[day] = {
            "fractions": areas,
            "prior": prior,
            "training": list(records),
            "groups": groups,
        }
    return results


def summarize(results):
    summary = {}
    for group in ["all", "paired", "flag", "nir", "swir"]:
        sample = [v["groups"][group] for v in results.values() if group in v["groups"]]
        if not sample:
            continue
        pct = {}
        for key in sample[0]["counts"]:
            scores = []
            for s in sample:
                fp, fn = s["counts"][key]
                scores.append(
                    [abs(fp - fn) / s["n"], (fp + fn) / s["n"], (fp - fn) / s["n"]]
                )
            pct[key] = (np.mean(scores, axis=0) * 100).tolist()
        summary[group] = {
            "days": len(sample),
            "pixels": sum(t["n"] for t in sample),
            "pct": pct,
        }
    return summary


def replay(source, target, out):
    images, receipt = observations(source, target)
    frame = ground(source)
    results = {str(th): compare(images, frame, th / 100) for th in [65, 80]}
    previous = {
        p.name: digest(p)
        for p in sorted(PREVIOUS.iterdir())
        if p.suffix in [".py", ".json"]
    }
    save(out, "sources.json", {"previous": previous, "photos": receipt})
    save(out, "transfer.json", results)
    save(out, "metrics.json", {th: summarize(rows) for th, rows in results.items()})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    replay(*map(Path, sys.argv[1:]))
