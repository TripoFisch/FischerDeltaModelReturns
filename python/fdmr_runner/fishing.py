"""The sturgeon forecast (issue #19): where, day by day over the cycle's
forecast, the model predicts the conditions where a region's fish are
usually found. It says where conditions match, not that they bring the fish
(#190).

Applies the region's published-evidence rules (regions/<id>/fishing.toml,
every number with its source) to the cycle just published: each network
channel's and mesh node's daily mean salinity and temperature, and each
listed river's daily mean flow at its end. Writes `fishing.json` beside the
cycle's index (docs/format.md). Fits nothing: the rules are the sources'
(some months and ranges, since #190, the fish surveys' records, read by
hand and approved by the owner), and are checked against the surveys by
tools/validation/fish_history, not fitted at run time (the daily forecast is
not yet scored).

Per species (each table of fishing.toml with a `kind`) and day:
- a target species (`kind = "target"`, such as white sturgeon): a score 0-100 for every element of the
  listed reaches: the season (the month's share of catch, `monthly_catch_percent`,
  or its factor, `monthly_season`, each over the largest month's, or 1 in its
  `months`; 0 in a closed month and after `season_last_day`) times the salinity band
  (`salinity_bands`) and the temperature band (`temperature_bands`), each where
  the species has them. A river reach publishes no salinity: its water is fresh
  and is scored as 0 psu. Elements whose temperature is outside the range fish
  were caught in are listed, not scored down; listed rivers whose day's mean
  flow rises by the given amount over the day before, in the migration
  months, are flagged;
- a protected species (`kind = "protected"`, such as green sturgeon): the elements where it is found in the
  season and the temperature range (and salinity range, where it has one) it
  has been tracked in, to avoid.
"""

from __future__ import annotations

import json
import tomllib
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

import fdmr_py

DAY = 86_400


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "fishing.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def daily(cdir: Path, reach: str, day: str, field: str, quality: bool = True) -> np.ndarray | None:
    """The day's mean of one field, per element, or None if the cycle has none."""
    f = cdir / reach / f"{day}.{'quality.' if quality else ''}fdf"
    if not f.exists():
        return None
    _, _, n, _, steps, _, _, flds = fdmr_py.read_field_file(str(f))
    for name, _, vals in flds:
        if name == field:
            a = np.asarray(vals, dtype=float).reshape(steps, n)
            with np.errstate(invalid="ignore"):
                return np.nanmean(a, axis=0) if np.isfinite(a).any() else None
    return None


def band_score(s: np.ndarray, bands: list[dict], migrating: bool, what: str = "salinity_bands") -> np.ndarray:
    """Each element's score for its salinity or temperature: the first band it
    is below. The bands must be in order of their upper bounds (`below`), lowest first."""
    if any(a["below"] >= b["below"] for a, b in zip(bands, bands[1:])):
        raise ValueError(f"fishing.toml: {what} must be in rising order of `below`")
    out = np.full(s.shape, np.nan)
    for b in reversed(bands):  # the lowest band that holds wins
        v = b.get("score_in_migration", b["score"]) if migrating else b["score"]
        out = np.where(s < b["below"], v, out)
    return np.where(np.isfinite(s), out, np.nan)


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


def element_places(cdir: Path, reach: str) -> list[tuple[float, float]] | None:
    """A point for each element, to name where it is: a channel's middle vertex, a node."""
    g = cdir / "geometry" / f"{reach}.json"
    if not g.exists():
        return None
    d = json.loads(g.read_text(encoding="utf-8"))
    if "lon" in d and "lat" in d:
        return list(zip(d["lon"], d["lat"]))
    if "lines" in d and d.get("network"):
        return [tuple(line[len(line) // 2]) for line in d["lines"]]
    return None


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
                s = np.zeros_like(t)  # a river's water is fresh: it publishes no salinity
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
        # The bands are coarse, so many places share a score: say how many.
        top = max((v for sc in entry["reaches"].values() for v in sc if v is not None), default=None)
        entry["best_score"] = top
        entry["places_at_best"] = {r: sum(1 for v in sc if v == top) for r, sc in entry["reaches"].items()} if top is not None else {}
        # The day before is the cycle's too (its hindcast), so the first forecast day can be flagged.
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
                s = np.zeros_like(t)  # a river's water is fresh: it publishes no salinity
            if t is None or (s is None and "salinity_psu" in g):
                continue
            inside = (t >= g["temperature_c"][0]) & (t <= g["temperature_c"][1])
            if "salinity_psu" in g:  # a range only where the species has one
                inside &= (s >= g["salinity_psu"][0]) & (s <= g["salinity_psu"][1])
            entry["reaches"][reach] = [int(i) for i in np.flatnonzero(inside)]
        sp["days"].append(entry)
    return sp
