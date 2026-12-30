"""Transfer the unmodified Benicia supply rule to supported historical development origins."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import pickle
import sqlite3
import sys

import numpy as np

from check import CONFIG, DAY, sha, score, UNITS
from finite import delta, oq
from ocean import construct, net_influx
from fdmr_plugins.turbidity import ssc_from_turbidity


ARCHIVE = "01bc0192aa1964b6007210ce2d08334d9177727518afa39e55a460b6c6eb0752"


def read(db, source, site, key, unit, start, end):
    return {t: v for t, v in db.execute(
        """SELECT o.t, o.value FROM obs o JOIN series s ON o.series_id=s.id
           WHERE s.source=? AND s.site=? AND s.parameter=? AND s.unit=? AND o.t BETWEEN ? AND ?
           ORDER BY o.t""", (source, site, key, unit, start, end))
            if t % 900 == 0 and v is not None and v >= 0 and np.isfinite(v)}


def support(a, b, issue):
    common = np.array(sorted(set(a) & set(b)), dtype=int)
    start = issue - 7 * DAY
    history = common[(common >= start) & (common <= issue)]
    targets = common[(common > issue) & (common <= issue + 14 * DAY)]
    gap = int(np.max(np.diff(history))) if len(history) > 1 else None
    ok = (len(history) > .90 * 672 and history[0] == start and history[-1] == issue
          and gap <= 21600 and len(targets) >= .75 * 1344)
    return dict(history=len(history), targets=len(targets), max_gap_s=gap, available=bool(ok),
                first_history=int(history[0]) if len(history) else None), history, targets


def setup(directory, receipt, history, depths, issue):
    path = directory / "network.pickle"
    expected = (directory / "water.log").read_text().split("Private cache ")[1].splitlines()[0]
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError("hydraulic cache changed")
        f.seek(0)
        grid, water, channels, z = pickle.load(f)
    if sha(directory / oq.INPUT) != receipt["sha256"]:
        raise ValueError("forcing changed")
    cfg = delta.load(CONFIG.parent)
    forcing = json.loads((directory / oq.INPUT).read_bytes())
    clock = oq.clock_of(grid, water)
    if clock[0] != issue - 7*DAY or clock[-1] != issue + 14*DAY:
        raise ValueError("window mismatch")
    prepared = oq.forcing(forcing, cfg, "ssc", grid, clock)
    src = prepared[0]
    node, = src.boundary
    stop = np.searchsorted(clock, issue, side="right")
    # Only paired observations at or before issue can determine the analogue.
    before = np.interp(clock[:stop], history, [(depths["upper"][t]+depths["lower"][t])/2 for t in history])
    flow = net_influx(grid, water, node)
    programs = construct(before, flow, grid.dt)
    if np.any(programs["anomaly"] < 0):
        raise ValueError("negative estimate")
    programs["control"] = src.boundary[node][stop:].copy()
    metadata = dict(sha256=expected,
                    max_input_difference=float(np.max(abs(before - src.boundary[node][:stop]))))
    active = {key: programs[key] for key in ("last", "control", "anomaly")}
    network = grid, water, channels, z, cfg, forcing, clock, stop, node
    return metadata, active, flow[stop:], network


def inland(db, network, estimate, issue):
    g, w, channels, z, cfg, forcing, clock, stop, node = network
    times = clock[clock % oq.STEP == 0]
    geom = oq.surface_exchange.sections(channels, z, w)
    values = {}
    budgets = {}
    for method in ("control", "anomaly"):
        prepared = oq.forcing(forcing, cfg, "ssc", g, clock)
        prepared[0].boundary[node][stop:] = estimate[method]
        layer, check = oq.carry("ssc", g, w, times, geom, prepared, first=1)
        values[method] = layer.channels
        budgets[method] = check
    sites = {}
    for spec in cfg["sediment_checks"]:
        key = spec["parameter"]
        data = read(db, spec["source"], spec["site"], key, UNITS[key], issue - 90000, issue + 14*DAY)
        targets = np.array([t for t in data if t > issue and data[t] <= 4000])
        before = [v for t, v in data.items() if t <= issue and v <= 4000]
        site = spec["site"]
        sites[site] = {}
        if not before or not len(targets):
            sites[site]["missing"] = True
            continue
        col = g.channel_ids.index(spec["channel"])
        idx = np.searchsorted(times, targets)
        if not np.array_equal(times[idx], targets):
            raise ValueError("unmatched quarter")
        a, b = spec["relation"]["a"], spec["relation"]["b"]
        y = np.array([ssc_from_turbidity(data[t], a, b) for t in targets])
        pred = {method: x[idx, col] for method, x in values.items()}
        pred["held"] = np.full_like(y, ssc_from_turbidity(before[-1], a, b))
        for part, mask in (("full", targets > issue), ("early", targets <= issue + 7*DAY),
                           ("late", targets > issue + 7*DAY)):
            sites[site][part] = dict(n=int(mask.sum()))
            if mask.sum() >= 24:
                sites[site][part].update({k: score(v[mask], y[mask]) for k, v in pred.items()})
    eligible = [r for r in sites.values() if all("held" in r.get(k, {}) for k in ("early", "late"))]
    means = {part: {method: {field: float(np.mean([r[part][method][field] for r in eligible]))
                            for field in ("mae", "rmse")} for method in ("held", "control", "anomaly")}
             for part in ("full", "early", "late")} if eligible else {}
    print("inland", len(eligible), means, flush=True)
    return dict(eligible=len(eligible), scores=sites, mean=means, budgets=budgets)


def run(directory, archive, out):
    if sha(archive) != ARCHIVE:
        raise ValueError("archive changed")
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    if directory.name not in ("10-18", "11-02"):
        raise ValueError("unsupported development window")
    issue = int(datetime.fromisoformat(f"2026-{directory.name}T08:00:00+00:00").timestamp())
    src = json.loads((directory / "receipt.json").read_bytes())
    if src["issue"] != issue or src["latest"] > issue:
        raise ValueError("issue mismatch")
    depths = {k: read(db, "usgs", "11455780", "suspended_sediment_" + k, "mg/L",
                      issue - 7*DAY, issue + 14*DAY) for k in ("upper", "lower")}
    gate, history, targets = support(*depths.values(), issue)
    print(directory.name, gate, flush=True)
    results = dict(origin=issue, source=src, support=gate, archive=ARCHIVE)
    if gate["available"]:
        settings, estimate, flow, network = setup(directory, src, history, depths, issue)
        results["hydraulic"] = settings
        idx = np.searchsorted(network[6][network[7]:], targets)
        upper, lower = [np.array([depth[t] for t in targets]) for depth in depths.values()]
        cases = {"mean": (upper+lower)/2, "upper": upper, "lower": lower}
        for label, mask in (("all", targets > issue), ("incoming", flow[idx] > 0)):
            results[label] = dict(n=int(mask.sum()), scores={
                k: {method: score(vals[idx[mask]], true[mask]) for method, vals in estimate.items()}
                for k, true in cases.items()})
        print(results["incoming"], flush=True)
        results["interior"] = inland(db, network, estimate, issue)
    db.close()
    (out / (directory.name + ".json")).write_text(json.dumps(results, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
