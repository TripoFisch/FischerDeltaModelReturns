"""Research: full conservative-conductance warmup and EC-coordinate initialization.

The observation operator is EC = inverse_kappa(interpolate_kappa(state)).
The existing heuristic OI remains in log excess EC, including its base and
error ratio. Neither observed EC nor its error model is reinterpreted as kappa.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sqlite3
from pathlib import Path

import numpy as np
from fdmr_plugins.transport.assimilate import Assimilation, apply, snapshot


def kernel():
    path = Path(__file__).with_name("transport_followup.py")
    spec = importlib.util.spec_from_file_location("consistent_frozen_kernel", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


K = kernel()


def ec_at(state, channel, distance):
    """Interpolate the carried quantity first, then apply its EC observation map."""
    return float(K.to_ec(state.at(channel, distance)))


class ECAnalysis(Assimilation):
    """Existing EC-coordinate heuristic OI composed with the kappa state map.

    Covariances, finite-window means and innovations retain their original EC
    interpretation. This is not a Kalman analysis with transformed kappa noise.
    """
    def __call__(self, record, state):
        if 0 <= record < len(self.need) and self.need[record]:
            seen = np.isfinite(self.observed[record])
            if seen.any():
                self.model[record] = np.array([ec_at(state, c, x) if valid else np.nan
                    for (_, c, x), valid in zip(self.points, seen)])
        if record in self._at:
            self.analyse(record, state)

    def analyse(self, record, state):
        innovation, info = self.innovations(record)
        increment = self.gain.increments(innovation)
        before_kappa = K.inventory(state)
        before_ec = K.inventory(state, K.to_ec)
        prior = [ec_at(state, c, x) for _, c, x in self.points]
        # Preserve exact state bytes when no analysis information changes it.
        if any(np.any(part != 0) for part in increment):
            chart = snapshot(state)
            for field in ("c", "cn", "cp"):
                setattr(chart, field, K.to_ec(getattr(state, field)))
            chart.cb = [K.to_ec(c) for c in state.cb]
            apply(chart, increment, self.space, self.max_innovation if self.space == "log" else math.inf, self.base)
            # Validate all conversions before mutating the actual carried state.
            updated = {field: K.to_kappa(getattr(chart, field)) for field in ("c", "cn", "cp")}
            for field, value in updated.items():
                setattr(state, field, value)
        kappa_added = K.inventory(state) - before_kappa
        state.added += kappa_added
        entry = {"record": int(record), "used": int(np.isfinite(innovation).sum()), "gauges": info,
                 "kappa_volume_added": kappa_added,
                 "ec_equivalent_volume_added": K.inventory(state, K.to_ec) - before_ec,
                 "units": "uS/cm*m3, conductance inventories, not kg salt",
                 "observation_operator": "inverse_kappa(interpolate_kappa); inverse each reading before EC mean",
                 "coordinate_system": "original log excess EC; base and error ratio unchanged",
                 "instantaneous_points": [{"name": name, "before_ec": prior[j],
                     "after_ec": ec_at(state, c, x)} for j, (name, c, x) in enumerate(self.points)]}
        self.log.append(entry)
        return entry


def river_joins(base, grid):
    """An added river must have exactly one original-network junction."""
    original = set(base.node_ids)
    candidates = {}
    for cid, up, down in zip(grid.channel_ids, grid.net.up, grid.net.down):
        if isinstance(cid, tuple) and cid[0] == "river":
            nodes = candidates.setdefault(cid[1], set())
            nodes.update(node for node in (grid.node_ids[up], grid.node_ids[down]) if node in original)
    if any(len(nodes) != 1 for nodes in candidates.values()):
        raise ValueError("an added river has ambiguous or absent original-network junction")
    return {name: next(iter(nodes)) for name, nodes in candidates.items()}


def proxy_budget(check, exp, grid, first, last):
    result = exp.budget(check, t0=grid.t0, dt=grid.dt, first=first, last=last)
    result["quantity"] = "limiting equivalent conductance proxy kappa * water volume"
    result["units"] = "uS/cm*m3 (conductance proxy, not kg salt)"
    return result


def warm_archive(frozen, grid, water, exp):
    """Independent historical HYDRO warmup; no claim of own water from August."""
    from fdmr_plugins.dsm2 import output, shadow_transport
    from fdmr_plugins.dsm2 import qual_driver as qd
    tidefile, main = output.tidefile(frozen / "run"), frozen / "run/qual_ec.inp"
    base = qd.grid(tidefile)
    start, concentration = qd.qual_start(main)
    begin, end = qd.record_of(base, start), qd.record_of(base, grid.t0)
    if base.t0 + begin * base.dt != start or base.t0 + end * base.dt != grid.t0 or not 0 <= begin <= end:
        raise ValueError("historical warmup must use exact QUAL and own-grid timestamps")
    times = base.t0 + base.dt * np.arange(end + 1, dtype=np.int64)
    source_ec = qd.sources(main, base, times, str(frozen / "runtime/dsstool"))
    source = K.converted_sources(source_ec)
    print("Warming kappa from actual QUAL start on archived HYDRO", flush=True)
    _, _, warm, check = qd.run(tidefile, source, base, begin, end, [],
        float(K.to_kappa(concentration)), every=end + 1)
    initial_hash = exp.state_digest(warm)
    initial, transfer = shadow_transport.transfer(base, warm, grid, water, river_joins(base, grid))
    if initial_hash != exp.state_digest(warm):
        raise ValueError("grid transfer mutated archived warm state")
    source_hashes = {f"{kind}:{name}": exp.array_digest(values) for kind, group in
        (("concentration", source.conc), ("boundary", source.boundary)) for name, values in group.items()}
    return initial, {"hydraulics": "archived HYDRO until own-window start, then seven days of own water",
        "qual_start_utc_seconds": start, "qual_initial_ec_uScm": concentration,
        "own_start_utc_seconds": grid.t0, "archive_warmup_hours": (grid.t0 - start) / 3600,
        "archive_budget": proxy_budget(check, exp, base, begin, end),
        "archive_final_state_sha256": initial_hash, "source_kappa_sha256": source_hashes,
        "transfer": {**transfer, "quantity": "kappa * volume; common inventory conserved; new river/ground additions explicit"},
        "own_initial_state_sha256": exp.state_digest(initial)}


def make_analysis(klass, grid, points, observed, issue, config):
    return klass(grid.net, points, observed, [issue], int(config["window_h"] * 3600 // grid.dt),
        config["length_m"], config["error_ratio"], config["space"], config["min_share"],
        np.log(config["max_factor"]), base=config["base"])


def origin_pair(water, source, grid, initial, first, issue, points, analysis):
    from fdmr_plugins.dsm2 import qual_driver as qd
    captured = {}
    def save(record, state, *_):
        if record == issue:
            captured["before"] = snapshot(state)
    _, _, after, check = qd.run(water, source, grid, first, issue, points,
        every=900 // grid.dt, start=snapshot(initial), tally=save, assimilate=analysis)
    return captured["before"], after, check


def forecast(water, source_ec, source, grid, issue, last, before, after, points, exp):
    from fdmr_plugins.dsm2 import qual_driver as qd
    loads_ec = np.zeros(last + 1)
    for j, name in enumerate(grid.qext_names):
        if name in source_ec.conc:
            loads_ec += np.maximum(water.qext[:last + 1, j], 0) * source_ec.conc[name][:last + 1]
    result, arrays = {}, {}
    for name, origin_state in (("consistent_free", before), ("consistent_once", after)):
        print("Forecasting " + name, flush=True)
        state = K.audit_state(origin_state, "kappa", loads_ec, issue)
        records, values, final, check = qd.run(water, source, grid, issue, last, points,
            every=900 // grid.dt, start=state)
        arrays["records"], arrays[name] = records, K.to_ec(values)
        result[name] = {"audit": K.close_audit(final), "engine_budget": proxy_budget(check, exp, grid, issue, last),
            "origin_state_sha256": exp.state_digest(origin_state), "final_state_sha256": exp.state_digest(final),
            "prediction_sha256": exp.array_digest(arrays[name])}
    return result, arrays


def replay(plan_path, event_name, frozen, reference, output):
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_runner import assimilation as a
    from fdmr_runner import delta
    diag = K.helper()
    exp = diag.experiment_module()
    plan = json.loads(plan_path.read_bytes())
    event = next(e for e in plan["events"] if e["name"] == event_name)
    prior = json.loads(reference.read_bytes())
    if exp.file_digest(Path(K.__file__)) != plan["frozen_conversion_sha256"]:
        raise ValueError("prior conversion/transport kernel changed")
    actual_start, actual_concentration = qd.qual_start(frozen / "run/qual_ec.inp")
    if (actual_start != exp.utc_stamp(plan["expected_qual_start"])
            or actual_concentration != plan["expected_qual_initial_ec"]):
        raise ValueError("actual QUAL initial date or concentration differs from declared source")
    origin, end = exp.utc_stamp(event["origin"]), exp.utc_stamp(event["end"])
    region, run = frozen / "region", frozen / "run"
    config = a.settings(delta.load(region))
    water, source_ec, grid, first, last, initial_ec, prep = exp.own_water(region, run, run / "qual_ec.inp", 21,
        origin, end=end, warmup_days=7, dsstool=frozen / "runtime/dsstool")
    water_hash = {key: exp.array_digest(getattr(water, key)) for key in prior["water_sha256"]}
    if water_hash != prior["water_sha256"]:
        raise ValueError("own water differs from previous fixed comparison")
    given, ge, missing = a.points(config["stations"], grid, run / "qual_ec.inp")
    held, he, missing_h = a.points(config["held_out"], grid, run / "qual_ec.inp")
    if missing_h or [p[0] for p in held] != plan["held_out"]:
        raise ValueError("fixed withheld station changed or is not placed")
    a.check_apart(given, ge, held, he)
    store = exp.Readings(sqlite3.connect((frozen / "gauges.sqlite").as_uri() + "?mode=ro", uri=True))
    try:
        observed = a.observed(store, ge, grid, last, through=origin)
        verification = a.observed(store, ge + he, grid, last)
    finally:
        store.db.close()
    issue = qd.record_of(grid, origin)
    if grid.t0 + issue * grid.dt != origin:
        raise ValueError("origin must be an exact record")
    legacy = make_analysis(Assimilation, grid, given, observed, issue, config)
    old_before, old_after, _ = origin_pair(water, source_ec, grid, initial_ec, first, issue, given + held, legacy)
    old_hash = {name: exp.state_digest(state) for name, state in (("free", old_before), ("once", old_after))}
    if old_hash != prior["origin_state_sha256"]:
        raise ValueError("legacy origin-state parity failed")
    initial, warmup = warm_archive(frozen, grid, water, exp)
    source = K.converted_sources(source_ec)
    analysis = make_analysis(ECAnalysis, grid, given, observed, issue, config)
    before, after, check = origin_pair(water, source, grid, initial, first, issue, given + held, analysis)
    branches, arrays = forecast(water, source_ec, source, grid, issue, last, before, after, given + held, exp)
    if water_hash != {key: exp.array_digest(getattr(water, key)) for key in water_hash}:
        raise ValueError("consistent replay mutated own water")
    trace_path = reference.with_suffix(".npz")
    if exp.file_digest(trace_path) != prior["trace_sha256"]:
        raise ValueError("prior reference arrays changed")
    with np.load(trace_path, allow_pickle=False) as ref:
        if not np.array_equal(ref["records"], arrays["records"]):
            raise ValueError("reference timestamps differ")
        if not np.array_equal(ref["station_names"], np.array([p[0] for p in given + held])):
            raise ValueError("reference station order differs")
        if not np.array_equal(ref["verification"], verification[arrays["records"]], equal_nan=True):
            raise ValueError("reference verification observations differ")
        for name in ("ec_free", "ec_once", "kappa_free", "kappa_once"):
            arrays[name] = ref[name].copy()
    for name, branch in branches.items():
        branch.update(diag.scores(arrays["records"], arrays[name], arrays["ec_free"], verification,
                                 grid, origin, given + held, len(given), config["min_share"]))
    arrays["station_names"] = np.array([p[0] for p in given + held])
    arrays["verification"] = verification[arrays["records"]]
    result = {"schema": 1, "plan_sha256": exp.file_digest(plan_path), "event": event, "branches": branches,
        "references": prior["branches"], "reference_sha256": exp.file_digest(reference),
        "reference_trace_sha256": exp.file_digest(trace_path), "legacy_origin_parity": True,
        "preparation": prep, "consistent_warmup": warmup, "own_water_sha256": water_hash,
        "analysis": analysis.log, "own_warmup_and_analysis_budget": proxy_budget(check, exp, grid, first, issue),
        "analysis_cutoff_utc_seconds": origin, "analysis_observations_sha256": exp.array_digest(observed),
        "observation_coverage": exp.observation_coverage(given + held, verification, grid, origin, last, 25),
        "settings": config, "not_placed": missing,
        "code_sha256": {"consistent_initialization.py": exp.file_digest(Path(__file__)),
                        "transport_followup.py": exp.file_digest(Path(K.__file__)),
                        "forecast_origin.py": exp.file_digest(Path(exp.__file__))}}
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output.with_suffix(".npz"), **arrays)
    result["trace_sha256"] = exp.file_digest(output.with_suffix(".npz"))
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({name: branch["aggregate"]["assimilated"] for name, branch in branches.items()}, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("event")
    for key in ("frozen", "reference", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    replay(args.plan, args.event, args.frozen, args.reference, args.output)
