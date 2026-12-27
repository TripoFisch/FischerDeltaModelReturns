"""Summarize the published model fields at issue time. Never open observations."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
import time

REGIONS = (
    "sf-bay-delta",
    "columbia",
    "puget-sound",
    "ny-harbor",
    "rhine-meuse",
    "bosporus",
    "mississippi-atchafalaya",
    "humboldt-bay",
    "venice-lagoon",
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frame(base, slug):
    import numpy as np
    import fdmr_py

    # Resolve the public pointer just once. The Delta publishes a separate variant.
    cycle = (base / slug / "current").resolve(strict=True)
    folder = cycle / "versions/ours" if slug == "sf-bay-delta" else cycle
    idx = folder / "index.json"
    meta = json.loads(idx.read_bytes())
    assert meta["region"] == slug
    origin = datetime.fromisoformat(meta["now"])
    assert origin.tzinfo is not None
    t = int(origin.timestamp())
    result = dict(
        cycle=cycle.name,
        now=t,
        sha256=sha(idx),
        version=meta.get("model_version"),
        fields={r["id"]: r.get("quality_fields", []) for r in meta["reaches"]},
    )
    if "tidal" not in result["fields"]:
        result["status"] = "separate solver"
        return result
    day = datetime.fromtimestamp(t, timezone.utc).date().isoformat()
    path = folder / "tidal" / (day + ".quality.fdf")
    if not path.is_file():
        result["status"] = "file missing"
        return result
    name, _, n, _, steps, start, spacing, fields = fdmr_py.read_field_file(str(path))
    assert name == "tidal:quality" and 0 <= t - start < steps * spacing
    i = (t - start) // spacing
    result.update(
        file=path.name,
        file_sha256=sha(path),
        frame=start + i * spacing,
        interval_s=spacing,
        cells=n,
        units={key: unit for key, unit, _ in fields},
    )
    for key, unit, raw in fields:
        if key != "salinity":
            continue
        values = np.asarray(raw, dtype=float).reshape(steps, n)[i]
        v = values[np.isfinite(values)]
        assert unit == "psu"
        result["salinity"] = (
            dict(n=len(v), low=float(v.min()), median=float(np.median(v)), high=float(v.max()))
            if len(v)
            else None
        )
    result["status"] = "sampled" if "salinity" in result else "no salinity"
    return result


if __name__ == "__main__":
    base = Path(sys.argv[1])
    print(
        json.dumps(
            dict(retrieved=int(time.time()), published={s: frame(base, s) for s in REGIONS}), allow_nan=False
        )
    )
