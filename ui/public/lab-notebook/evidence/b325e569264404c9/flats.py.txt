"""Cross-winter tie control against co-visible water indicators."""

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import rasterio
from fetch import digest, scenes
from ground import mapping
from memory import order, painting
from rasterio.transform import Affine
from rasterio.warp import Resampling, reproject
from scipy.ndimage import binary_dilation
from score import D, assemble, save


def read_bands(cache, days):
    frames = {}
    evidence = {}
    for year in (1998, 2006, 2011):
        folder = cache if year == 2011 else cache / str(year)
        for item in scenes(folder):
            d = item["properties"]["datetime"][:10]
            if d not in days:
                continue
            path = folder / (item["id"] + ".npz")
            reference = np.load(path)
            values = {}
            ok = np.ones((181, 181), dtype=bool)
            sources = {}
            for band in ("green", "nir08", "swir16", "qa_radsat"):
                asset = item["assets"][band]
                p = folder / (item["id"] + "-" + band + ".npz")
                a = np.load(p)
                assert np.array_equal(
                    a["window"], reference["window"]
                ) and np.array_equal(a["transform"], reference["transform"])
                raw = a["qa"]
                assert "?" not in asset["href"]
                sources[band] = {"source": asset["href"], "sha256": digest(p)}
                if band == "qa_radsat":
                    # Exclude saturation in any band and dropped pixels.
                    ok &= raw == 0
                else:
                    meta = asset["raster:bands"][0]
                    assert (
                        meta["nodata"] == 0
                        and meta["scale"] == 0.0000275
                        and meta["offset"] == -0.2
                    )
                    ok &= raw != 0
                    values[band] = raw.astype(float) * 0.0000275 - 0.2
            g = values["green"]
            ok &= (g + values["swir16"] > 0.0001) & (g + values["nir08"] > 0.0001)
            frames[d] = (ok, g > values["swir16"], g > values["nir08"])
            evidence[d] = sources
    assert set(frames) == set(days)
    return frames, evidence


def evaluate(cache, out):
    cases = json.loads((D / "details.json").read_bytes())
    previous = json.loads((D / "sides.json").read_bytes())
    images, z, s = assemble(cache, (1998, 2006, 2011))
    frames, evidence = read_bands(cache, cases["100-0"]["year-full"])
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
    base, _ = mapping(bed, high)
    rows = {}
    summary = {}
    for buf in ("0", "2"):

        def photo(d, b=buf):
            qa = images[date.fromisoformat(d)][0]
            bad = (qa & 59) != 0
            if b == "2":
                bad = binary_dilation(bad, structure=np.ones((5, 5)))
            return (qa[sub] & 128) != 0, ~bad[sub]

        group = {}
        for d, item in cases["100-" + buf]["year-full"].items():
            assert all(t[:4] != d[:4] for t in item["train"])
            wet, clear = photo(d)
            train = [photo(t) for t in item["train"]]
            valid = np.stack([v for _, v in train])
            labels = np.stack([w for w, _ in train])
            freq = np.divide(
                (labels & valid).sum(axis=0),
                valid.sum(axis=0),
                out=np.zeros_like(bed),
                where=valid.sum(axis=0) > 0,
            )
            ranks = {
                k: v
                for k, v in base.items()
                if k.startswith("cm-") or k in ("bed", "10-NW")
            }
            ranks.update(
                history=order(-freq, bed), tie=order(np.rint(bed * 100), -freq)
            )
            ok, swir, nir = frames[d]
            common = ok[sub] & clear
            observed = {"flag": wet, "swir": swir[sub], "nir": nir[sub]}
            frac = previous[buf][d]["predicted"]["q3"]
            record = {
                "n": int(common.sum()),
                "known": int(clear.sum()),
                "west_n": int(common[:, :50].sum()),
                "observed": {},
                "counts": {},
            }
            for label, a in observed.items():
                record["observed"][label] = [
                    int((a & common).sum()),
                    int(((a != wet) & common).sum()),
                ]
                counts = {}
                for name, rank in ranks.items():
                    placed = painting(rank, frac)
                    fp = placed & ~a & common
                    fn = ~placed & a & common
                    counts[name] = [
                        int(field[:, s].sum())
                        for s in (slice(0, 50), slice(50, 100))
                        for field in (fp, fn)
                    ]
                record["counts"][label] = counts
            group[d] = record
        rows[buf] = group
        summary[buf] = {
            k: {
                m: float(
                    100
                    * np.mean([sum(r["counts"][k][m]) / r["n"] for r in group.values()])
                )
                for m in ranks
            }
            for k in observed
        }
    save(out, "optical.json", {"sources": evidence, "rows": rows, "summary": summary})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    evaluate(Path(sys.argv[1]), Path(sys.argv[2]))
