"""Evaluate registered Yolo Bypass transfer without reading operations or routing inputs."""

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import rasterio
from fetch import GAUGE, URLS, digest, scenes
from memory import estimate, order, painting, release, spill
from pyproj import Transformer
from rasterio.transform import Affine
from rasterio.warp import Resampling, reproject
from scipy.ndimage import binary_dilation

D = Path(__file__).resolve().parent
DAYS = (0, 1, 3, 7)


def save(out, file, body):
    with (out / file).open("x") as f:
        f.write(json.dumps(body, indent=2, allow_nan=False) + "\n")


def hydro(cache, year):
    rows = json.loads((cache / "gauge.json").read_bytes())
    assert not any(x.get("rel") == "next" for x in rows["links"])
    series = {}
    flags = {}
    points = set()
    for feature in rows["features"]:
        p = feature["properties"]
        assert p["monitoring_location_id"] == "USGS-11453000"
        assert p["parameter_code"] == "00060"
        assert p["statistic_id"] == "00003" and p["unit_of_measure"] == "ft^3/s"
        assert p["approval_status"] == "Approved"
        points.add(tuple(feature["geometry"]["coordinates"]))
        day = date.fromisoformat(p["time"])
        assert day.year == year and day.month <= 5 and day not in series
        f = str(p["qualifier"])
        flags[f] = flags.get(f, 0) + 1
        if p["value"] is not None:
            series[day] = float(p["value"]) * 0.028316846592
    assert len(points) == 1
    pos = next(iter(points))
    trans = Transformer.from_crs(4326, 32610, always_xy=True)
    delta = np.linalg.norm(np.array(trans.transform(*pos)) - trans.transform(*GAUGE))
    assert delta < 100
    runs = []
    for day in sorted(series):
        if not runs or (day - runs[-1][-1]).days > 1:
            runs.append([])
        runs[-1].append(day)
    x = {}
    for run in runs:
        q = [series[d] for d in run]
        values = {t: release(q, t) for t in DAYS}
        for i, d in enumerate(run):
            x[d] = {t: float(y[i]) for t, y in values.items()}
    return x, {
        "station": pos,
        "project_offset_m": delta,
        "flags": flags,
        "daily_count": len(series),
        "intervals": [[r[0].isoformat(), r[-1].isoformat()] for r in runs],
    }


def assemble(cache, years):
    images = {}
    sources = {}
    affine = None
    for year in years:
        folder = cache if year == 2011 else cache / str(year)
        indices, record = hydro(folder, year)
        record["sha256"] = {
            f: digest(folder / f) for f in URLS if (folder / f).is_file()
        }
        record["images"] = {}
        for s in scenes(folder):
            d = date.fromisoformat(s["properties"]["datetime"][:10])
            assert d.year == year and d.month <= 5 and d not in images
            p = folder / (s["id"] + ".npz")
            a = np.load(p)
            t = Affine(*a["transform"][:6])
            if affine is None:
                affine = t
            assert t == affine and t.a == 30 and t.e == -30
            qa = a["qa"]
            assert qa.dtype == np.uint16 and qa.shape == (181, 181)
            href = s["assets"]["qa_pixel"]["href"]
            assert "?" not in href
            record["images"][str(d)] = {
                "id": s["id"],
                "source": href,
                "sha256": digest(p),
                "window": a["window"].tolist(),
            }
            images[d] = (qa, indices.get(d))
        sources[year] = record
    z = np.full((181, 181), np.nan)
    with rasterio.open(cache / "elevation.tif") as dem:
        reproject(
            rasterio.band(dem, 1),
            z,
            dst_crs=32610,
            dst_transform=affine,
            resampling=Resampling.average,
            dst_nodata=np.nan,
        )
    assert np.isfinite(z).all() and z.min() > -10 and z.max() < 100
    sources["grid"] = {
        "epsg": 32610,
        "affine": list(affine),
        "mean_ground_m": float(z.mean()),
    }
    return images, z, sources


def trials(images, z, width, buffer):
    sub = np.s_[57:123, 90 - width // 2 : 90 + width // 2]
    bed = z[sub]
    levels = spill(bed)
    regular = {"ground": order(bed, bed), "barrier": order(levels, bed)}
    support = {}
    prior = {}
    current = {}
    masks = {}
    for d, (qa, index) in sorted(images.items()):
        bad = (qa & 59) != 0
        if buffer:
            bad = binary_dilation(bad, structure=np.ones((5, 5)))
        valid = ~bad[sub]
        water = (qa[sub] & 128) != 0
        usable = valid.mean() >= 0.9
        support[str(d)] = {
            "indices_m3s": index,
            "valid": int(valid.sum()),
            "clear": bool(usable),
            "wet": int(water[valid].sum()) if usable else None,
        }
        if usable:
            prior[d] = current.get(d.year)
            masks[d] = (water, valid)
            current[d.year] = d
    paired = [d for d in masks if images[d][1] is not None]
    info = {
        "width": width * 30,
        "height": bed.shape[0] * 30,
        "extra_cloud_pixels": buffer,
        "support": support,
        "paired": len(paired),
        "terrain": {
            "impounded": int((levels > bed).sum()),
            "max_head_m": float(np.max(levels - bed)),
        },
    }
    if len(paired) < 4:
        return info, None
    results = {}
    for split in ("year", "day"):
        for d in paired:
            train = [
                v for v in paired if v != d and (split == "day" or d.year != v.year)
            ]
            if len(train) < 2:
                continue
            labels = np.array([masks[t][0] for t in train])
            visible = np.array([masks[t][1] for t in train])
            frac = (labels & visible).sum(axis=(1, 2)) / visible.sum(axis=(1, 2))
            freq = np.divide(
                (labels & visible).sum(axis=0),
                visible.sum(axis=0),
                out=np.zeros_like(bed),
                where=visible.sum(axis=0) > 0,
            )
            shapes = {**regular, "history": order(-freq, bed)}
            predicted = {"constant": float(frac.mean())}
            for t in DAYS:
                predicted["q" + str(t)] = estimate(
                    [images[v][1][t] for v in train], frac, images[d][1][t]
                )
            candidate = {
                key + "-" + kind: painting(rank, f)
                for key, f in predicted.items()
                for kind, rank in shapes.items()
            }
            wanted, valid = masks[d]
            for domain in ("full", "paired"):
                good = valid.copy()
                if domain == "paired":
                    if prior[d] is None:
                        continue
                    last, v = masks[prior[d]]
                    good &= v
                    candidate["hold"] = last
                n = int(good.sum())
                ref = int(wanted[good].sum())
                stats = {}
                for key, a in candidate.items():
                    stats[key] = [
                        int((a & good & ~wanted).sum()),
                        int((~a & good & wanted).sum()),
                    ]
                group = results.setdefault(split + "-" + domain, {})
                group[str(d)] = {
                    "n": n,
                    "observed": ref,
                    "train": [str(v) for v in train],
                    "prior": str(prior[d]) if domain == "paired" else None,
                    "counts": stats,
                }
    return info, results


def summary(results):
    output = {}
    for g, dates in results.items():
        row = {}
        for k in next(iter(dates.values()))["counts"]:
            values = []
            for r in dates.values():
                fp, fn = r["counts"][k]
                values.append(
                    [abs(fp - fn) / r["n"], (fp + fn) / r["n"], (fp - fn) / r["n"]]
                )
            row[k] = (np.mean(values, axis=0) * 100).tolist()
        output[g] = {"n": len(dates), "pct": row}
    return output


def run(cache, out, years):
    images, z, sources = assemble(cache, years)
    save(out, "sources.json", sources)
    details = {}
    metrics = {}
    support = {}
    for w in (100, 50):
        for b in (0, 2):
            key = f"{w}-{b}"
            info, results = trials(images, z, w, b)
            support[key] = info
            if results:
                details[key] = results
                metrics[key] = summary(results)
    save(out, "support.json", support)
    save(out, "metrics.json", metrics)
    save(out, "details.json", details)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    root = Path(sys.argv[1])
    dest = Path(sys.argv[2])
    assert dest.is_dir()
    run(root, dest, (1998, 2006, 2011))
