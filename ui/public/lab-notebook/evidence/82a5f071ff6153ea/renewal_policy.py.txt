"""Isolated, synthetic-only variants for a prolonged marine field outage.

The original caller still builds the final product. These wrappers do not
decide whether data are good enough to publish. They can postpone requests.
"""

from __future__ import annotations

import importlib.util
import os
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SOURCE_SHA = "877ec8e9ba8119258d385437c138dfc33a3aa4bcd6181daed29774567f0d3ef1"
POLICIES = ("control", "priority", "probe")


def frozen_sea():
    path = Path(os.environ.get("FDMR_SEA_BASELINE", ROOT / "python/fdmr_runner/sea.py"))
    if sha256(path.read_bytes()).hexdigest() != SOURCE_SHA:
        raise RuntimeError(
            "Supply the exact preregistered sea source via FDMR_SEA_BASELINE"
        )
    spec = importlib.util.spec_from_file_location(
        "fdmr_runner._synthetic_refresh", path
    )
    if not spec or not spec.loader:
        raise RuntimeError("Unable to load the original source")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def unsupported(sea, cfg, work, path, kind):
    """First invalid hour in one response, using the actual mesh and support.

    The screen covers precisely those surface and column quantities computed
    from one component. Joint depth consistency remains the assembler's job.
    In particular it does not use an old sibling as a substitute.
    """
    g = sea.grid.Grid.load(work / "grid.npz")
    mesh = sea.mesh.build(g)
    names = cfg["datasets"][kind]["variables"]
    raw = sea.cmems.read(path, names)
    if not np.array_equal(raw["lon"], g.lon[0]) or not np.array_equal(
        raw["lat"], g.lat[:, 0]
    ):
        raise ValueError("Static grid mismatch")
    if kind != "level":
        z = raw["depth"]
        if (
            z.ndim != 1
            or not len(z)
            or not np.isfinite(z).all()
            or z[0] < 0
            or not (np.diff(z) > 0).all()
        ):
            raise ValueError("Inconsistent depths")
        w = sea.level_weights(z, g.h, float(cfg.get("upper_m", 100.0)))
    for i, t in enumerate(raw["time"]):
        outputs = {}
        for n in names:
            v = raw[n][i]
            if kind == "level":
                if v.shape != g.shape:
                    raise ValueError("Grid shape mismatch")
                outputs[n] = v
            else:
                if v.shape != (len(z), *g.shape):
                    raise ValueError("Depth shape mismatch")
                outputs[n] = sea.column_mean(v, w)
                if kind in ("currents", "temperature"):
                    outputs[n + "_top"] = v[0]
        supported = sea.fields.on_mesh(mesh, outputs)
        if not all(np.isfinite(a).all() for a in supported.values()):
            return int(t)
    return None


def first_rejected(todo, ledger):
    """Use actual prior evidence only. A service error need not leave any."""
    rejected = {e["kind"] for e in ledger if "missing_on_mesh" in e}
    return next((i for i, x in enumerate(todo) if x[0] in rejected), None)


def policy(sea, label, events):
    """Return an alternate fetch callback for this synthetic process only."""
    if label not in POLICIES:
        raise ValueError(label)
    fetch = sea.fetch
    if label == "control":
        return fetch

    def request(cfg, work, cmd, todo, deadline, run=None, now=None, *, created=None):
        # Real external command execution is never permitted in this experiment.
        if not callable(run):
            raise TypeError("A test toolbox is required")
        records = sea.ledger(work)
        j = first_rejected(todo, records)
        if j is None:
            return fetch(cfg, work, cmd, todo, deadline, run, now, created=created)
        retry = todo[j]
        others = todo[:j] + todo[j + 1 :]
        events["priority"] = retry[0]
        if label == "priority":
            n = fetch(cfg, work, cmd, [retry], deadline, run, now, created=created)
            if n == 0:
                return 0
        else:
            # Keep the provisional replacement separate. A failed retry does
            # not remove the earlier sample or supersede any valid response.
            with TemporaryDirectory(dir=work) as tmp:
                stage = Path(tmp)
                n = fetch(cfg, stage, cmd, [retry], deadline, run, now)
                if n == 0:
                    return 0
                (entry,) = sea.ledger(stage)
                name = entry["file"]
                provisional = stage / "files" / name
                failed_at = unsupported(sea, cfg, work, provisional, entry["kind"])
                if failed_at is not None:
                    events["screen_rejected"] = True
                    raise sea.MissingSeaFields({name: failed_at})
                events["screen_reused"] = True
                # This one unmodified file retains its original fetch time.
                retained = work / "files" / name
                if retained.exists():
                    raise FileExistsError(name)
                provisional.rename(retained)
                sea.save_ledger(work, [*records, entry])
                if created is not None:
                    created.add(name)
        return n + fetch(cfg, work, cmd, others, deadline, run, now, created=created)

    return request
