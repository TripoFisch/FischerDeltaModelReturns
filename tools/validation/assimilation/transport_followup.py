"""Research-only conservative conductance transport and independent flux ledger.

Hutton & Roy (2023), doi:10.15447/sfews.2023v21iss2art3, Eq.7. Kappa is
limiting equivalent conductance, not mass salinity. Source chemistry and the
paper's empirical conversion remain uncertainties. Nothing enables this in
production. All quantities here are at the specific-conductance reference
temperature of 25 C; this is not an in-situ temperature correction.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sqlite3
from dataclasses import replace
from pathlib import Path

import numpy as np

EC_SEA = 52300.0
KAPPA_SEA = 75636.0
THRESHOLD = 250.0
COEFFICIENTS = np.array([0.0003, -0.0062, 0.7237, 0.3935, -0.1851, 0.0738])


def published(ec):
    return KAPPA_SEA * np.polynomial.polynomial.polyval(np.sqrt(np.asarray(ec) / EC_SEA), COEFFICIENTS)


GAP = float(published(THRESHOLD) - THRESHOLD)
KAPPA_THRESHOLD = THRESHOLD + GAP


def checked(values, maximum, quantity):
    values = np.asarray(values, dtype=float)
    if not np.isfinite(values).all() or np.any(values < 0) or np.any(values > maximum):
        raise ValueError(f"{quantity} outside finite research domain [0, {maximum}]; no clipping")
    return values


def to_kappa(ec):
    """Eq.7 above250; declared continuous bridge preserving the dilute limit.

    The published rounded polynomial gives261.4469 at250, while its separate
    low-EC approximation gives250. The quadratic bridge joins the polynomial
    and preserves kappa/EC -> 1 as EC -> 0. It is not an additional fitted law.
    """
    ec = checked(ec, EC_SEA, "EC")
    return np.where(ec < THRESHOLD, ec + GAP * (ec / THRESHOLD)**2, published(ec))


def to_ec(kappa):
    """Numerically invert the SAME monotone relation, not the paper's Eq.8 fit."""
    kappa = checked(kappa, KAPPA_SEA, "kappa")
    shape = kappa.shape
    k = kappa.ravel()
    # Stable positive quadratic root for the dilute bridge (including zero).
    result = 2 * k / (1 + np.sqrt(1 + 4 * GAP * k / THRESHOLD**2))
    high = k > KAPPA_THRESHOLD
    target = k[high]
    lo, hi = np.full(target.shape, THRESHOLD), np.full(target.shape, EC_SEA)
    value = np.minimum(np.maximum(target / 1.3, lo), hi)
    for _ in range(12):
        delta = published(value) - target
        done = np.abs(delta) <= 1e-10 + 1e-13 * target
        if done.all():
            break
        lo = np.where((delta < 0) & ~done, value, lo)
        hi = np.where((delta > 0) & ~done, value, hi)
        root = np.sqrt(value / EC_SEA)
        derivative = KAPPA_SEA * np.polynomial.polynomial.polyval(
            root, np.arange(1, 6) * COEFFICIENTS[1:]) / (2 * EC_SEA * root)
        proposal = value - delta / derivative
        value = np.where(done, value, np.where((proposal > lo) & (proposal < hi), proposal, (lo + hi) / 2))
    if not np.all(np.abs(published(value) - target) <= 1e-7 + 1e-12 * target):
        raise ValueError("kappa numerical inverse did not converge")
    result[high] = value
    return result.reshape(shape)


def identity(values):
    return np.asarray(values)


def inventory(state, transform=identity):
    """Independent explicit cell/pool/ground sum; junctions store no water."""
    return float(np.sum(transform(state.c) * state.v) + np.sum(transform(state.cp) * state.vp)
                 + sum(np.sum(transform(c) * v) for c, v in zip(state.cb, state.vb)))


def volume(state):
    return float(np.sum(state.v) + np.sum(state.vp) + sum(np.sum(v) for v in state.vb))


def converted_state(state):
    # A nonlinear EC-to-kappa map of channel concentrations does not convert
    # a land store's mixed inventory, source rates or historical transfers.
    # Stateful land needs a consistently specified constituent from warmup.
    if getattr(state, "_land_restart", None) is not None:
        raise ValueError("stateful land requires consistent constituent warmup; "
                         "channel-only EC-to-kappa conversion is unsupported")
    from fdmr_plugins.transport.assimilate import snapshot
    result = snapshot(state)
    for key in ("c", "cn", "cp"):
        setattr(result, key, to_kappa(getattr(state, key)))
    result.cb = [to_kappa(c) for c in state.cb]
    result.inn = result.out = result.added = 0.0
    return result


def converted_sources(src):
    return replace(src, conc={name: to_kappa(value) for name, value in src.conc.items()},
                   boundary={node: to_kappa(value) for node, value in src.boundary.items()})


def audit_state(state, kind, other_loads=None, first=0):
    """Observe numerical face concentrations without changing stepping.

    The existing variance hook is called at every actual transport substep,
    after node mixing and before cell/pool updates. It exposes the numerical
    outgoing face state. The ledger independently integrates boundary loads
    from Water and these states, never using tr.inn/out/mass to compute it.
    This checks numerical accounting, not the accuracy of physical exchange.
    """
    from fdmr_plugins.transport import Transport
    from fdmr_plugins.transport.assimilate import snapshot

    class Audited(Transport):
        def step(self, w):
            net = self.net
            self._water = w
            self._record += 1
            q = np.concatenate([-w.q_end[:, 0], w.q_end[:, 1]])
            external = np.asarray(w.node_inflow) - np.asarray(w.node_outflow)
            balance = np.bincount(net.end_node, q, net.nodes) + external
            opening = np.asarray(w.opening_flow)
            if net.pools:
                balance -= np.bincount(net.open_node, opening, net.nodes)
            for basin, flows in zip(net.basins, w.basin_flow or []):
                balance -= np.bincount(basin.bank_node, flows[len(basin.face_a):], net.nodes)
            self._boundary_q = np.where(net.is_boundary, -balance, 0.)
            self.ledger["maximum_internal_junction_imbalance_m3s"] = max(
                self.ledger["maximum_internal_junction_imbalance_m3s"],
                float(np.max(np.abs(balance[~net.is_boundary]), initial=0)))
            vin = volume(self)
            net_input = float(external.sum() + np.sum(w.pool_inflow) - np.sum(w.pool_outflow)
                              + self._boundary_q.sum()) * w.dt
            self.ledger["water_external_net_m3"] += net_input
            self.ledger["water_boundary_in_m3"] += float(np.maximum(self._boundary_q, 0).sum()) * w.dt
            self.ledger["water_boundary_out_m3"] += float(np.maximum(-self._boundary_q, 0).sum()) * w.dt
            result = super().step(w)
            residual = volume(self) - vin - net_input
            self.ledger["water_residual_sum_m3"] += residual
            self.ledger["water_maximum_step_residual_m3"] = max(
                self.ledger["water_maximum_step_residual_m3"], abs(residual))
            return result

        def _budget(self, h, *args):
            # Deliberately does not call the variance accumulator. Its absence
            # cannot modify concentrations, water, limiter or transport fluxes.
            w = self._water
            boundary_in, boundary_out = np.maximum(self._boundary_q, 0), np.maximum(-self._boundary_q, 0)
            pieces = {
                "boundary_in": float(np.dot(boundary_in, w.boundary_conc)),
                "boundary_out": float(np.dot(boundary_out, self.cn)),
                "node_in": float(np.sum(w.node_load)),
                "node_out": float(np.dot(w.node_outflow, self.cn)),
                "pool_in": float(np.sum(w.pool_load)),
                "pool_out": float(np.dot(w.pool_outflow, self.cp)),
            }
            for key, rate in pieces.items():
                self.ledger[key] += h * rate
            if other_loads is not None:
                convert = to_ec if kind == "kappa" else to_kappa
                self.ledger["alternate_in"] += h * (float(other_loads[self._record])
                    + float(np.dot(boundary_in, convert(w.boundary_conc))))
                self.ledger["alternate_out"] += h * (float(np.dot(boundary_out + w.node_outflow, convert(self.cn)))
                    + float(np.dot(w.pool_outflow, convert(self.cp))))
            self.ledger["substeps_observed"] += 1

    result = snapshot(state)
    result.__class__ = Audited
    result.variance = True
    result._record = first
    result.inn = result.out = result.added = 0.
    result.ledger = {key: 0. for key in ("boundary_in", "boundary_out", "node_in", "node_out", "pool_in", "pool_out",
        "water_external_net_m3", "water_boundary_in_m3", "water_boundary_out_m3", "water_residual_sum_m3",
        "water_maximum_step_residual_m3", "maximum_internal_junction_imbalance_m3s", "substeps_observed",
        "alternate_in", "alternate_out")}
    result.ledger.update({"quantity": kind, "units": "uS/cm*m3 (conductance proxy, not kg)",
                         "initial_inventory": inventory(result), "initial_water_m3": volume(result)})
    result.ledger["alternate_quantity"] = "ec" if kind == "kappa" else "kappa"
    result.ledger["alternate_initial_inventory"] = inventory(result, to_ec if kind == "kappa" else to_kappa)
    result.ledger["alternate_flux_available"] = other_loads is not None
    return result


def close_audit(state):
    result = dict(state.ledger)
    result["final_inventory"] = inventory(state)
    result["final_water_m3"] = volume(state)
    incoming = sum(result[k] for k in ("boundary_in", "node_in", "pool_in"))
    outgoing = sum(result[k] for k in ("boundary_out", "node_out", "pool_out"))
    result["independent_residual"] = result["final_inventory"] - result["initial_inventory"] - incoming + outgoing
    result["residual_over_throughput"] = result["independent_residual"] / (incoming + outgoing) if incoming + outgoing else None
    result["difference_from_engine_in"] = incoming - state.inn
    result["difference_from_engine_out"] = outgoing - state.out
    other = to_ec if result["quantity"] == "kappa" else to_kappa
    result["alternate_final_inventory"] = inventory(state, other)
    result["alternate_residual"] = (result["alternate_final_inventory"] - result["alternate_initial_inventory"]
        - result["alternate_in"] + result["alternate_out"]) if result["alternate_flux_available"] else None
    return result


def helper():
    path = Path(__file__).with_name("storm_diagnosis.py")
    spec = importlib.util.spec_from_file_location("transport_followup_storm", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def propagate(water, src, grid, issue, last, before, after, points):
    from fdmr_plugins.dsm2 import qual_driver as qd
    exp = helper().experiment_module()
    result, arrays = {}, {}
    transformed = converted_sources(src)
    for kind in ("ec", "kappa"):
        other = src if kind == "kappa" else transformed
        other_loads = np.zeros(last + 1)
        for j, name in enumerate(grid.qext_names):
            if name in other.conc:
                other_loads += np.maximum(water.qext[:last + 1, j], 0) * other.conc[name][:last + 1]
        for label, origin_state in (("free", before), ("once", after)):
            name = kind + "_" + label
            print("Transporting " + name, flush=True)
            initial = converted_state(origin_state) if kind == "kappa" else origin_state
            state = audit_state(initial, kind, other_loads, issue)
            to_observed = to_ec if kind == "kappa" else identity
            origin_error = max(float(np.max(np.abs(to_observed(getattr(state, field)) - getattr(origin_state, field)), initial=0))
                               for field in ("c", "cn", "cp"))
            daily = []
            def tally(record, tr, *_, daily=daily, to_observed=to_observed, kind=kind):
                if (record - issue) * grid.dt % 86400 == 0:
                    daily.append({"record": record, "water_m3": volume(tr), "carried_inventory": inventory(tr),
                                  "ec_equivalent_inventory": inventory(tr, to_observed),
                                  "kappa_equivalent_inventory": inventory(tr, identity if kind == "kappa" else to_kappa)})
            rr, raw, final, check = qd.run(water, transformed if kind == "kappa" else src, grid, issue, last,
                points, every=900 // grid.dt, start=state, tally=tally)
            arrays["records"] = rr
            arrays[name] = to_observed(raw)
            result[name] = {"audit": close_audit(final), "engine_budget": check,
                "origin_roundtrip_maximum_ec_error_uScm": origin_error,
                "initial_ec_equivalent_inventory": inventory(initial, to_observed),
                "initial_kappa_equivalent_inventory": inventory(initial, identity if kind == "kappa" else to_kappa),
                "daily_inventory": daily, "prediction_sha256": exp.array_digest(arrays[name]),
                "final_state_sha256": exp.state_digest(final)}
    return result, arrays


def replay(plan_path, event_name, frozen, reference, output):
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import Assimilation, snapshot
    from fdmr_runner import assimilation as a
    from fdmr_runner import delta
    diag = helper()
    exp = diag.experiment_module()
    plan = json.loads(plan_path.read_bytes())
    event = next(e for e in plan["events"] if e["name"] == event_name)
    origin, end = exp.utc_stamp(event["origin"]), exp.utc_stamp(event["end"])
    region, run = frozen / "region", frozen / "run"
    config = a.settings(delta.load(region))
    water, src, grid, first, last, initial, prep = exp.own_water(region, run, run / "qual_ec.inp", 21,
        origin, end=end, warmup_days=7, dsstool=frozen / "runtime/dsstool")
    given, ge, missing = a.points(config["stations"], grid, run / "qual_ec.inp")
    held, he, missing_h = a.points(config["held_out"], grid, run / "qual_ec.inp")
    if missing_h or [p[0] for p in held] != plan["held_out"]:
        raise ValueError("fixed withheld stations changed or were not placed")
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
    analysis = Assimilation(grid.net, given, observed, [issue], int(config["window_h"] * 3600 // grid.dt),
        config["length_m"], config["error_ratio"], config["space"], config["min_share"],
        np.log(config["max_factor"]), base=config["base"])
    captured = {}
    def capture(record, state, *_):
        if record == issue:
            captured["before"] = snapshot(state)
    water_hash = {key: exp.array_digest(getattr(water, key)) for key in ("flow", "volume", "pool_volume", "opening_flow", "qext")}
    _, _, after, _ = qd.run(water, src, grid, first, issue, given + held,
        every=900 // grid.dt, start=snapshot(initial), tally=capture, assimilate=analysis)
    before = captured["before"]
    origin_hash = {key: exp.state_digest(value) for key, value in (("free", before), ("once", after))}
    branches, arrays = propagate(water, src, grid, issue, last, before, after, given + held)
    if water_hash != {key: exp.array_digest(getattr(water, key)) for key in water_hash}:
        raise ValueError("replay mutated water")
    if origin_hash != {key: exp.state_digest(value) for key, value in (("free", before), ("once", after))}:
        raise ValueError("replay mutated an origin snapshot")
    parity = {}
    if reference is not None:
        ref_data = json.loads(reference.read_bytes())
        ref_trace = reference.with_suffix(".npz")
        if exp.file_digest(ref_trace) != ref_data["quarter_hour_arrays"]["sha256"]:
            raise ValueError("reference trace changed")
        with np.load(ref_trace, allow_pickle=False) as ref:
            for name, rec_key, value_key in (("ec_free", "free_records", "free"), ("ec_once", "branch_records", "standard")):
                indices = np.searchsorted(ref[rec_key], arrays["records"])
                parity[name] = bool(np.array_equal(arrays[name], ref[value_key][indices]))
    for name, branch in branches.items():
        branch.update(diag.scores(arrays["records"], arrays[name], arrays["ec_free"], verification,
                                 grid, origin, given + held, len(given), config["min_share"]))
    result = {"schema": 1, "plan_sha256": exp.file_digest(plan_path), "event": event, "branches": branches,
        "baseline_pointwise_parity": parity, "preparation": prep, "water_sha256": water_hash,
        "origin_state_sha256": origin_hash, "analysis": analysis.log, "not_placed": missing, "settings": config,
        "observation_coverage": exp.observation_coverage(given + held, verification, grid, origin, last, 25),
        "low_ec_bridge": {"gap_uScm": GAP, "kappa_at_250": KAPPA_THRESHOLD},
        "source_conversion": {name: {"minimum_ec": float(np.min(value)), "maximum_ec": float(np.max(value)),
                                      "share_below_250": float(np.mean(np.asarray(value) < 250))}
                              for name, value in {**src.conc, **{f"boundary_node_{n}": v for n, v in src.boundary.items()}}.items()},
        "code_sha256": {"transport_followup.py": exp.file_digest(Path(__file__)),
                         "storm_diagnosis.py": exp.file_digest(Path(diag.__file__)),
                         "forecast_origin.py": exp.file_digest(Path(exp.__file__))},
        "reference_sha256": exp.file_digest(reference) if reference is not None else None}
    arrays["verification"] = verification[arrays["records"]]
    arrays["station_names"] = np.array([p[0] for p in given + held])
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output.with_suffix(".npz"), **arrays)
    result["trace_sha256"] = exp.file_digest(output.with_suffix(".npz"))
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    if not all(parity.values()):
        raise ValueError("baseline parity failed; result saved, no interpretation allowed")
    print(json.dumps({k: v["aggregate"]["assimilated"] for k, v in branches.items()}, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("event")
    parser.add_argument("frozen", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    replay(args.plan, args.event, args.frozen, args.reference, args.output)
