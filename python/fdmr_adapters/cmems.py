"""Copernicus Marine (CMEMS): its models' fields, cut to a box (issue #148).

Read through Copernicus Marine's own toolbox, run as a separate program
(`copernicusmarine`, kept in a venv of its own on the runner, so that its
dependencies never touch the cycle's): its `subset` command cuts a dataset to
a box, a time window and a depth range and writes netCDF-4, which is read
here with h5py (netCDF-4 is HDF5). Downloading needs a Copernicus Marine
account. The toolbox finds the account's credentials itself (its own
configuration file, made by `copernicusmarine login`); nothing here reads,
passes or keeps them. Its `describe` command, which needs no account, gives
a dataset's coordinates (how far its forecast reaches).

The datasets are named by their ids in Copernicus Marine's catalogue, a
variable by its short name (CF standard names in the files). Read 1 Dec 2026
with toolbox 2.5.2.

References: ref:cmems_nws_phy (references.toml).
"""

from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SOURCE = "cmems"
TIMEOUT_S = 900  # one toolbox call at most this long (FDMR's choice: a week of hourly 3D fields on a small box takes a few minutes)
UNITS_S = {"seconds": 1.0, "minutes": 60.0, "hours": 3600.0, "days": 86_400.0, "milliseconds": 1e-3}


class Failed(RuntimeError):
    """The toolbox did not give what was asked (its message, cut short)."""


def iso(t: int) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def subset_args(dataset: str, variables: list[str], box: tuple[float, float, float, float], out: Path,
                t0: int | None = None, t1: int | None = None, depth: tuple[float, float] | None = None,
                part: str | None = None) -> list[str]:
    """The `subset` command's arguments: `box` (west, south, east, north)."""
    w, s, e, n = box
    args = ["subset", "--dataset-id", dataset]
    for v in variables:
        args += ["--variable", v]
    args += ["--minimum-longitude", f"{w}", "--maximum-longitude", f"{e}",
             "--minimum-latitude", f"{s}", "--maximum-latitude", f"{n}"]
    if t0 is not None:
        args += ["--start-datetime", iso(t0), "--end-datetime", iso(t1)]
    if depth is not None:
        args += ["--minimum-depth", f"{depth[0]}", "--maximum-depth", f"{depth[1]}"]
    if part:
        args += ["--dataset-part", part]
    args += ["--output-directory", str(out.parent), "--output-filename", out.name, "--overwrite",
             "--netcdf-compression-level", "1", "--disable-progress-bar", "--log-level", "WARN"]
    return args


def subset(binary: str, dataset: str, variables: list[str], box: tuple[float, float, float, float], out: Path,
           t0: int | None = None, t1: int | None = None, depth: tuple[float, float] | None = None,
           part: str | None = None, run=subprocess.run, timeout_s: float = TIMEOUT_S) -> Path:
    """Cut `dataset` to the box (and window, depths) into `out` (netCDF-4)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    r = run([binary, *subset_args(dataset, variables, box, out, t0, t1, depth, part)],
            capture_output=True, text=True, timeout=timeout_s)
    if r.returncode != 0 or not out.exists():
        raise Failed(f"{dataset}: {(r.stderr or r.stdout or '').strip()[-400:]}")
    return out


def time_range(binary: str, dataset: str, run=subprocess.run) -> tuple[int, int]:
    """The dataset's first and last times (s since 1970, UTC), from the
    catalogue (`describe`: no account needed)."""
    r = run([binary, "describe", "--dataset-id", dataset, "--return-fields", "datasets"],
            capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise Failed(f"describe {dataset}: {(r.stderr or '').strip()[-400:]}")
    for p in json.loads(r.stdout).get("products", []):
        for ds in p.get("datasets", []):
            if ds.get("dataset_id") != dataset:
                continue
            for part in ds["versions"][-1]["parts"]:
                for s in part["services"]:
                    for v in s.get("variables", []):
                        for c in v.get("coordinates", []):
                            if c.get("coordinate_id") == "time":
                                k = UNITS_S[c.get("coordinate_unit", "milliseconds").split()[0]]
                                return int(c["minimum_value"] * k), int(c["maximum_value"] * k)
    raise Failed(f"describe {dataset}: no time coordinate")


def seconds(values: np.ndarray, units: str) -> np.ndarray:
    """CF times ("<unit> since <date>") as s since 1970, UTC."""
    m = re.match(r"\s*(\w+)\s+since\s+(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?))?", units)
    if not m or m.group(1) not in UNITS_S:
        raise ValueError(f"time units {units!r}")
    clock = (m.group(3) or "00:00:00").split(".")[0]
    clock = clock if clock.count(":") == 2 else clock + ":00"
    epoch = datetime.fromisoformat(f"{m.group(2)}T{clock}+00:00").timestamp()
    return np.round(epoch + np.asarray(values, dtype=float) * UNITS_S[m.group(1)]).astype(np.int64)


def _text(a) -> str:
    if isinstance(a, bytes):
        return a.decode()
    if isinstance(a, np.ndarray):
        return _text(a.item() if a.size == 1 else a.tolist())
    return str(a)


class MissingVariable(KeyError):
    """A required field was absent from an otherwise readable subset."""


def read(path: Path, names: list[str], required: tuple[str, ...] = ()) -> dict[str, np.ndarray]:
    """A subset file's variables (float32, NaN where filled, scale and
    offset applied) and its coordinates: `time` (s since 1970, UTC), `depth` (m,
    down), `lat`, `lon` (1D), each where the file has it."""
    import h5py

    out: dict[str, np.ndarray] = {}
    with h5py.File(path, "r") as f:
        for name in (*required, *names):
            if name not in f:
                raise MissingVariable(name)
        for key, name in (("lat", "latitude"), ("lon", "longitude"), ("depth", "depth")):
            if name in f:
                out[key] = np.asarray(f[name][...], dtype=float)
        if "time" in f:
            out["time"] = seconds(f["time"][...], _text(f["time"].attrs["units"]))
        for n in names:
            v = f[n]
            a = np.asarray(v[...], dtype=float)
            fill = v.attrs.get("_FillValue")
            if fill is not None:
                a = np.where(a == float(np.asarray(fill).ravel()[0]), np.nan, a)
            a = a * float(np.asarray(v.attrs.get("scale_factor", 1.0)).ravel()[0]) + float(np.asarray(v.attrs.get("add_offset", 0.0)).ravel()[0])
            out[n] = np.where(np.abs(a) > 1e30, np.nan, a).astype(np.float32)
    return out
