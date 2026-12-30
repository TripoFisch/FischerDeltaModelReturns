"""Restart heat transport with a layer-resolved bed and a measured water increment."""

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
from column import Coupled
from evaluate import WINDOWS, score, summary
from memory import (
    ARCHIVE,
    RHO_CP,
    SITES,
    digest,
    donor,
    pass_water,
    read_case,
    readings,
    snapshot,
)
from network import FOLDS, adjust, anchors_for, connections

BED = Path(__file__).resolve().parent.parent / "delta_bed_heat_20261230" / "results.json"
MODES = ("combined", "nearest")


def select(root):
    checks = json.loads((root / "graph" / "report.json").read_bytes())["summary"]["checks"]
    for mode in ("D", "E"):
        if checks[mode]["meets_all"]:
            return mode
    raise ValueError("No registered thermal interpolation passed")


def evolve(case, first, last, tr=None, bed_start=None):
    """Each branch gets a fresh flux tally. Sediment heat starts exactly where spin-up ended."""
    _, _, _, data, g, _, geometry, clock = case
    layer = None

    def couple(air, initial):
        nonlocal layer
        layer = Coupled(air, g, geometry, clock, data["issue"], initial, "A")
        if bed_start is not None:
            layer.bed.state[:] = bed_start
        return layer

    values, state, tally = pass_water(case, first, last, state=tr, layer=couple)
    b = layer.bed
    before = b.initial if bed_start is None else bed_start
    change = float(b.cap @ (b.state - before) @ b.area)
    air = layer.air.transferred * RHO_CP
    closure = abs(change - b.debit) / max(b.gross, 1.0)
    combined = abs(tally["residual"] * RHO_CP + change - b.debit)
    both = combined / max(abs(tally["start"] * RHO_CP) + abs(air), 1.0)
    if not np.isfinite(b.state).all() or not (closure <= 1e-7 and both <= 1e-7):
        raise ValueError("Invalid combined water and bed budget")
    tally.update(
        air_J=air,
        bed_change_J=change,
        bed_debit_J=b.debit,
        bed_exchange_J=b.gross,
        bed_relative=closure,
        combined_relative=both,
    )
    return values, state, b.state, tally


def run(work, db, root, key):
    if digest(db) != ARCHIVE:
        raise ValueError("Incorrect archive")
    rule = select(root)
    folder = root / "graph"
    meta = json.loads((folder / (key + ".json")).read_bytes())
    case = read_case(work, key)
    ref, cache, cfg, data, grid, w, _geo, clock = case
    assert cache == meta["water"] and ref["heat_sha256"] == meta["control_hash"]
    sites = {s["site"]: grid.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    assert sites == meta["stations"]
    origin = data["issue"]
    ix = int(np.searchsorted(clock, origin))
    net = grid.net
    graph = connections(net, w, ix)
    past, control, bed, warm = evolve(case, 1, ix)
    future, _, _, alone = evolve(case, ix, len(clock) - 1, snapshot(control), bed)
    bed_hash = hashlib.sha256(np.concatenate([past, future[1:]]).astype("<f4").tobytes()).hexdigest()
    previous = json.loads(BED.read_bytes())["by_issue"][key]
    assert bed_hash == previous["runs"]["A"]["sha256"]
    meta.update(bed_hash=bed_hash, budgets={"warm": warm, "bed": alone}, groups={}, donors={})
    with sqlite3.connect(db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as reader:
        for s, col in sites.items():
            data = readings(reader, s, origin - 25 * 3600, origin)
            meta["donors"][s] = donor(data, origin, past[:, col])
    reader.close()
    old = json.loads((folder / "report.json").read_bytes())
    assert digest(folder / (key + ".npz")) == old["by_issue"][key]["pairs_sha256"]
    with np.load(folder / (key + ".npz"), allow_pickle=False) as prior:
        assert prior["sites"].tolist() == list(SITES) and np.array_equal(prior["times"], clock[ix + 3 :: 3])
        forecasts = {k: prior[k].copy() for k in ("base", rule)}
    forecasts["bed"] = future[1:, [sites[s] for s in SITES]]
    for mode in MODES:
        forecasts[mode] = forecasts["bed"].copy()
    for i, targets in enumerate(FOLDS):
        anchors = anchors_for(sites, meta["donors"], targets)
        assert not {sites[t] for t in targets}.intersection(a[0] for a in anchors)
        sources = [s for s in SITES if s not in targets]
        entry = meta["groups"][str(i)] = {"targets": targets, "sources": sources, "modes": {}}
        for mode in MODES:
            updated, details = adjust(net, control, graph, anchors, rule if mode == "combined" else mode)
            entry["modes"][mode] = details
            if updated is None:
                continue
            branch, _, _, budget = evolve(case, ix, len(clock) - 1, updated, bed)
            meta["budgets"][mode + str(i)] = budget
            for s in targets:
                forecasts[mode][:, SITES.index(s)] = branch[1:, sites[s]]
            print(key, "fold", i, mode, "done", flush=True)
    meta["rule"] = rule
    out = root / "combined"
    np.savez(out / (key + ".npz"), times=clock[ix + 3 :: 3], sites=SITES, **forecasts)
    (out / (key + ".json")).write_text(json.dumps(meta, indent=2, allow_nan=False) + "\n")
    print(key, "finished", flush=True)


def evaluate(root, db):
    from audit import collect

    out = root / "combined"
    rule = select(root)
    variables = ("base", *MODES, "bed", rule)
    results = score(out, db, variables)
    graph = json.loads((root / "graph" / "report.json").read_bytes())
    bed = json.loads(BED.read_bytes())
    for key in WINDOWS:
        for site, record in results["by_issue"][key]["stations"].items():
            assert record["all"][rule] == graph["by_issue"][key]["stations"][site]["all"][rule]
            original = bed["by_issue"][key]["runs"]["A"]["all"][site]
            assert original["n"] == record["all"]["bed"]["n"]
            assert abs(original["rmse"] - record["all"]["bed"]["rmse"]) < 1e-8
    report = results["summary"]
    results["comparison"] = {}
    for ref in ("base", rule, "bed"):
        checks = summary(results["by_issue"], variables, ref)["checks"]
        dest = results["comparison"][ref] = {}
        for mode in MODES:
            ratio = max(row[mode] / row[ref] for row in report["segments"].values())
            dest[mode] = dict(
                **checks[mode],
                worst_lead_ratio=ratio,
                pass_with_lead=checks[mode]["meets_all"] and ratio <= 1.05,
            )
    # The preregistered fallback E is explicitly exploratory, even if it passes.
    results["network_method"] = rule
    if rule == "E":
        report["checks"]["combined"]["registered_primary"] = False
        for comparison in results["comparison"].values():
            comparison["combined"]["registered_primary"] = False
    (out / "report.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    audit = collect(out, True, modes=MODES)
    (out / "audit.json").write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n")
    for name in ("equal", "shared", "windows", "regional", "segments", "site"):
        print(name, report[name])
    print(
        {
            key: {mode: check["pass_with_lead"] for mode, check in checks.items()}
            for key, checks in results["comparison"].items()
        },
        audit["summary"],
    )


if __name__ == "__main__":
    if len(sys.argv) == 3:
        evaluate(*map(Path, sys.argv[1:]))
    else:
        run(*map(Path, sys.argv[1:4]), sys.argv[4])
