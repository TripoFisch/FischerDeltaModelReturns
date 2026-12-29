"""Compact station traces, input receipts and private replay-file index."""

import os
import platform
from importlib.metadata import version
from pathlib import Path

import numpy as np

from decker_io import DATES, EMM, FR, HOME, HY, OLD, ROOT, SCRATCH, TR, read, save, sha
from evaluate import GROUPS

NEUTRAL = ("baseline", "flat", "fixed", "partition", "nullpool", "frontnull", "uniform")
EXTRA = ("memory", "pier", "bank", "upper", "upstream", "downstream")
ALL = (*NEUTRAL, *(tag for tags in GROUPS.values() for tag in tags))
assert len(ALL) == len(set(ALL)) and set(EXTRA) <= set(ALL)


def digest(path):
    return {str(p.relative_to(ROOT)): sha(p) for p in sorted(path)}


def archive_case(c):
    with (
        np.load(FR / (c + "-observed.npz")) as ref,
        np.load(TR / (c + "-margin.npz")) as original,
    ):
        times = ref["t"]
        idx = ref["names"].tolist().index(EMM)
        traces = {
            "t": times,
            "observed": ref["actual"][:, idx],
            "hold": ref["hold"][idx],
        }
        control = original["y"]
    records = {}
    for tag in ALL:
        path = SCRATCH / f"{c}-{tag}.npz"
        with np.load(path) as f:
            np.testing.assert_array_equal(f["t"], times)
            assert f["y"].shape == control.shape and np.isfinite(f["y"]).all()
            traces[tag] = f["y"][:, idx]
            if tag in ("baseline", "nullpool"):
                np.testing.assert_array_equal(f["y"], control)
            if tag == "partition":
                np.testing.assert_allclose(f["y"], control, rtol=0, atol=1e-5)
            if tag in ("fixed", "uniform", "flat", "frontnull"):
                with np.load(SCRATCH / f"{c}-memory.npz") as m:
                    np.testing.assert_array_equal(f["y"], m["y"])
                    np.testing.assert_array_equal(f["logs"], m["logs"])
            if tag in ("pier", "downstream", "upstream"):
                np.testing.assert_array_equal(
                    np.delete(f["y"], idx, axis=1), np.delete(control, idx, axis=1)
                )
            if "logs" in f and tag not in NEUTRAL:
                traces[tag + "_bank"] = f["logs"][:, [2, 5]]
                if tag == "memory":
                    traces["pier_bank"] = f["register"][:, [2, 5]]
        records[path.name] = sha(path)
    np.savez_compressed(HOME / f"{c}-predictions.npz", **traces)
    assert (HOME / f"{c}-predictions.npz").stat().st_size < 7000000
    return records


def main():
    cache = {}
    for c in DATES:
        cache.update(archive_case(c))
    assert set(cache) == {p.name for p in SCRATCH.glob("*.npz")}
    archive = SCRATCH / "decker-20261229.tar.gz"
    data = {
        "date": "2026-12-29",
        "python": platform.python_version(),
        "release": "d4fb95abab589f11f09d7b3989f2552fe0bf83df",
        "dependencies": {
            k: version(k)
            for k in (
                "numpy",
                "scipy",
                "pyproj",
                "rasterio",
                "shapely",
                "h5py",
                "pytest",
            )
        },
        "cache_sha256": sha(archive),
        "cache_bytes": archive.stat().st_size,
        "cache": cache,
    }
    paths = [p / "receipts.json" for p in (HY, OLD, TR, FR)]
    paths += [ROOT / "input" / f for f in ("dem.zip", "extract.zip")]
    paths += [FR / f"{c}-observed.npz" for c in DATES]
    paths += [TR / f"{c}-margin.npz" for c in DATES]
    paths += [OLD / f"{c}-memory.npz" for c in DATES]
    paths += [
        Path(os.environ["SHAPE"]) / "sections.json",
        HY / "sonde.py",
        ROOT / "src/python/fdmr_adapters/cdec.py",
        ROOT / "src/regions/sf-bay-delta/dsm2.toml",
        TR.parent / "salinity_matched_reference/matched-evidence.tar.gz",
        ROOT / "build/grouped/fdmr_plugins/transport/__init__.py",
        SCRATCH / "engine/fdmr_plugins/transport/__init__.py",
    ]
    data["input_files"] = digest(paths)
    data["warm"] = {
        c: {
            k: v
            for k, v in read(ROOT / "hypothesis" / c / f"{c}-warm.json").items()
            if k in ("state", "truth", "water", "origin", "issue", "end", "package")
        }
        for c in DATES
    }
    files = [
        p
        for p in HOME.iterdir()
        if p.is_file()
        and (p.suffix in (".py", ".npz", ".json") or p.name.endswith("-plan.md"))
        and p.name != "receipts.json"
    ]
    data["study"] = {p.name: sha(p) for p in sorted(files)}
    data["largest_file"] = max(p.stat().st_size for p in files)
    assert data["largest_file"] < 7000000
    save("receipts.json", data)
    print(
        len(cache),
        len(files),
        data["largest_file"],
        data["cache_bytes"],
        data["cache_sha256"],
    )


if __name__ == "__main__":
    main()
