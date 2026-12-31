"""Spatial leave-one-out test on the frozen Bay mesh and unadjusted source fields."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tomllib
from types import SimpleNamespace

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu

import fdmr_geo
from fdmr_plugins.fvcom.correct import water_distances
from fdmr_plugins.salinity import from_conductance
from fdmr_runner import bay, contest, cycle_fields

ROOT = Path(__file__).resolve().parents[3]
DAY = 86400
START = int(datetime(2026, 12, 17, 8, tzinfo=timezone.utc).timestamp())
DAYS = np.arange(START, START + 13 * DAY, DAY).tolist()
POWERS = dict(flat=0., depth=1., fast=5/3)


def mesh(g):
    c = SimpleNamespace(**{k: np.array(g[k]) for k in ("lon", "lat", "x", "y", "depth_m")})
    c.tri = np.array(g["triangles"])
    return c


def laplacian(c, power):
    """Symmetric exchange. Each triangle gives one third of its plan area to each edge."""
    xy = np.column_stack([c.x, c.y])
    a, b, d = (xy[c.tri[:, j]] for j in range(3))
    u, v = b-a, d-a
    area = np.abs(u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0])/2
    i, j = c.tri.ravel(), np.roll(c.tri, -1, axis=1).ravel()
    length2 = np.sum((xy[i]-xy[j])**2, axis=1)
    if not (np.all(area > 0) and np.all(length2 > 0) and np.all(c.depth_m > 0)):
        raise ValueError("Dry or degenerate study mesh")
    h = 2 / (1 / c.depth_m[i] + 1 / c.depth_m[j])
    weights = np.repeat(area/3, 3) * (h ** power) / length2
    graph = coo_matrix((weights, (i, j)), shape=(len(xy), len(xy))).tocsr()
    graph = graph + graph.T
    return (diags(np.asarray(graph.sum(axis=1)).ravel()) - graph).tocsr()


def reduce_graph(matrix, nodes):
    """Eliminate all unmonitored nodes once. Remove an anchor again for each test."""
    count, basin = connected_components(matrix, directed=False)
    if len(set(nodes)) != len(nodes):
        raise ValueError("Duplicate sensor nodes")
    anchors = np.array(nodes)
    active = np.isin(basin, basin[anchors])
    active[anchors] = False
    hidden = np.flatnonzero(active)
    effective = matrix[anchors][:, anchors].toarray()
    residual = 0.
    if len(hidden):
        inner = matrix[hidden][:, hidden].tocsc()
        edge = matrix[hidden][:, anchors]
        weights = splu(inner).solve(-edge.toarray())
        residual = float(np.max(np.abs(inner @ weights + edge.toarray())))
        effective += edge.T @ weights
    diagnostics = dict(components=int(count), interiorError=residual,
                       rowSum=float(np.max(np.abs(effective.sum(axis=1)))))
    if residual > 1e-8 or diagnostics["rowSum"] > 1e-8:
        raise ValueError("Failed graph reduction")
    return effective, basin[anchors], diagnostics


def station_weights(effective, component, drivers):
    """Withhold every reference station and the target even when the target could steer."""
    n = len(drivers)
    result = np.zeros((n, n))
    for i in range(n):
        same = component == component[i]
        known = same & drivers.copy()
        known[i] = False
        if not known.any():
            continue
        free = np.flatnonzero(same & ~known)
        used = np.flatnonzero(known)
        w = np.linalg.solve(effective[np.ix_(free, free)], -effective[np.ix_(free, used)])
        result[i, used] = w[free == i][0]
        if not (abs(result[i].sum()-1) < 1e-8 and result[i].min() > -1e-9):
            raise ValueError("Invalid mixing weights")
    return result


def load_columns(cycle, db, var):
    cfg = tomllib.loads((ROOT/"regions/sf-bay-delta/bay.toml").read_text())["quality"]
    g = json.loads((cycle/"geometry/bay.json").read_bytes())
    c = mesh(g)
    index = json.loads((cycle/"index.json").read_bytes())
    info, = [r for r in index["reaches"] if r["id"] == "bay"]
    reference = info["quality_correction"][var]["stations"]
    ids, readings, chosen, checks = [], [], [], []
    obs = contest._Observations(db)
    for st in cfg["stations"]:
        if st["site"] not in reference:
            continue
        distance = np.hypot((c.lon-st["lon"])*np.cos(np.radians(st["lat"])), c.lat-st["lat"])*fdmr_geo.M_PER_DEG
        node = int(np.argmin(distance))
        if distance[node] > cfg["near_m"]:
            raise ValueError(f"Missing {st['site']}")
        convert = var == "salinity" and "salinity" not in st
        params = st.get("conductance" if convert else var, [])
        values = bay.station_daily(obs, st, params, from_conductance if convert else lambda a: a, DAYS)
        ids.append(st["site"])
        chosen.append(node)
        checks.append(bool(st.get("check_only")))
        readings.append(values)
    assert set(ids) == set(reference)
    field = info["source_fields"][var]
    t0, step, fields = cycle_fields.read_days(cycle, "bay", info["time"]["days"][:14],
                                             [field], "quality", columns=chosen)
    ts = t0 + np.arange(len(fields[field]))*step
    raw = np.array([np.mean(fields[field][(ts >= day) & (ts < day+DAY)], axis=0) for day in DAYS]).T
    assert np.all(np.isfinite(raw))
    return c, ids, chosen, np.array(checks), raw, np.array(readings), reference


def inputs(cols):
    c, ids, chosen, checks, raw, observed, ref = cols
    along = water_distances(c, chosen)[:, chosen]
    miss = observed-raw
    drivers = np.isfinite(observed) & ~checks[:, None]
    weight = 1 / (along + 1000.)**2
    np.fill_diagonal(weight, 0.)
    base = np.empty_like(raw)
    for j in range(len(DAYS)):
        w = weight * drivers[:, j][None, :]
        base[:, j] = (w @ np.nan_to_num(miss[:, j])) / np.where(w.sum(axis=1) > 0, w.sum(axis=1), 1)
    audit = {}
    for i, name in enumerate(ids):
        diffs = miss[i][np.isfinite(miss[i])]
        count = len(diffs)
        mean = float(np.mean(diffs))
        loo = float(np.nanmean(np.abs(miss[i]-base[i])))
        audit[name] = dict(days=count, dayDiff=count-ref[name]["days"],
                           offsetDiff=round(mean-ref[name]["misfit"], 5),
                           leaveOutDiff=round(loo-ref[name]["left_out"], 5))
    return audit, weight, drivers


def summary(ids, checks, observed, trials):
    def tally(values):
        return dict(n=len(values), rmse=float(np.sqrt(np.mean(values**2))),
                    bias=float(np.mean(values)), mae=float(np.mean(np.abs(values))))

    keep = np.isfinite(observed)
    for v in trials.values():
        keep &= np.isfinite(v)
    report = {}
    for key, trial in trials.items():
        err = trial-observed
        item = dict(stations={name: tally(err[i, keep[i]]) for i, name in enumerate(ids) if keep[i].any()})
        for subgroup, use in [("all", keep), ("independent", keep & checks[:, None]),
                              ("first", keep & (np.arange(len(DAYS)) < 6)[None, :]),
                              ("last", keep & (np.arange(len(DAYS)) >= 6)[None, :])]:
            rows = [np.mean(err[i, v]**2) for i, v in enumerate(use) if v.any()]
            item[subgroup] = dict(stations=len(rows), days=int(use.sum()),
                                  rmse=float(np.sqrt(np.mean(rows))) if rows else None)
        report[key] = item
    return report


def compare(cols, weight, drivers):
    c, ids, chosen, checks, raw, obs, _ = cols
    predictions = {"raw": raw}
    diagnostics = {}
    for kind in ("distance", *POWERS):
        if kind != "distance":
            graph, areas, diag = reduce_graph(laplacian(c, POWERS[kind]), chosen)
            diagnostics[kind] = diag
        residual, direct = np.full_like(raw, np.nan), np.full_like(raw, np.nan)
        for j in range(len(DAYS)):
            if kind == "distance":
                w = weight * drivers[:, j][None, :]
                w /= np.where(w.sum(axis=1) > 0, w.sum(axis=1), 1)[:, None]
            else:
                w = station_weights(graph, areas, drivers[:, j])
            assert not np.any(np.diag(w)) and not np.any(w[:, checks])
            supported = w.sum(axis=1) > 0
            residual[supported, j] = raw[supported, j] + w[supported] @ np.nan_to_num(obs[:, j]-raw[:, j])
            direct[supported, j] = w[supported] @ np.nan_to_num(obs[:, j])
        predictions[kind] = residual
        predictions[kind+"Observed"] = direct
    return dict(diagnostics=diagnostics, scores=summary(ids, checks, obs, predictions))


def main(cycle, store, output):
    report = {}
    with closing(contest._read_only(store)) as db:
        for var in ("salinity", "temperature"):
            columns = load_columns(cycle, db, var)
            audit, weight, drivers = inputs(columns)
            record = report[var] = dict(audit=audit)
            mismatch = [k for k, row in audit.items() if row["dayDiff"] or abs(row["offsetDiff"]) > .02
                        or abs(row["leaveOutDiff"]) > .02]
            print(var, "unreproduced", [(k, audit[k]) for k in mismatch][:4])
            if any(not columns[3][columns[1].index(k)] for k in mismatch):
                raise ValueError("Unreproduced donor record")
            record["unavailableChecks"] = mismatch
            # Remove unavailable checks before reduction. A check and a donor
            # share a mesh vertex. Two qualified anchors there would be ambiguous.
            c, ids, chosen, checks, raw, obs, ref = columns
            keep = np.array([name not in mismatch for name in ids])
            assert not drivers[~keep].any()
            filtered = (c, [k for k in ids if k not in mismatch],
                        np.asarray(chosen)[keep], checks[keep], raw[keep], obs[keep], ref)
            record.update(compare(filtered, weight[keep][:, keep], drivers[keep]))
    output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
