"""Read-only snapshots, frozen experiment imports and common paired statistics."""

from __future__ import annotations

import importlib
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VALIDATION = HERE.parent
ROOT = VALIDATION.parents[1]
DATA = Path(os.environ.get("FDMR_EVIDENCE_ROOT", "/srv/fdmr-data"))
DB = (
    DATA / "obs.sqlite"
    if (DATA / "obs.sqlite").exists()
    else DATA / "store/fdmr.sqlite"
)
OUT = Path(os.environ.get("FDMR_RESULTS", HERE / "evidence"))
sys.path.insert(0, str(ROOT / "python"))


def experiment(number):
    (file,) = VALIDATION.glob(f"*/run_c{number}_*.py")
    sys.path.insert(0, str(file.parent))
    return importlib.import_module(file.stem)


def save(name, result):
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"{name}.json"
    target.write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            allow_nan=False,
            indent=2,
            default=lambda x: x.tolist(),
        )
        + "\n",
        encoding="utf-8",
    )
    print(name, "saved", flush=True)


def stamp(s):
    return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp())


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat().replace("+00:00", "Z")


def records(source, station, param, start, end, unit, path=DB):
    """Half-open UTC window. Keep source qualifiers for coverage and quality checks."""
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        rows = db.execute(
            """SELECT o.t,o.value,o.qualifier,s.unit FROM series s JOIN obs o ON o.series_id=s.id
               WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<? ORDER BY o.t""",
            (source, station, param, start, end),
        ).fetchall()
    if any(r[3] != unit for r in rows):
        raise ValueError(
            f"{station} {param} expected {unit}, got {set(r[3] for r in rows)}"
        )
    return [(t, x, flag) for t, x, flag, _ in rows if x is not None and np.isfinite(x)]


def stats(obs, model):
    a, b = np.asarray(obs, float), np.asarray(model, float)
    if a.shape != b.shape:
        raise ValueError("different clock lengths")
    keep = np.isfinite(a) & np.isfinite(b)
    if not keep.any():
        return {"n": 0}
    d = b[keep] - a[keep]
    return dict(
        n=int(keep.sum()),
        observed=float(a[keep].mean()),
        modeled=float(b[keep].mean()),
        bias=float(d.mean()),
        rmse=float(np.sqrt(np.mean(d * d))),
        centered=float(np.std(d)),
    )
