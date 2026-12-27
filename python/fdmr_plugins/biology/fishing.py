"""Fish habitat suitability, post-scour spawning hysteresis, area-specific legal
harvest status, and short-term 'When Fish Are Biting' + tissue-hangover advisory
inside the biology side-car (issues #19, #190, #264, #276, #294).

Applies a region's published-evidence niche and local evolutionary response rules
(`regions/<id>/fishing.toml`, every number with its source) to a published cycle's
daily fields, keeping three quantities explicitly distinct (#264):
1. Baseline habitat & seasonal presence (`reaches`, `best`, `best_score`),
2. Macro-climatic & post-flood bed-scour spawning readiness (`spawning_and_climate`),
3. Area-by-area legal harvest/retention rules (`legal_zones`) and short-term
   foraging / bite window + prey tissue contaminant advisories (`bite_advisory`).
"""

from __future__ import annotations

import math
import tomllib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import numpy as np

try:
    import fdmr_py as _native
except ImportError:  # pragma: no cover - Windows pure-Python test path
    _native = None

from . import biofilters
from .fields import daily, element_places


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "fishing.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def band_score(s: np.ndarray, bands: list[dict], migrating: bool, what: str = "salinity_bands") -> np.ndarray:
    """Each element's score for its salinity or temperature: the first band it
    is below, evaluated by `fdmr_math::biology::band_scores` (with exact pure-Python fallback)."""
    arr = np.asarray(s, dtype=float)
    tuples = [
        (float(b["below"]), float(b["score"]), float(b.get("score_in_migration", b["score"])))
        for b in bands
    ]
    for a, b in zip(tuples, tuples[1:]):
        if not (math.isfinite(a[0]) and math.isfinite(b[0])) or a[0] >= b[0]:
            raise ValueError(f"fishing.toml: {what} must be in rising order of `below`")
    if _native is not None and hasattr(_native, "biology_band_scores"):
        try:
            flat = _native.biology_band_scores(arr.ravel().tolist(), tuples, bool(migrating))
        except ValueError as exc:
            raise ValueError(f"fishing.toml: {what} must be in rising order of `below`") from exc
        return np.asarray(flat, dtype=float).reshape(arr.shape)

    flat_out = []
    for val in arr.ravel():
        if not math.isfinite(val):
            flat_out.append(float("nan"))
            continue
        matched = float("nan")
        for below, sc, sc_mig in tuples:
            if val < below:
                matched = sc_mig if migrating else sc
                break
        flat_out.append(matched)
    return np.asarray(flat_out, dtype=float).reshape(arr.shape)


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


def evaluate_legal_zone(w: dict, reach: str, day: str) -> dict[str, Any]:
    """Resolve area-specific legal targeting & retention rules for `(species, reach, day)`."""
    if w.get("kind") == "protected":
        return {
            "targeting_allowed": False,
            "retention_allowed": False,
            "mode": "protected_no_take",
            "inseason_check_required": True,
            "note": w.get("status", "Protected species: avoid targeting or retention."),
        }
    month = int(day[5:7])
    zones = w.get("legal_zones", {})
    zcfg = zones.get(reach, {})
    closed_months = zcfg.get("closed_months", w.get("closed_months", []))
    last_day = zcfg.get("season_last_day", w.get("season_last_day"))
    is_closed = (month in closed_months) or (bool(last_day) and day[5:7] == last_day[:2] and day[5:] > last_day)
    if is_closed:
        return {
            "targeting_allowed": False,
            "retention_allowed": False,
            "mode": "closed_season",
            "inseason_check_required": True,
            "note": zcfg.get("note", w.get("status", "Season closed in this area.")),
        }
    mode = str(zcfg.get("mode", w.get("default_legal_mode", "open_retention")))
    retention = mode == "open_retention"
    targeting = mode in ("open_retention", "catch_and_release_only")
    return {
        "targeting_allowed": targeting,
        "retention_allowed": retention,
        "mode": mode,
        "inseason_check_required": bool(zcfg.get("inseason_check_required", True)),
        "note": zcfg.get("note", w.get("status", "")),
    }


def evaluate_spawning_and_bite(
    w: dict,
    *,
    day: str,
    closed: bool,
    migrating: bool,
    habitat_top_score: int | None,
    cues: dict[str, Any],
    env_context: dict[str, Any],
    legal_by_reach: dict[str, dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Evaluate (1) macro-climate + post-flood bed-scour spawning hysteresis (#294)
    and (2) short-term 'When Fish Are Biting' + prey tissue-hangover advisory (#264).
    """
    oni_c = float(env_context.get("oni_c", 0.0))
    upwelling = float(env_context.get("upwelling_anomaly", 0.0))
    flow_pct = float(env_context.get("flow_percentile_365d", 0.5))
    clean_gravel = float(env_context.get("clean_spawning_gravel_state", 0.25))
    days_since_scour = float(env_context.get("days_since_scour", float("inf")))
    redd_hazard = float(env_context.get("redd_scour_hazard", 0.0))
    zoop_pulse = float(env_context.get("floodplain_zooplankton_pulse", 0.0))
    ssc_mg_l = env_context.get("ssc_mg_l")
    current_m_s = env_context.get("current_speed_m_s")
    do_mg_l = float(env_context.get("do_mg_l", 8.0))
    delta_temp_24h_c = float(env_context.get("delta_temp_24h_c", 0.0))
    hydro_limb = str(env_context.get("hydrograph_limb", "steady"))  # rising | peak_scour | receding | steady
    tissue_warnings: list[dict[str, Any]] = list(env_context.get("tissue_hangover_warnings", []))

    oni_sens = float(cues.get("oni_sensitivity", 0.0))
    upw_sens = float(cues.get("upwelling_sensitivity", 0.0))
    drought_sens = float(cues.get("drought_sensitivity", 0.0))
    drought_anom = 0.5 - min(max(flow_pct, 0.0), 1.0)
    climate_mult = min(max(1.0 + oni_sens * oni_c + upw_sens * upwelling + drought_sens * drought_anom, 0.30), 1.70)
    enso_phase = "el_nino" if oni_c >= 0.5 else ("la_nina" if oni_c <= -0.5 else "neutral")

    spawns_after_scour = bool(cues.get("spawns_after_bed_scour", False))
    scour_win = cues.get("post_scour_window_days", [2.0, 21.0])
    in_scour_receding = math.isfinite(days_since_scour) and float(scour_win[0]) <= days_since_scour <= float(scour_win[1])

    if not migrating:
        spawn_readiness = 0.0
        spawn_note = "outside_spawning_months"
    elif spawns_after_scour:
        if hydro_limb == "peak_scour":
            spawn_readiness = 0.35
            spawn_note = "holding_out_of_peak_scour_waiting_for_receding_limb"
        elif in_scour_receding and clean_gravel >= 0.50:
            spawn_readiness = min(1.0, (0.65 + 0.35 * clean_gravel) * climate_mult)
            spawn_note = "prime_post_scour_flushed_gravel_receding_limb"
        else:
            spawn_readiness = min(1.0, 0.45 * (0.5 + 0.5 * clean_gravel) * climate_mult)
            spawn_note = "awaiting_scour_or_flow_pulse"
    else:
        # Species that do NOT spawn on fresh flood scour (e.g. warm-water broadcast or structure spawners).
        if hydro_limb in ("peak_scour", "rising") and days_since_scour < 3.0:
            spawn_readiness = 0.15
            spawn_note = "suppressed_by_high_shear_flood_disturbance"
        else:
            spawn_readiness = min(1.0, 0.75 * climate_mult)
            spawn_note = "stable_flow_spawning_conditions"

    spawning_track = {
        "enso_phase": enso_phase,
        "climate_prior_multiplier": round(climate_mult, 3),
        "spawns_after_bed_scour": spawns_after_scour,
        "clean_spawning_gravel_state": round(clean_gravel, 3),
        "days_since_scour": None if not math.isfinite(days_since_scour) else round(days_since_scour, 1),
        "post_scour_spawning_readiness": round(spawn_readiness, 3),
        "redd_scour_hazard": round(redd_hazard, 3),
        "spawning_state": spawn_note,
    }

    # Track 2: Separately scored short-term "When Fish Are Biting" foraging advisory.
    any_open_targeting = any(z["targeting_allowed"] for z in legal_by_reach.values()) if legal_by_reach else (not closed)
    any_retention = any(z["retention_allowed"] for z in legal_by_reach.values())
    if closed or not any_open_targeting:
        return spawning_track, {
            "bite_score": 0,
            "bite_state": "closed_season",
            "retention_allowed_anywhere": False,
            "active_cues": ["Legal targeting closed across modeled reaches on this date."],
            "prey_tissue_warnings": tissue_warnings,
        }

    def advisory(score: int, state: str, signals: list[str], **extra: Any) -> dict[str, Any]:
        # Preserve independent water and tissue warnings, even without a habitat rating.
        available = habitat_top_score is not None
        return {
            "bite_score": score if available else None,
            "bite_state": state if available else "habitat_unavailable",
            "retention_allowed_anywhere": any_retention,
            "active_cues": signals if available else ["No habitat score is available for this day.", *signals],
            "prey_tissue_warnings": tissue_warnings,
            **extra,
        }

    base = (float(habitat_top_score or 0) / 100.0) * min(max(climate_mult, 0.5), 1.35)
    active_cues: list[str] = []
    bite_mult = 1.0

    # 1. Optic turbidity / clarity strike window (SSC mg/L).
    optic = cues.get("optic_ssc_mg_l")  # [clear_spooky_below, prime_upper, mud_blowout_above]
    if ssc_mg_l is not None and optic and len(optic) == 3:
        ssc_v = float(ssc_mg_l)
        if ssc_v >= float(optic[2]):
            return spawning_track, advisory(
                int(round(12 * min(base, 1.0))), "mud_blowout_lockout",
                [f"High turbidity ({ssc_v:.0f} mg/L >= {optic[2]:.0f} mg/L blowout limit) shuts down strike window."],
            )
        if float(optic[0]) <= ssc_v <= float(optic[1]):
            bite_mult *= 1.20
            active_cues.append(f"Water clarity in prime ambush strike band ({ssc_v:.0f} mg/L).")
        elif ssc_v < float(optic[0]):
            bite_mult *= 0.80
            active_cues.append(f"Ultra-clear water ({ssc_v:.0f} mg/L): fish cautious outside low-light/moving-tide windows.")

    # 2. Hydrograph limb & floodplain prey pulse.
    if hydro_limb == "receding":
        bite_mult *= 1.22
        active_cues.append("Receding hydrograph limb concentrating bait along channel edges and tributary mouths.")
    elif hydro_limb == "peak_scour":
        bite_mult *= 0.45
        active_cues.append("Peak flood scour dispersing fish into high-bank velocity refugia.")
    if zoop_pulse >= 0.40 and float(cues.get("floodplain_prey_boost", 0.0)) > 0.0:
        bite_mult *= 1.0 + 0.25 * zoop_pulse * float(cues["floodplain_prey_boost"])
        active_cues.append("Draining floodplain exporting 14-21 day invertebrate/baitfish food pulse.")

    # 3. Tidal/river current speed window.
    cur_win = cues.get("bite_current_m_s")  # [min_moving, max_comfortable]
    if current_m_s is not None and cur_win and len(cur_win) == 2:
        cv = abs(float(current_m_s))
        if float(cur_win[0]) <= cv <= float(cur_win[1]):
            bite_mult *= 1.15
            active_cues.append(f"Active feeding current ({cv:.2f} m/s).")
        elif cv < float(cur_win[0]):
            bite_mult *= 0.75
            active_cues.append("Dead-slack current lull.")
        else:
            bite_mult *= 0.65
            active_cues.append("Heavy current pushing fish tight to bottom/structure breaks.")

    # 4. Dissolved oxygen & cold-front shock gate.
    min_do = float(cues.get("min_do_mg_l", 5.0))
    if do_mg_l < min_do:
        return spawning_track, advisory(
            int(round(10 * min(base, 1.0))), "hypoxia_or_thermal_stress",
            [f"Dissolved oxygen ({do_mg_l:.1f} mg/L) below active feeding threshold ({min_do:.1f} mg/L)."],
        )
    if delta_temp_24h_c <= -2.0:
        bite_mult *= 0.72
        active_cues.append(f"Rapid 24-h cold-front water drop ({delta_temp_24h_c:.1f} C) slowing metabolism.")

    raw_bite = int(round(min(max(100.0 * base * bite_mult, 0.0), 100.0)))
    if raw_bite >= 75:
        state = "prime_bite_window"
    elif raw_bite >= 45:
        state = "good_moving_tide_bite"
    elif raw_bite >= 20:
        state = "fair_selective_bite"
    else:
        state = "slow_off_niche"

    return spawning_track, advisory(raw_bite, state, active_cues, prey_guild=cues.get("primary_prey_guild"))


def forecast(
    region_dir: Path,
    cdir: Path,
    index: dict,
    *,
    env_context: dict[str, Any] | None = None,
) -> dict | None:
    cfg = load(region_dir)
    if not cfg:
        return None
    ctx = dict(env_context or {})
    bf_cfg = biofilters.load_biofilters(region_dir)
    if bf_cfg and "tissue_hangover_warnings" not in ctx:
        # Attach static depuration half-life reference metadata for any linked benthic prey guilds.
        pol_meta = []
        for pid, pkin in bf_cfg.get("pollutants", {}).items():
            ke = float(pkin.get("ke_per_day_20c", 0.03))
            pol_meta.append({"pollutant": pid, "depuration_half_life_20c_days": round(math.log(2.0) / max(ke, 1e-5), 1)})
        ctx["biofilter_depuration_reference"] = pol_meta

    now = datetime.strptime(index["now"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    reaches = {r["id"]: r for r in index["reaches"]}
    days = sorted({d for r in index["reaches"] for d in r.get("time", {}).get("days", []) if d >= now.strftime("%Y-%m-%d")})
    places = {r: element_places(cdir, r) for r in reaches}
    out: dict = {
        "generated_for_cycle": index["cycle"],
        "now": index["now"],
        "days": days,
        "climate_context": {
            "oni_c": float(ctx.get("oni_c", 0.0)),
            "upwelling_anomaly": float(ctx.get("upwelling_anomaly", 0.0)),
            "flow_percentile_365d": float(ctx.get("flow_percentile_365d", 0.5)),
        },
        "species": {},
    }
    if "biofilter_depuration_reference" in ctx:
        out["biofilter_depuration_reference"] = ctx["biofilter_depuration_reference"]
    kinds = {"target": target, "protected": protected}
    for key, sp in cfg.items():
        if not isinstance(sp, dict) or "kind" not in sp:
            continue
        if sp["kind"] not in kinds:
            raise ValueError(f"fishing.toml [{key}]: kind {sp['kind']!r} is not one of {sorted(kinds)}")
        out["species"][key] = kinds[sp["kind"]](sp, cdir, reaches, days, places, ctx)
    out["rules"] = cfg
    return out


def target(w: dict, cdir: Path, reaches: dict, days: list[str], places: dict, env_context: dict[str, Any] | None = None) -> dict:
    """A species fished for: each day's habitat scores, best places, run cues,
    area-specific legal rules, post-scour spawning state, and bite-window advisory."""
    ctx = dict(env_context or {})
    cues = w.get("evolutionary_cues", {})
    sp: dict = {"name": w["name"], "status": w["status"], "kind": "target", "days": []}
    for day in days:
        month = int(day[5:7])
        closed = closed_on(w, day)
        season = 0.0 if closed else season_of(w, month)
        migrating = month in w.get("migration_months", [])
        legal_by_reach = {reach: evaluate_legal_zone(w, reach, day) for reach in w["reaches"] if reach in reaches}
        entry: dict[str, Any] = {
            "date": day,
            "season": round(season, 3),
            "closed": closed,
            "legal_zones": legal_by_reach,
            "reaches": {},
            "outside_caught_temperature": {},
            "migration": [],
        }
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
                    best.append({
                        "reach": reach,
                        "element": int(i),
                        "score": int(round(100 * score[i])),
                        "salinity": None if s is None else round(float(s[i]), 2),
                        "temperature": None if t is None else round(float(t[i]), 1),
                        **({"lon": pl[i][0], "lat": pl[i][1]} if pl and i < len(pl) else {}),
                    })
        entry["best"] = sorted(best, key=lambda b: -b["score"])[:10]
        top = max((v for sc in entry["reaches"].values() for v in sc if v is not None), default=None)
        entry["best_score"] = top
        entry["places_at_best"] = {r: sum(1 for v in sc if v == top) for r, sc in entry["reaches"].items()} if top is not None else {}

        before = (datetime.strptime(day, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
        day_ctx = dict(ctx)
        for reach in w.get("migration_rivers", []):
            q, q0 = daily(cdir, reach, day, "flow", quality=False), daily(cdir, reach, before, "flow", quality=False)
            if q is None or q0 is None:
                continue
            end, rise = float(q[-1]), float(q[-1] - q0[-1])
            if "hydrograph_limb" not in day_ctx:
                if rise >= w.get("migration_rise_m3s", 40.0):
                    day_ctx["hydrograph_limb"] = "rising"
                elif rise <= -0.5 * w.get("migration_rise_m3s", 40.0):
                    day_ctx["hydrograph_limb"] = "receding"
            if migrating and rise >= w["migration_rise_m3s"]:
                entry["migration"].append({"reach": reach, "flow_m3s": round(end, 1), "rise_m3s": round(rise, 1)})

        spawn_track, bite_track = evaluate_spawning_and_bite(
            w,
            day=day,
            closed=closed,
            migrating=migrating,
            habitat_top_score=top,
            cues=cues,
            env_context=day_ctx,
            legal_by_reach=legal_by_reach,
        )
        entry["spawning_and_climate"] = spawn_track
        entry["bite_advisory"] = bite_track
        sp["days"].append(entry)
    return sp


def protected(g: dict, cdir: Path, reaches: dict, days: list[str], places: dict, env_context: dict[str, Any] | None = None) -> dict:
    """A species to avoid: each day, the elements inside the ranges it has been tracked in,
    plus explicit no-take legal zone status."""
    sp = {"name": g["name"], "status": g["status"], "kind": "protected", "days": []}
    for day in days:
        month = int(day[5:7])
        legal_by_reach = {reach: evaluate_legal_zone(g, reach, day) for reach in g["reaches"] if reach in reaches}
        entry: dict[str, Any] = {
            "date": day,
            "in_season": month in g["months"],
            "legal_zones": legal_by_reach,
            "reaches": {},
        }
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
