"""Rebuild spatial outages with the observed pre-gap station difference frozen."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tomllib

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_supply_graph_20261231 import supply as g

START = int(datetime(2026, 11, 5, 8, tzinfo=timezone.utc).timestamp())
DAYS = list(range(START, g.DAYS[-1]+g.DAY, g.DAY))
EARLY = DAYS.index(g.DAYS[0])


def columns(cycle, db, var):
    c, ids, nodes, checks, *_ = g.load_columns(cycle, db, var)
    cfg = tomllib.loads((g.ROOT/"regions/sf-bay-delta/bay.toml").read_text())["quality"]
    stations = {s["site"]: s for s in cfg["stations"]}
    rows = []
    for site in ids:
        st = stations[site]
        convert = var == "salinity" and "salinity" not in st
        params = st["conductance" if convert else var]
        rows.append(g.bay.station_daily(g.contest._Observations(db), st, params,
                    g.from_conductance if convert else lambda x: x, DAYS))
    return c, ids, np.asarray(nodes), checks, np.asarray(rows)


def by_vertex(nodes, checks):
    unique, pos = np.unique(nodes, return_inverse=True)
    # Replicate the withheld-vertex estimate to all gauges on that vertex.
    donors = np.flatnonzero(~checks)
    active = pos[donors]
    if len(set(active)) != len(active):
        raise ValueError("Multiple steering sensors at one vertex")
    return unique, pos, donors


def methods(c, nodes, checks, obs):
    unique, pos, donors = by_vertex(nodes, checks)
    rows = np.full((len(unique), obs.shape[1]), np.nan)
    rows[pos[donors]] = obs[donors]
    kernels = {}
    for name in ("distance", "flat", "depth"):
        if name == "distance":
            along = g.water_distances(c, unique)[:, unique]
            weight = 1 / (along+1000.)**2
            np.fill_diagonal(weight, 0.)
        else:
            graph, basin, _ = g.reduce_graph(g.laplacian(c, g.POWERS[name]), unique)
        pred = np.full_like(rows, np.nan)
        for j in range(rows.shape[1]):
            mask = np.isfinite(rows[:, j])
            if name == "distance":
                w = weight*mask[None, :]
                w /= np.where(w.sum(axis=1) > 0, w.sum(axis=1), 1.)[:, None]
            else:
                w = g.station_weights(graph, basin, mask)
            assert not np.any(np.diag(w)) and not np.any(w[:, ~mask])
            support = w.sum(axis=1) > 0
            pred[support, j] = w[support] @ np.nan_to_num(rows[:, j])
        kernels[name] = pred[pos]
    return kernels


def estimates(history, methods, start, stop, salt):
    """Target input ends at start. All later data come exclusively from other vertices."""
    if len(history) != start or start < 7:
        raise ValueError("Expected target prefix only")
    prior = history[-7:]
    if not np.isfinite(prior[-1]):
        return {}
    predictions = {"hold": np.full(stop-start, prior[-1])}
    for key, estimate in methods.items():
        delta = prior-estimate[start-7:start]
        if np.isfinite(delta).sum() < 5 or not np.isfinite(delta[-1]):
            return {}
        x = estimate[start:stop]
        baseline = x+np.nanmedian(delta)
        predictions[key] = x
        predictions[key+"Median"] = baseline
        predictions[key+"Last"] = x+delta[-1]
        predictions[key+"Range"] = np.clip(baseline, np.nanmin(prior), np.nanmax(prior))
    return {k: np.maximum(0., v) if salt else v for k, v in predictions.items()}


def cases(obs, predictions, salt):
    rows, total = [], 0
    for start in range(7, obs.shape[1]-13, 3):
        for i, series in enumerate(obs):
            available = np.flatnonzero(np.isfinite(series[start:start+14]))
            total += len(available)
            pred = estimates(series[:start], {k: v[i] for k,v in predictions.items()}, start, start+14, salt)
            if not pred:
                continue
            for j in available:
                k = start+j
                if all(np.isfinite(v[j]) for v in pred.values()):
                    rows.append((i, int(k), int(j)+1, {m: float((v[j]-series[k])**2) for m,v in pred.items()}))
    return rows, total


def aggregate(rows, ids, checks):
    by_site = {}
    for i, day, lead, errors in rows:
        bucket = by_site.setdefault(ids[i], {})
        for k, v in errors.items():
            bucket.setdefault(k, []).append(v)
    station = {k: {m: float(np.sqrt(np.mean(v))) for m,v in q.items()} for k,q in by_site.items()}
    keys = list(rows[0][-1]) if rows else []
    overall = {m: float(np.sqrt(np.mean([r[m]**2 for r in station.values()]))) for m in keys}
    return dict(stations=len(station), cases=len(rows), rmse=overall, sites=station,
                counts={k:len(next(iter(v.values()))) for k,v in by_site.items()})


def report(cols, var):
    c, ids, nodes, checks, obs = cols
    rows, total = cases(obs, methods(c, nodes, checks, obs), var == "salinity")
    first = {}
    for row in rows:
        first.setdefault(row[:2], row)
    splits = dict(all=rows, unique=list(first.values()), independent=[r for r in rows if checks[r[0]]],
                  early=[r for r in rows if r[1]<EARLY], late=[r for r in rows if r[1]>=EARLY],
                  d1to2=[r for r in rows if r[2]<=2], d3to7=[r for r in rows if 3<=r[2]<=7],
                  d8to14=[r for r in rows if r[2]>7])
    return dict(available=total, stats={k:aggregate(v, ids, checks) for k,v in splits.items()})


def main(cycle, store, out):
    with closing(g.contest._read_only(store)) as db:
        result = {v: report(columns(cycle, db, v), v) for v in ("salinity","temperature")}
    out.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
