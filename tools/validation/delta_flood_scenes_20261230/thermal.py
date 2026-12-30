"""Compare a different wavelength on the same camera. No image labels are revised."""

import sys
from pathlib import Path

import numpy as np
import rasterio
from address import save
from fields import read
from forcing import PRIOR
from frame import IDS, block, imagery, scale, tile
from infrared import collect
from optics import EXTRA
from precip import HERE, digest
from pyproj import Transformer
from scipy.ndimage import distance_transform_edt
from spectral import data


def features(day, sources, old, new):
    entry = read(PRIOR / "optics.json")["receipts"][day]
    proof, masks = data(day, old, entry)
    previous = read(PRIOR / "spectral.json")["days"][day]
    assert proof == previous
    item = entry["item"]
    assert item == sources["item"]
    other = old if day in EXTRA else imagery.root
    with (
        rasterio.open(imagery.root / (item + ".tif")) as qa,
        rasterio.open(other / (item + "_cloud_qa.tif")) as alt,
    ):
        lon, lat, a = imagery.read_pixels(qa)
        lon2, lat2, b = imagery.read_pixels(alt)
        assert np.array_equal(lon, lon2) and np.array_equal(lat, lat2)
    i = np.floor((lon - block.lon0) * scale / block.dx).astype(int)
    j = np.floor((lat - block.lat0) * imagery.KY / block.dx).astype(int)
    active = (i >= 0) & (j >= 0) & (i < block.nx) & (j < block.ny)
    loc = (i + j * block.nx)[active]

    def total(arr):
        return np.bincount(loc, arr[active], minlength=len(block.bed))[IDS]

    count = total(np.ones_like(a))
    clear = ((a & 59) == 0) & ((b & 30) == 0)
    margin = distance_transform_edt(np.pad(clear, 1))[1:-1, 1:-1] > 2
    visible = {}
    for k in ("green", "swir16"):
        dn = np.load(old / f"{day}-{k}.npy", allow_pickle=False)
        visible[k] = dn * 0.0000275 - 0.2
    g, s = visible["green"], visible["swir16"]
    physical = (g >= 0) & (s >= 0) & (g <= 1) & (s <= 1) & (g + s > 0)
    thermal = {}
    ok = np.ones_like(a, bool)
    for k, info in sources["bands"].items():
        dn = np.load(new / f"{day}-{k}.npy", allow_pickle=False)
        spec = info["spec"]
        assert a.shape == dn.shape
        ok &= dn != spec["nodata"]
        thermal[k] = dn * spec["scale"] + spec.get("offset", 0.0)
    ok &= (
        (thermal["qa"] >= 0)
        & (thermal["cdist"] >= 0)
        & (thermal["trad"] > 0)
        & (thermal["lwir"] > 0)
    )
    far = (thermal["qa"] <= 2) & (thermal["cdist"] >= 1.0)
    trans = Transformer.from_crs(4326, sources["crs"], always_xy=True)
    x, y = trans.transform(*imagery.CORNERS.T)
    bins = np.floor(np.stack((x, y), axis=1) / 120.0).astype(int)
    for label in ("common", "buffer", "far"):
        prior = masks["buffer_physical" if label == "buffer" else "matched_physical"]
        original = prior["qa"] >= 0
        eligible = physical & (margin if label == "buffer" else clear)
        accepted = eligible & ok
        use = accepted & far if label == "far" else accepted
        n = total(use)
        kept = original & (2 * n >= count)
        means = {
            k: total(use * array) / np.maximum(1.0, n) for k, array in thermal.items()
        }
        conflict = (
            original
            & (prior["ledaps"] != prior["qa"])
            & (prior["ledaps"] == prior["zero"])
        )
        unanimous = (
            original
            & (prior["qa"] == prior["ledaps"])
            & (prior["ledaps"] == prior["zero"])
        )
        good = kept & conflict
        row = {
            "available": int(original.sum()),
            "eligible": int(kept.sum()),
            "optical_unanimous": int(unanimous.sum()),
            "disputed": int(conflict.sum()),
            "missing_disputes": int((conflict & ~kept).sum()),
            "thermal_disputes": int(good.sum()),
            "bins_120m": len(np.unique(bins[good], axis=0)),
            "possible_pixels": int(total(eligible)[original].sum()),
            "invalid_thermal": int(total(eligible & ~ok)[original].sum()),
            "close_or_uncertain": int(total(accepted & ~far)[original].sum()),
        }
        yield label, row, means, prior["qa"], unanimous & kept, good


def classify(values, qa, agree, disputed, uncertainty):
    decisions = []
    for phase in (0, 1):
        train = agree & (tile == phase)
        evaluation = agree & (tile != phase)
        target = disputed & (tile != phase)
        dry = values[train & (qa == 0)]
        wet = values[train & (qa == 1)]
        row = {
            "train": phase,
            "train_dry": len(dry),
            "train_wet": len(wet),
            "test_dry": int(sum(evaluation & (qa == 0))),
            "test_wet": int(sum(evaluation & (qa == 1))),
            "disputed": int(target.sum()),
            "passes": False,
        }
        decisions.append(row)
        if min(len(dry), len(wet)) < 20:
            continue
        d, w = float(np.median(dry)), float(np.median(wet))
        dm = abs(values - d)
        wm = abs(values - w)
        yes = wm < dm
        no = wm > dm
        sens = float(yes[evaluation & (qa == 1)].mean()) if row["test_wet"] else None
        spec = float(no[evaluation & (qa == 0)].mean()) if row["test_dry"] else None
        passes = bool(sens is not None and spec is not None and min(sens, spec) >= 0.70)
        row.update(
            dry=d,
            wet=w,
            sensitivity=sens,
            specificity=spec,
            passes=passes,
            test_tied=int((evaluation & ~yes & ~no).sum()),
            conflict_wet=int((target & yes).sum()),
            conflict_dry=int((target & no).sum()),
            conflict_tied=int((target & ~yes & ~no).sum()),
            conflict_qa=int((target & (yes | no) & (yes == qa)).sum()),
            conflict_other=int((target & (yes | no) & (yes != qa)).sum()),
        )
        if uncertainty is not None:
            ambiguous = abs(values - (d + w) / 2) <= uncertainty
            row.update(
                quality_overlaps_midpoint=int((target & ambiguous).sum()),
                nonoverlap_other=int((target & ~ambiguous & (yes != qa)).sum()),
            )
        assert (
            row["conflict_qa"] + row["conflict_other"] + row["conflict_tied"]
            == row["disputed"]
        )
    assert sum(r["disputed"] for r in decisions) == disputed.sum()
    return {"qualified": all(r["passes"] for r in decisions), "halves": decisions}


def main(old, new):
    source = collect(new)
    assert source == read(new / "thermal-receipt.json")
    result = {}
    for d, receipt in source.items():
        study = {}
        for mode, counts, mean, q, agree, conflict in features(d, receipt, old, new):
            study[mode] = {"counts": counts}
            print(
                d,
                mode,
                "ground",
                counts["eligible"],
                "conflicts",
                counts["thermal_disputes"],
                "bins",
                counts["bins_120m"],
            )
            for key in ("trad", "lwir"):
                verdict = classify(
                    mean[key], q, agree, conflict, mean["qa"] if key == "lwir" else None
                )
                study[mode][key] = verdict
                print(
                    key,
                    verdict["qualified"],
                    [
                        [
                            round(r.get(c) or 0, 3)
                            for c in (
                                "dry",
                                "wet",
                                "sensitivity",
                                "specificity",
                                "conflict_qa",
                                "conflict_other",
                                "quality_overlaps_midpoint",
                            )
                        ]
                        for r in verdict["halves"]
                    ],
                )
        result[d] = study
    save(
        HERE / "thermal.json",
        {
            "sources": source,
            "results": result,
            "sha256": {
                n: digest(HERE / n)
                for n in ("thermal.md", "infrared.py", "thermal.py", "checks.json")
            },
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(Path(sys.argv[2]), Path(sys.argv[3]))
