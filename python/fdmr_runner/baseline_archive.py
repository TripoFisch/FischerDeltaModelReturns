"""Freeze simple forecast competitors before publication, independent of later revisions.

The nominal issue bounds observation timestamps; capture bounds availability.
For a delayed publication these are different times, both retained explicitly.
Legacy issues are never backfilled as if their baseline had been recorded then.
"""

from __future__ import annotations

import hashlib
import json
import math
import zlib

import numpy as np

from . import baselines


def capture(store, point: dict, reach: dict, issue: int, recorded: int) -> dict:
    """Freeze the observations and fitted baselines available at issue time."""
    origin = min(issue, recorded)
    rows = store.snapshot_values(point["source"], point["site"], point["parameter"],
                                 origin - baselines.TIDE_DAYS * baselines.DAY,
                                 origin + 1, recorded)
    rows = [list(row) for row in rows if math.isfinite(row[1])]
    unit = store.unit(point["source"], point["site"], point["parameter"])
    encoded = json.dumps({"unit": unit, "rows": rows}, separators=(",", ":"), allow_nan=False).encode()
    times = np.array([row[0] for row in rows], dtype=np.int64)
    values = np.array([row[1] for row in rows], dtype=float)
    relation = point.get("relation")
    if relation:
        relation = json.loads(relation) if isinstance(relation, str) else relation
        values = baselines.related_values(values, relation)
    tidal = reach.get("kind") in baselines.TIDAL_REACHES and point["parameter"] in baselines.TIDAL_QUANTITIES
    fit = baselines.fit_tide(times, values, origin) if tidal else None
    return {"schema": 1, "origin": origin, "captured_at": recorded,
            "availability": "stored by capture; observation timestamps through nominal issue or earlier capture",
            "unit": unit, "relation": relation, "history_count": len(rows),
            "history_sha256": hashlib.sha256(encoded).hexdigest(),
            "history_zlib_hex": zlib.compress(encoded).hex(),
            "persistence": baselines.persistence(times, values, origin), "tidal": tidal,
            "harmonic_coefficients": fit[0].tolist() if fit else None,
            "harmonic_residual": fit[1] if fit else None,
            "harmonic_frequencies_rad_s": baselines.TIDE_FREQUENCIES.tolist()}


def predict(state: dict, target: int, published: int | None) -> tuple[float | None, float | None, float | None]:
    """Use stored coefficients and frequencies, never recompute from revised observations."""
    def scalar(value):
        return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)

    if (not isinstance(state, dict) or state.get("schema") != 1
            or not scalar(state.get("origin")) or not scalar(state.get("captured_at"))
            or state["origin"] > state["captured_at"]
            or (published is not None and state["captured_at"] > published)):
        raise ValueError("baseline snapshot is unsupported or was captured after publication")
    for name in ("persistence", "harmonic_residual"):
        if name not in state or (state[name] is not None and not scalar(state[name])):
            raise ValueError(f"invalid baseline {name}")
    frequencies = state.get("harmonic_frequencies_rad_s")
    if not isinstance(frequencies, list) or len(frequencies) != 4 or not all(scalar(f) and f > 0 for f in frequencies):
        raise ValueError("invalid baseline harmonic frequencies")
    if "harmonic_coefficients" not in state:
        raise ValueError("missing baseline harmonic coefficients")
    coefficients = state["harmonic_coefficients"]
    harmonic = corrected = None
    if coefficients is not None:
        if not isinstance(coefficients, list) or len(coefficients) != 9 or not all(scalar(c) for c in coefficients):
            raise ValueError("invalid baseline harmonic coefficients")
        phases = (target - state["origin"]) * np.asarray(frequencies)
        harmonic = float(np.r_[1., np.cos(phases), np.sin(phases)] @ coefficients)
        if state["harmonic_residual"] is not None:
            corrected = harmonic + state["harmonic_residual"]
    if any(value is not None and not scalar(value) for value in (harmonic, corrected)):
        raise ValueError("nonfinite baseline prediction")
    return state["persistence"], harmonic, corrected
