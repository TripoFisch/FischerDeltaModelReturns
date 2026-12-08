"""Fish habitat suitability and run-cue evaluation inside the biology side-car
(issues #19, #190, #276).

Applies a region's published-evidence niche rules (`regions/<id>/fishing.toml`,
every number with its source) to a published cycle's daily mean salinity,
temperature and river discharge, delegating band scoring to the Rust math
library (`fdmr_py.biology_band_scores`). Writes `fishing.json` beside the
cycle's index (`docs/format.md`). Fits nothing at runtime.
"""

from __future__ import annotations

import tomllib
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

import fdmr_py

from .fields import daily, element_places


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "fishing.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def band_score(s: np.ndarray, bands: list[dict], migrating: bool, what: str = "salinity_bands") -> np.ndarray:
    """Each element's score for its salinity or temperature: the first band it
    is below, evaluated by `fdmr_math::biology::band_scores`."""
    arr = np.asarray(s, dtype=float)
    tuples = [
        (float(b["below"]), float(b["score"]), float(b.get("score_in_migration", b["score"])))
        for b in bands
    ]
    try:
        flat = fdmr_py.biology_band_scores(arr.ravel().tolist(), tuples, bool(migrating))
    except ValueError as exc:
        raise ValueError(f"fishing.toml: {what} must be in rising order of `below`") from exc
    return np.asarray(flat, dtype=float).reshape(arr.shape)


salinity_score = band_score


def season_of(w: dict, month: int) -> float:
    """The month's season factor: its share of catch over the largest month's
    (`monthly_catch_percent`), its factor over the largest (`monthly_season`),
    or 1 in the species' months; 0 when closed."""
    if month in w.get("closed_months", []):
        return 0.0
    for key in ("monthly_catch_percent", "monthly_season"):
        if key in w:
            return w[key][month - 1] / max(w[key])
    return 1.0 if month in w["months"] else 0.0


def closed_on(w: dict, day: str) -> bool:
    """Whether the season is closed on a day (YYYY-MM-DD): a closed month, or a
    day after `season_last_day` (MM-DD) in that day's month."""
    if int(day[5:7]) in w.get("closed_months", []):
        return True
    last = w.get("season_last_day")
    return bool(last) and day[5:7] == last[:2] and day[5:] > last


def forecast(region_dir: Path, cdir: Path, index: dict) -> dict | None:
    cfg = load(region_dir)
    if not cfg:
        return None
    now = datetime.strptime(index["now"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    reaches = {r["id"]: r for r in index["reaches"]}
    days = sorted({d for r in index["reaches"] for d in r.get("time", {}).get("days", []) if d >= now.strftime("%Y-%m-%d")})
    places = {r: element_places(cdir, r) for r in reaches}
    out: dict = {"generated_for_cycle": index["cycle"], "now": index["now"], "days": days, "species": {}}
    kinds = {"target": target, "protected": protected}
    for key, sp in cfg.items():
        if not isinstance(sp, dict) or "kind" not in sp:
            continue
        if sp["kind"] not in kinds:
            raise ValueError(f"fishing.toml [{key}]: kind {sp['kind']!r} is not one of {sorted(kinds)}")
        out["species"][key] = kinds[sp["kind"]](sp, cdir, reaches, days, places)
    out["rules"] = cfg
    return out


def target(w: dict, cdir: Path, reaches: dict, days: list[str], places: dict) -> dict:
    """A species fished for: each day's scores, best places and run cues."""
    sp: dict = {"name": w["name"], "status": w["status"], "kind": "target", "days": []}
    for day in days:
        month = int(day[5:7])
        closed = closed_on(w, day)
        season = 0.0 if closed else season_of(w, month)
        migrating = month in w.get("migration_months", [])
        entry = {"date": day, "season": round(season, 3), "closed": closed, "reaches": {}, "outside_caught_temperature": {}, "migration": []}
        best = []
        for reach in w["reaches"]:
            if reach not in reaches:
                continue
            s, t = daily(cdir, reach, day, "salinity"), daily(cdir, reach, day, "temperature")
            if s is None and t is not None and reaches[reach].get("kind") == "river-routing":
                s = np.zeros_like(t)
            if (s is None and "salinity_bands" in w) or (t is None and "temperature_bands" in w) or (s is None and t is None):
                continue
            score = np.full((s if s is not None else t).shape, season)
            if "salinity_bands" in w:
                score = score * band_score(s, w["salinity_bands"], migrating)
            if "temperature_bands" in w:
                score = score * band_score(t, w["temperature_bands"], migrating, "temperature_bands")
            entry["reaches"][reach] = [None if not np.isfinite(v) else int(round(100 * v)) for v in score]
            if t is not None and "caught_temperature_c" in w:
                lo, hi = w["caught_temperature_c"]
                entry["outside_caught_temperature"][reach] = int(np.sum((t < lo) | (t > hi)))
            pl = places.get(reach)
            for i in np.argsort(-np.nan_to_num(score, nan=-1))[:10]:
                if np.isfinite(score[i]):
                    best.append({"reach": reach, "element": int(i), "score": int(round(100 * score[i])),
                                 "salinity": None if s is None else round(float(s[i]), 2), "temperature": None if t is None else round(float(t[i]), 1),
                                 **({"lon": pl[i][0], "lat": pl[i][1]} if pl and i < len(pl) else {})})
        entry["best"] = sorted(best, key=lambda b: -b["score"])[:10]
        top = max((v for sc in entry["reaches"].values() for v in sc if v is not None), default=None)
        entry["best_score"] = top
        entry["places_at_best"] = {r: sum(1 for v in sc if v == top) for r, sc in entry["reaches"].items()} if top is not None else {}
        before = (datetime.strptime(day, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
        for reach in w.get("migration_rivers", []):
            q, q0 = daily(cdir, reach, day, "flow", quality=False), daily(cdir, reach, before, "flow", quality=False)
            if q is None or q0 is None or not migrating:
                continue
            end, rise = float(q[-1]), float(q[-1] - q0[-1])
            if rise >= w["migration_rise_m3s"]:
                entry["migration"].append({"reach": reach, "flow_m3s": round(end, 1), "rise_m3s": round(rise, 1)})
        sp["days"].append(entry)
    return sp


def protected(g: dict, cdir: Path, reaches: dict, days: list[str], places: dict) -> dict:
    """A species to avoid: each day, the elements inside the ranges it has been tracked in."""
    sp = {"name": g["name"], "status": g["status"], "kind": "protected", "days": []}
    for day in days:
        month = int(day[5:7])
        entry = {"date": day, "in_season": month in g["months"], "reaches": {}}
        for reach in g["reaches"]:
            if reach not in reaches or month not in g["months"]:
                continue
            s, t = daily(cdir, reach, day, "salinity"), daily(cdir, reach, day, "temperature")
            if s is None and t is not None and reaches[reach].get("kind") == "river-routing":
                s = np.zeros_like(t)
            if t is None or (s is None and "salinity_psu" in g):
                continue
            inside = (t >= g["temperature_c"][0]) & (t <= g["temperature_c"][1])
            if "salinity_psu" in g:
                inside &= (s >= g["salinity_psu"][0]) & (s <= g["salinity_psu"][1])
            entry["reaches"][reach] = [int(i) for i in np.flatnonzero(inside)]
        sp["days"].append(entry)
    return sp
