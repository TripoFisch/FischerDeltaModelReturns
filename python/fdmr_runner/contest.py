"""Score archived predictions and comparators on the same observed targets.

    python -m fdmr_runner.contest LEDGER STORE OUTPUT [--now UTC_SECONDS] [--window-days 30]
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import tempfile
import time
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import asdict, dataclass
from itertools import combinations
from pathlib import Path

import numpy as np

from fdmr_store import Value

from . import baseline_archive, ledger

from .baselines import (
    DAY, HOUR, TIDAL_QUANTITIES, TIDAL_REACHES, TIDE_DAYS,
    fit_tide as _fit_tide, harmonics as _harmonics,
)

VERSION_KEYS = ("code", "region", "calibration")
LEAD_COLUMNS = ("nominal_lead_hours", "pairs", "observations", "min_elapsed_lead_hours", "max_elapsed_lead_hours")


def _read_only(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)
    db.execute("PRAGMA query_only=ON")
    db.execute("BEGIN")
    return db


class _Observations:
    """Read-only subset of the store interface used by ledger._readings."""

    def __init__(self, db: sqlite3.Connection):
        self.db = db

    def values(self, source, site, parameter, start, end, present=False):
        rows = self.db.execute(
            "SELECT o.t, o.value, o.qualifier FROM obs o JOIN series s ON s.id=o.series_id "
            "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<? "
            "AND o.value IS NOT NULL ORDER BY o.t", (source, site, parameter, start, end)
        )
        return [Value(t, v, qualifier) for t, v, qualifier in rows if np.isfinite(v)]

    def unit(self, source, site, parameter):
        row = self.db.execute(
            "SELECT unit FROM series WHERE source=? AND site=? AND parameter=?", (source, site, parameter)
        ).fetchone()
        return row[0] if row else None


@dataclass(frozen=True)
class _Point:
    reach: str
    source: str
    site: str
    parameter: str
    field: str
    element: int
    name: str | None
    relation: str | None
    quantity: str
    unit: str | None

    @property
    def physical(self) -> tuple:
        # An element index is specific to each model grid. The observation,
        # physical field, reach and conversion define the same check.
        return self.reach, self.source, self.site, self.parameter, self.field, self.relation, self.unit


@dataclass(frozen=True)
class _Cycle:
    issue: int
    kind: str
    recorded: int
    made: dict
    published: int | None = None

    @property
    def version(self) -> tuple:
        version = self.made.get("model_version") or {}
        # Unfingerprinted archives can still be scored per issue.
        return (*[version.get(key) for key in VERSION_KEYS], None if version.get("code") else self.issue)

    @property
    def live(self) -> bool:
        return self.kind == "live" or self.kind.startswith("live:")

    @property
    def origin(self) -> int:
        return min(self.issue, self.recorded) if self.recorded > 0 else self.issue


@dataclass(frozen=True)
class _Pair:
    cycle: _Cycle
    target: int
    observed_at: int
    observation: float
    model: float
    source: float | None
    persistence: float | None
    harmonic: float | None
    harmonic_residual: float | None
    tidal: bool
    baseline_kind: str = "reconstructed_revised_history"

    @property
    def lead(self) -> int:
        return self.target - self.cycle.issue


def _version(version: tuple) -> dict:
    result = dict(zip(VERSION_KEYS, version))
    if version[-1] is not None:
        result["unfingerprinted_issue"] = version[-1]
    return result


def _metrics(errors: np.ndarray) -> dict:
    return {
        "rmse": float(np.sqrt(np.mean(errors ** 2))),
        "mae": float(np.mean(np.abs(errors))),
        "bias": float(np.mean(errors)),
    }


def _support(pairs: list[_Pair], other: list[_Pair] | None = None) -> dict:
    issues = {p.cycle.issue for p in pairs}
    targets = {p.target for p in pairs}
    observed = {p.observed_at for p in pairs}
    nominal = [p.lead for p in pairs]
    publications = [*pairs, *(other or [])]
    elapsed = [p.target - p.cycle.published for p in publications if p.cycle.published is not None]
    return {
        "pairs": len(pairs), "observations": len(observed), "issue_cycles": len(issues),
        "issue_days": len({t // DAY for t in issues}), "target_times": len(targets),
        "target_days": len({t // DAY for t in targets}), "observation_days": len({t // DAY for t in observed}),
        "nominal_lead_hours": [min(nominal) / HOUR, max(nominal) / HOUR] if nominal else None,
        "elapsed_lead_hours": [min(elapsed) / HOUR, max(elapsed) / HOUR] if elapsed else None,
    }


def _lead_coverage(pairs: list[_Pair], other: list[_Pair] | None = None) -> list[list]:
    leads = defaultdict(list)
    other_leads = defaultdict(list)
    for pair in pairs:
        leads[pair.lead].append(pair)
    for pair in other or []:
        other_leads[pair.lead].append(pair)
    result = []
    for lead, rows in sorted(leads.items()):
        support = _support(rows, other_leads.get(lead))
        result.append([lead / HOUR, support["pairs"], support["observations"],
                       *(support["elapsed_lead_hours"] or [None, None])])
    return result


def _compare(pairs: list[_Pair], names: tuple[str, ...], empty_status: str) -> dict:
    shared = [p for p in pairs if all(getattr(p, name) is not None for name in names)]
    if not shared:
        return {"status": empty_status, "support": {"pairs": 0}}
    obs = np.array([p.observation for p in shared])
    scores = {name: _metrics(np.array([getattr(p, name) for p in shared]) - obs) for name in ("model", *names)}
    skills = {name: 1 - scores["model"]["rmse"] / scores[name]["rmse"] if scores[name]["rmse"] else None
              for name in names}
    return {"status": "matched", "support": _support(shared), **scores, "skill": skills}


def _summarize(pairs: list[_Pair]) -> dict:
    tidal = any(p.tidal for p in pairs)
    return {
        "support": _support(pairs), "leads": _lead_coverage(pairs),
        "baseline_provenance": pairs[0].baseline_kind,
        "model": _metrics(np.array([p.model - p.observation for p in pairs])),
        "comparisons": {
            "source": _compare(pairs, ("source",), "no_source"),
            "persistence": _compare(pairs, ("persistence",), "no_recent_observation"),
            "source_and_persistence": _compare(pairs, ("source", "persistence"), "no_shared_support"),
            "harmonic": _compare(pairs, ("harmonic",), "insufficient_tidal_history" if tidal else "not_applicable"),
            "harmonic_residual": _compare(pairs, ("harmonic_residual",),
                                          "no_recent_tidal_residual" if tidal else "not_applicable"),
        },
    }


def _variant_comparisons(cycles: dict, matches: dict, excluded: Counter) -> list[dict]:
    issues = defaultdict(set)
    for cycle in cycles.values():
        if cycle.live:
            issues[cycle.kind].add(cycle.issue)
    rivals = []
    for left, right in combinations(sorted(issues), 2):
        shared_issues = issues[left] & issues[right]
        left_ix, right_ix = matches.get(left, {}), matches.get(right, {})
        groups = defaultdict(list)
        for key in sorted(left_ix.keys() & right_ix.keys(), key=str):
            a, b = left_ix[key], right_ix[key]
            if a is None or b is None:
                excluded["ambiguous_variant_point"] += 1
                continue
            groups[(a.cycle.version, b.cycle.version, key[2], ledger._band(a.lead))].append((a, b))
        summaries = []
        for (v1, v2, physical, band), both in sorted(groups.items(), key=lambda item: str(item[0])):
            rows_a, rows_b = map(list, zip(*both))
            reach, source, site, parameter, field, relation, unit = physical
            summaries.append({
                "point": {"reach": reach, "source": source, "site": site, "parameter": parameter,
                          "field": field, "relation": relation, "unit": unit},
                "model_versions": {left: _version(v1), right: _version(v2)}, "lead_band": band,
                "support": _support(rows_a, rows_b), "leads": _lead_coverage(rows_a, rows_b),
                "metrics": {
                    left: _metrics(np.array([p.model - p.observation for p in rows_a])),
                    right: _metrics(np.array([p.model - p.observation for p in rows_b])),
                },
            })
        status = "matched" if summaries else ("no_shared_prospective_pairs" if shared_issues else "no_exact_issue")
        rivals.append({"kinds": [left, right], "status": status, "shared_issue_cycles": len(shared_issues),
                       "groups": summaries})
    return rivals


def _columns(db: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in db.execute(f"PRAGMA table_info({table})")}


def _cycle_provenance(cycle: _Cycle, reaches: dict) -> dict:
    return {
        "issue": cycle.issue, "kind": cycle.kind, "recorded": cycle.recorded if cycle.recorded > 0 else None,
        "published": cycle.published,
        "model_version": _version(cycle.version), "publication": cycle.made.get("cycle"),
        "release": cycle.made.get("release"), "variant": cycle.made.get("version"),
        "reaches": {
            reach: {k: entry[k] for k in ("kind", "flow_source", "source_fields", "source_native_through", "extension_from", "maths") if k in entry}
            for reach, entry in reaches.items()
        },
    }


def _readiness(groups: dict) -> list[dict]:
    """Count actual elapsed horizons without calling repeated targets independent events."""
    rows = defaultdict(list)
    for key, pairs in groups.items():
        if key[0] == "prospective":
            rows[key[2]].extend(pairs)
    result = []
    for kind, pairs in sorted(rows.items()):
        days = []
        for day in range(1, 15):
            cohort = [p for p in pairs if (day - 1) * DAY < p.target - p.cycle.published <= day * DAY]
            days.append({"day": day, "elapsed_hours": [(day - 1) * 24, day * 24],
                         "pairs": len(cohort), "issue_cycles": len({p.cycle.issue for p in cohort}),
                         "issue_days": len({p.cycle.issue // DAY for p in cohort}),
                         "raw_source_pairs": sum(p.source is not None for p in cohort),
                         "captured_snapshot_pairs": sum(p.baseline_kind == "captured_before_publication" for p in cohort),
                         "captured_baseline_pairs": sum(p.baseline_kind == "captured_before_publication" and
                                                        any(v is not None for v in (p.persistence, p.harmonic, p.harmonic_residual)) for p in cohort),
                         "captured_persistence_pairs": sum(p.baseline_kind == "captured_before_publication" and p.persistence is not None for p in cohort),
                         "captured_harmonic_residual_pairs": sum(p.baseline_kind == "captured_before_publication" and p.harmonic_residual is not None for p in cohort)})
        result.append({"kind": kind, "maximum_elapsed_hours": max(p.target - p.cycle.published for p in pairs) / HOUR,
                       "pairs_at_least_336_elapsed_hours": sum(p.target - p.cycle.published >= 14 * DAY for p in pairs),
                       "days": days,
                       "interpretation": "Coverage only; station and event independence and forecast skill require separate assessment."})
    return result


@dataclass(frozen=True)
class _MatchWindow:
    reach: str
    start: int
    last_start: int


def prospective_matches(ledger_path: Path, store_path: Path, now: int, reach: str, *,
                        window_days: int = 30, maturity_days: int = 14) -> dict:
    """Return the contest's matched forecast keys for one reach, without summary tables.

    Maturity is measured from publication. The caller still checks lead coverage
    and the reference version. Only the ordinary contest builds diagnostics for
    excluded and retrospective rows. Both paths use the same observation matcher.
    """
    if not reach or not 0 <= maturity_days <= window_days or window_days <= 0:
        raise ValueError("invalid forecast reach or maturity window")
    start = now - window_days * DAY
    selection = _MatchWindow(reach, start, now - maturity_days * DAY)
    with closing(_read_only(ledger_path)) as db, closing(_read_only(store_path)) as measurements:
        return _score(db, _Observations(measurements), start, now, selection=selection)


def _score(db: sqlite3.Connection, observations: _Observations, start: int, now: int,
           *, selection: _MatchWindow | None = None) -> dict:
    # Predictions are stored by nominal issue and the ledger samples through
    # 15 days. Include issues before the target window that can verify in it.
    first_issue = start - ledger.LEADS_S[-1]
    # The comparison needs mature starts only. Keep the observation lookback
    # unchanged so that the matched readings and reconstructed controls agree.
    left, right = (first_issue, now) if selection is None else (selection.start, selection.last_start)
    cycle_kind = "kind" if "kind" in _columns(db, "cycles") else "'live'"
    prediction_columns = _columns(db, "predictions")
    prediction_kind = "kind" if "kind" in prediction_columns else "'live'"
    source_value = "source" if "source" in prediction_columns else "NULL"
    relation = "relation" if "relation" in _columns(db, "points") else "NULL"
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    receipts = {(c, k): t for c, k, t in db.execute("SELECT cycle,kind,published FROM publication_receipts")} if "publication_receipts" in tables else {}
    snapshots = {(c, k, p): state for c, k, p, state in db.execute(
        "SELECT cycle,kind,point,state FROM baseline_snapshots WHERE cycle BETWEEN ? AND ?", (left, right))
    } if "baseline_snapshots" in tables else {}
    cycles = {
        (issue, kind): _Cycle(issue, kind, recorded, ledger._made(made) or {}, receipts.get((issue, kind)))
        for issue, kind, recorded, made in db.execute(
            f"SELECT cycle, {cycle_kind}, recorded, made FROM cycles WHERE cycle BETWEEN ? AND ?",
            (left, right),
        )
    }
    reaches = {k: {r["id"]: r for r in c.made.get("reaches", [])} for k, c in cycles.items()}
    raw_points = dict(
        (point_id, fields) for point_id, *fields in db.execute(
            f"SELECT id, reach, source, site, parameter, field, element, name, {relation} FROM points"
        )
    )
    points, readings, tides, parsed_snapshots = {}, {}, {}, {}
    groups, matches = defaultdict(list), defaultdict(dict)
    excluded, not_prospective = Counter(), Counter()
    for issue, kind, point_id, target, model, source in db.execute(
        f"SELECT cycle, {prediction_kind}, point, t, value, {source_value} FROM predictions "
        "WHERE cycle BETWEEN ? AND ? AND t BETWEEN ? AND ? ORDER BY cycle, point, t",
        (left, right, start, now),
    ):
        cycle = cycles.get((issue, kind))
        if cycle is None:
            excluded["missing_cycle"] += 1
            continue
        if cycle.recorded > now or (cycle.published is not None and cycle.published > now):
            excluded["recorded_after_cutoff"] += 1
            continue
        if selection is not None and (
                raw_points[point_id][0] != selection.reach or not cycle.live
                or cycle.published is None or not issue <= cycle.published <= selection.last_start):
            continue
        lead_band = ledger._band(target - issue)
        if lead_band is None or target - issue > ledger.LEADS_S[-1] or not np.isfinite(model):
            excluded["invalid_forecast"] += 1
            continue
        if point_id not in points:
            reach, src, site, parameter, field, element, name, relation = raw_points[point_id]
            if relation:
                relation = json.dumps(json.loads(relation), sort_keys=True, separators=(",", ":"))
            key = src, site, parameter, relation
            if key not in readings:
                # The ledger reader includes 30 prior days for baseline history.
                quantity, mt, mv = ledger._readings(observations, *key, first_issue, now)
                finite = np.isfinite(mv) & (mt <= now)
                readings[key] = quantity, mt[finite], mv[finite]
            quantity = readings[key][0]
            unit = "mg/L" if relation else observations.unit(src, site, parameter)
            points[point_id] = _Point(reach, src, site, parameter, field, element, name, relation, quantity, unit)
        point = points[point_id]
        key = point.source, point.site, point.parameter, point.relation
        _, mt, mv = readings[key]
        i = ledger._nearest(mt, target)
        if i is None:
            excluded["missing_observation"] += 1
            continue
        observed_at = int(mt[i])
        classification = "prospective"
        if not cycle.live:
            classification = "retrospective_hindcast" if kind == "hindcast" else "unclassified_kind"
        elif cycle.recorded <= 0:
            classification = "unknown_recording_time"
            not_prospective["unknown_recording_time"] += 1
        elif cycle.published is None:
            classification = "publication_unverified"
            not_prospective["no_successful_publication_receipt"] += 1
        elif target <= cycle.published:
            classification = "retrospective_live"
            not_prospective["target_at_or_before_recording"] += 1
        elif observed_at <= cycle.published:
            classification = "retrospective_live"
            not_prospective["observation_at_or_before_recording"] += 1
        if selection is not None and classification != "prospective":
            continue
        entry = reaches[(issue, kind)].get(point.reach, {})
        tidal = entry.get("kind") in TIDAL_REACHES and point.parameter in TIDAL_QUANTITIES
        harmonic = harmonic_residual = None
        persistence = ledger._persistence(mt, mv, cycle.origin)
        baseline_kind = "reconstructed_revised_history"
        snapshot = snapshots.get((issue, kind, point_id))
        if snapshot is not None:
            try:
                snapshot_key = issue, kind, point_id
                if snapshot_key not in parsed_snapshots:
                    try:
                        parsed_snapshots[snapshot_key] = json.loads(snapshot)
                    except ValueError:
                        parsed_snapshots[snapshot_key] = {}
                state = parsed_snapshots[snapshot_key]
                if state["origin"] != cycle.origin or state["captured_at"] != cycle.recorded:
                    raise ValueError("baseline snapshot belongs to a different capture")
                persistence, harmonic, harmonic_residual = baseline_archive.predict(state, target, cycle.published)
                baseline_kind = "captured_before_publication" if cycle.published is not None else "captured_unpublished"
            except (ValueError, KeyError, TypeError):
                persistence = harmonic = harmonic_residual = None
                baseline_kind = "invalid_snapshot"
                excluded["invalid_baseline_snapshot"] += 1
        elif tidal:
            tide_key = key, cycle.origin
            if tide_key not in tides:
                tides[tide_key] = _fit_tide(mt, mv, cycle.origin)
            fit = tides[tide_key]
            if fit is not None:
                coefficients, residual = fit
                harmonic = float((_harmonics(target - cycle.origin) @ coefficients)[0])
                if residual is not None:
                    harmonic_residual = harmonic + float(residual)
        source = source if source is not None and np.isfinite(source) else None
        native_end = entry.get("source_native_through")
        if native_end is None and entry.get("extension_from") is not None:
            # Legacy Bay archives: extension starts one hourly sample after
            # NOAA's final native value. Interpolated targets beyond it use
            # held values and cannot count as the raw source forecast.
            native_end = ledger.stamp(entry["extension_from"]) - HOUR
        if source is not None and native_end is not None and target > ledger.stamp(native_end):
            source = None
            excluded["source_past_native_horizon"] += 1
        pair = _Pair(cycle, target, observed_at, float(mv[i]), model, source,
                     persistence, harmonic, harmonic_residual, tidal, baseline_kind)
        source_field = (entry.get("source_fields") or {}).get(point.field)
        if selection is None:
            groups[(classification, point_id, kind, cycle.version, source_field, lead_band, baseline_kind)].append(pair)
        if classification == "prospective":
            rival_key = issue, target, point.physical, observed_at
            index = matches[kind]
            index[rival_key] = None if rival_key in index else pair
    if selection is not None:
        return dict(matches)
    summaries = []
    for (classification, point_id, kind, version, source_field, band, baseline_kind), pairs in sorted(groups.items(), key=lambda item: str(item[0])):
        summaries.append({
            "classification": classification, "point": asdict(points[point_id]), "kind": kind,
            "model_version": _version(version), "source_field": source_field, "lead_band": band,
            **_summarize(pairs),
        })
    eligible_cycles = {k: c for k, c in cycles.items() if c.recorded <= now}
    rivals = _variant_comparisons(eligible_cycles, matches, excluded)
    return {
        "groups": summaries, "variant_comparisons": rivals, "exclusions": dict(excluded),
        "prospective_exclusions": dict(not_prospective),
        "variant_status": "rivals_available" if rivals else "no_rival",
        "horizon_readiness": _readiness(groups),
        "cycles": [_cycle_provenance(c, reaches[k]) for k, c in sorted(eligible_cycles.items())],
    }


def build(ledger_path: Path, store_path: Path, now: int, window_days: int = 30) -> dict:
    """Evaluate a window of forecast targets from immutable ledger records."""
    if window_days <= 0:
        raise ValueError("window_days must be positive")
    start = now - window_days * DAY
    with closing(_read_only(ledger_path)) as db, closing(_read_only(store_path)) as measurements:
        result = _score(db, _Observations(measurements), start, now)
    return {
        "format": "fdmr-matched-contest", "version": [1, 1],
        "generated": now, "target_window_start": start, "window_days": window_days, "days": "UTC",
        "lead_columns": LEAD_COLUMNS,
        "method": {
            "bias_sign": "model minus observation", "observation_match_seconds": ledger.MATCH_S,
            "observations": "Verification uses latest finite stored readings timestamped through the scoring cutoff. "
                            "The observation store overwrites revisions; verification values may change as agencies revise them.",
            "prospective": "Live target and nearest observation both strictly after a successful publication receipt. "
                           "Legacy archives without activation receipts remain publication_unverified.",
            "source_horizon": "Raw sources stop at their native final sample; held extensions and interpolation beyond it are excluded.",
            "baselines": "New forecasts retain baseline history, coefficients and values before publication, with observation "
                         "timestamps through nominal issue or earlier recording and availability through capture. "
                         "Later revisions cannot change those competitors. Legacy reconstructed baselines use revised history "
                         "and form separate groups; they are never backfilled as captured baselines.",
            "persistence_max_age_hours": 6, "tidal_training_days": TIDE_DAYS,
            "tidal_constituents": ["M2", "S2", "K1", "O1"],
            "variant_match": "Exact nominal issue, target, physical check and observation. Both publications must be prospective.",
        },
        **result,
    }


def write(output: Path, result: dict) -> None:
    """Atomically replace the contest report."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False) as tmp:
        tmp_path = Path(tmp.name)
        try:
            json.dump(result, tmp, separators=(",", ":"), allow_nan=False)
            tmp.close()
            # The web server reads these public reports as a different user.
            tmp_path.chmod(0o644)
            tmp_path.replace(output)
        finally:
            tmp.close()
            tmp_path.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("store", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--now", type=int, default=int(time.time()))
    parser.add_argument("--window-days", type=int, default=30)
    args = parser.parse_args(argv)
    write(args.output, build(args.ledger, args.store, args.now, args.window_days))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
