"""Preserve identifiers and compact predictions. Never copy unrelated workspace data."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ST = Path(os.environ["ST"])
RAW = ST / "raw"
ROOT = Path(os.environ["ROOT"])


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def levels(sample):
    water = np.load(ST / f"water-{sample}-1.npz")
    orbit = np.load(ST / f"orbit-{sample}-1.npz")
    np.testing.assert_array_equal(water["t"], orbit["t"])
    np.savez_compressed(
        HERE / f"{sample}-levels.npz",
        t=water["t"],
        control=water["control"],
        long=orbit["long"],
        secondary=orbit["long_both"],
    )
    for p in sorted(ST.glob(f"s?????*-{sample}-1.npz")):
        loc = p.name.split("-")[0]
        if not loc.startswith(("s06010", "s08010", "s09010", "s10010")):
            continue
        m = np.load(p)
        ext = np.load(ST / ("extra-" + p.name))
        np.testing.assert_array_equal(m["t"], ext["t"])
        # Predictions in m/s. Native observations and external predictions
        # can be recovered at full precision from indices in the input files.
        np.savez_compressed(
            HERE / f"{sample}-{loc}.npz",
            t=m["t"],
            indices=m["indices"],
            control=m["control"],
            mixed=m["mixed"],
            quadratic=ext["quadratic"],
        )


def static_inputs():
    inputs = ["python/fdmr_plugins/fvcom/extend.py"]
    inputs += [
        "regions/sf-bay-delta/" + n
        for n in (
            "display_water.json",
            "shoreline_esi.json",
            "marsh_storage.json",
            "marsh.toml",
            "bay.toml",
        )
    ]
    return {name: digest(ROOT / name) for name in inputs}


def inventory():
    items = {}
    for f in sorted(RAW.glob("*.stamp")):
        name = f.name[:-6]
        if name.startswith("river-") or name.endswith(("-pressure", "-dwr")):
            continue
        record = json.loads(f.read_bytes())
        if record["sha256"] != digest(RAW / name):
            raise ValueError(name)
        items[name] = record
    for f in sorted(RAW.glob("*.unavailable")):
        if not f.name.startswith("river-") and not f.name.endswith(
            ("-pressure.unavailable", "-dwr.unavailable")
        ):
            items[f.name] = json.loads(f.read_bytes())
    for f in sorted(RAW.glob("october-files-*.json")):
        items[f.name] = json.loads(f.read_bytes())
    return items


def run():
    for sample in ("develop", "transfer"):
        levels(sample)
    versions = {
        pkg: importlib.metadata.version(pkg)
        for pkg in (
            "numpy",
            "scipy",
            "utide",
            "h5py",
            "pyproj",
            "shapely",
            "rasterio",
            "pytest",
            "ruff",
        )
    }
    traces = {
        f.name: digest(f)
        for f in sorted(HERE.glob("*.npz"))
        if f.name.startswith(("fit-", "develop-", "transfer-", "forecasts."))
    }
    report = {
        "python": platform.python_version(),
        "versions": versions,
        "files": static_inputs(),
        "raw": inventory(),
        "traces": traces,
        "locked": digest(HERE / "locked.sha256"),
    }
    (HERE / "receipts.json").write_text(json.dumps(report, indent=1) + "\n")
    print(versions, len(report["raw"]), len(traces))


if __name__ == "__main__":
    run()
