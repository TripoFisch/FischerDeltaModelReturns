"""Fill absent future rain with one captured, complete GEFS ensemble.

Measured rain and the local NWS forecast remain shared by every member.
These are conditional rainfall scenarios for ungauged lowland catchments,
not a joint ensemble of river operations, initial conditions and weather.
"""

from __future__ import annotations

import math
import re

import numpy as np

from fdmr_adapters import gefs

HOUR = 3600
OUTLOOK_HOURS = 14 * 24


def configuration(raw: dict) -> dict | None:
    """Validate the optional region setting, including its local cache name."""
    if not raw or not raw.get("enabled", False):
        return None
    cache = raw.get("cache", "gefs")
    age = raw.get("max_issue_age_hours", 48)
    if (raw.get("source") != "gefs" or not isinstance(cache, str)
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", cache)
            or isinstance(age, bool) or not isinstance(age, (int, float))
            or not math.isfinite(age) or not 0 < age <= 48):
        raise ValueError("weather_ensemble needs source=gefs, a local cache name and issue age in (0, 48] hours")
    return {"cache": cache, "max_issue_age_hours": age}


def fill(store, gauge: dict, rain: list[float | None], start: int, now: int,
         use_forecast: bool) -> tuple[np.ndarray, dict]:
    """Return member x hour depths, retaining NaN for every unsupported hour.

    Never access the network, use a forecast to fill past rain, combine cycles,
    or accept a cycle collected/imported after the requested origin.
    """
    base = np.array([np.nan if v is None else v for v in rain], dtype=float)
    info = {"status": "disabled", "hours": 0}
    config = gauge.get("weather_ensemble")
    if not config or not use_forecast:
        return base[None, :], info
    eligible_hours = np.isnan(base) & (start + np.arange(len(base)) * HOUR >= now)
    if not eligible_hours.any():
        return base[None, :], {**info, "status": "not_needed"}
    info["status"] = "unavailable"
    if store.folder is None:
        return base[None, :], {**info, "reason": "no filesystem cache beside the store"}
    try:
        archive = gefs.Archive(store.folder / config["cache"])
        cycle = archive.latest(
            config["areas"], as_of=now,
            required_end=max(start + len(base) * HOUR, now + OUTLOOK_HOURS * HOUR),
            max_issue_age_s=int(config["max_issue_age_hours"] * HOUR))
        if cycle is None:
            return base[None, :], {**info, "reason": "no complete captured cycle covers the 14-day outlook within the age limit",
                                  "rejected_cycles": archive.read_errors}
        members = cycle.hourly(f"catchment:{gauge['id']}", start, len(base))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return base[None, :], {**info, "reason": f"invalid GEFS cache: {exc}"}
    use = eligible_hours & np.isfinite(members).all(axis=0)
    result = np.repeat(base[None, :], len(cycle.members), axis=0)
    result[:, use] = members[:, use]
    return result, {
        "status": "used" if use.any() else "not_needed", "hours": int(use.sum()),
        "issue": cycle.issue, "captured_at": cycle.complete_at,
        "available_at": max(cycle.complete_at, cycle.manifest.get("imported_at", cycle.complete_at)),
        "members": list(cycle.members), "valid_to": int(cycle.interval_end[-1]),
        "arrays_sha256": cycle.manifest["arrays_sha256"],
        "rejected_cycles": cycle.selection_errors,
        "runoff_statistic": "mean of separately routed member runoff",
        "scope": "conditional weather only; NWS first; uncalibrated; lowland precipitation treated as liquid rain",
    }
