"""Extend water labels outward to both first true branches. Tracer only."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import replay
from fdmr_plugins.dsm2 import operated_quality as oq
from river_events import SPECS, event, observations


def edges(net, node, ignore):
    ids = np.flatnonzero((net.up == node) | (net.down == node))
    return [int(j) for j in ids if j != ignore]


def walk(net, core):
    used = {core}
    order = []
    terminals = []
    endpoints = []
    for side in (0, 1):
        j = core
        node = int((net.up if side == 0 else net.down)[j])
        path = []
        while True:
            other = edges(net, node, j)
            if used.intersection(other) or node in endpoints:
                raise ValueError("Corridor contains cycle")
            if len(other) != 1:
                terminals.append(other)
                endpoints.append(node)
                break
            j = other[0]
            used.add(j)
            forward = net.up[j] == node
            path.append((j, bool(forward) == bool(side)))
            node = int(net.down[j] if forward else net.up[j])
        if side:
            order.extend(path)
        else:
            order = list(reversed(path)) + [(core, True)]
    if set(terminals[0]) & set(terminals[1]):
        raise ValueError("Parallel outer connection")
    return order, endpoints, terminals


def arrivals(flow, demand):
    """All requested directions use the same completely mixed junction."""
    shares = np.maximum(flow, 0.0)
    demand = np.asarray(demand) + np.maximum(-flow, 0.0).sum(axis=1)
    scale = np.maximum(demand, shares.sum(axis=1))
    return np.divide(
        shares, scale[:, None], out=np.zeros_like(shares), where=scale[:, None] > 0
    )


def propagate(data, counts):
    q, vol, shares, home, location = data
    ids = np.repeat(np.arange(len(counts)), counts)
    offset = np.arange(len(ids)) - np.r_[0, counts.cumsum()[:-1]][ids]
    cells = vol[:, ids] / counts[ids]
    left, right = np.moveaxis(q[:, ids], -1, 0)
    a = offset / counts[ids]
    b = (offset + 1) / counts[ids]
    q0 = left * (1 - a) + right * a
    q1 = left * (1 - b) + right * b
    width = sum(s.shape[1] for s in shares) + 1
    nleft = shares[0].shape[1]
    field = np.zeros((len(ids), width))
    field[:, -1] = 1.0
    point = np.clip(location * counts[home] - 0.5, 0, counts[home] - 1)
    j = int(point) + sum(counts[:home])
    k = min(j + 1, sum(counts[: home + 1]) - 1)
    out = np.zeros((len(q), width))
    out[0, -1] = 1.0
    worst = 0.0
    largest = 0
    for i in range(1, len(q)):
        old = cells[i - 1]
        target = cells[i]
        take = np.maximum(-q0[i], 0) + np.maximum(q1[i], 0)
        count = max(1, int(np.ceil((300 * take / np.minimum(old, target)).max() / 0.8)))
        largest = max(largest, count)
        dt = 300.0 / count
        west = np.maximum(q0[i], 0.0) * dt
        east = np.maximum(-q1[i], 0.0) * dt
        debit = take * dt
        carry = np.minimum(west[1:], np.maximum(q1[i, :-1], 0.0) * dt)
        back = np.minimum(east[:-1], np.maximum(-q0[i, 1:], 0.0) * dt)
        supply = np.zeros_like(field)
        supply[0, :nleft] = west[0] * shares[0][i]
        supply[-1, nleft:-1] = east[-1] * shares[1][i]
        residual = (target - old) / count + debit - west - east
        needed = west + east + np.maximum(residual, 0.0) - supply.sum(axis=1)
        needed[1:] -= carry
        needed[:-1] -= back
        if needed.min() < -1e-7:
            raise ValueError("Excess supply")
        supply[:, -1] = np.maximum(needed, 0.0)
        now = old
        for sub in range(count):
            volume = old + (target - old) * ((sub + 1) / count)
            mass = field * (now - debit)[:, None] + supply
            mass[1:] += carry[:, None] * field[:-1]
            mass[:-1] += back[:, None] * field[1:]
            capacity = volume + np.maximum(-residual, 0.0)
            worst = max(worst, np.max(abs(mass.sum(axis=1) - capacity) / capacity))
            field = mass / capacity[:, None]
            now = volume
        out[i] = field[j] + (point % 1) * (field[k] - field[j])
    if worst > 1e-9 or out.min() < 0:
        raise ValueError("Tag accounting failure")
    return out, {"volume_error": worst, "max_sweeps": largest, "cells": counts.tolist()}


def inspect(water, d, values):
    if d not in replay.DATES:
        raise ValueError("Wrong start")
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    path = (water if d == "11-19" else water / d) / "network.pickle"
    if replay.digest(path) != ref["water_sha256"]:
        raise ValueError("Wrong water")
    with path.open("rb") as f:
        g, w, _, _ = pickle.load(f)
    core = g.channel_ids.index(90)
    order, nodes, terminals = walk(g.net, core)
    columns = [i for i, _ in order]
    q = np.stack(
        [w.flow[:, i] if forward else -w.flow[:, i, ::-1] for i, forward in order],
        axis=1,
    ).astype(float)
    volume = w.volume[:, columns].astype(float)
    if volume.min() <= 0:
        raise ValueError("Dry reach")
    shares = []
    labels = []
    for end, arms in enumerate(terminals):
        if not arms:
            raise ValueError("No exterior channel")
        node = nodes[end]
        approach = np.stack(
            [
                w.flow[:, j, 1] if g.net.down[j] == node else -w.flow[:, j, 0]
                for j in arms
            ],
            axis=1,
        ).astype(float)
        shares.append(
            arrivals(
                approach, np.maximum(q[:, 0, 0] if end == 0 else -q[:, -1, 1], 0.0)
            )
        )
        labels.extend([str(g.channel_ids[j]) for j in arms])
    t, raw, _, obs, _ = values
    clock = oq.clock_of(g, w)
    ix = np.searchsorted(clock, t[100:])
    np.testing.assert_array_equal(clock[ix], t[100:])
    assert np.all(np.diff(clock) == 300)
    loc = 0.3048 * SPECS["OH4"]["distance"] / g.net.length[core]
    data = (q, volume, shares, columns.index(core), loc)
    n = np.asarray(g.net.n)[columns]
    tags = event(raw[100:], 6)[0]
    valid = np.isfinite(obs[100:])
    clock_q = q[ix, columns.index(core), :] @ np.array([1 - loc, loc])
    agree = valid & (np.sign(obs[100:]) == np.sign(clock_q))
    groups = {
        "ordinary": tags == 0,
        "high": tags > 0,
        "sustained": tags == 4,
        "sign_match": (tags > 0) & agree,
        "has_flow": (tags > 0) & valid,
        "missing": (tags > 0) & ~valid,
        "all": tags >= 0,
    }
    result = {
        "channels": [g.channel_ids[j] for j in columns],
        "nodes": [int(g.node_ids[j]) for j in nodes],
        "labels": labels + ["unknown"],
        "left_count": shares[0].shape[1],
    }
    for k, size in (("mixed", np.ones_like(n)), ("original", n), ("fine", 2 * n)):
        series, checks = propagate(data, size)
        series = series[ix]
        table = result[k] = {"tests": checks}
        for key, mask in groups.items():
            table[key] = {
                "n": int(mask.sum()),
                "fractions": dict(
                    zip(labels + ["unknown"], series[mask].mean(axis=0), strict=True)
                )
                if mask.any()
                else {},
            }
    return result


def assess(out):
    active = [z for z in out.values() if z["original"]["high"]["n"]]
    if len(active) < 2:
        return {}
    labels = active[0]["labels"][:-1]
    findings = {}
    for key in labels:
        flags = []
        for case in active:
            x = case["original"]
            a = x["high"]["fractions"]
            b = x["ordinary"]["fractions"]
            both = all(
                x[k]["fractions"][key] > b[key]
                for k in ("has_flow", "missing")
                if x[k]["n"]
            )
            flags.append(
                a[key] > 0.5
                and a[key] > b[key] + 0.15
                and a["unknown"] < 0.1
                and abs(case["fine"]["high"]["fractions"][key] - a[key]) < 0.05
                and both
            )
        findings[key] = all(flags)
    return findings


if __name__ == "__main__":
    out = {
        d: inspect(Path(sys.argv[1]), d, x)
        for d, s, x in observations(Path(sys.argv[2]))
        if d in replay.DATES and s == "OH4"
    }
    data = {"periods": out, "supported": assess(out)}
    Path(sys.argv[3]).write_text(json.dumps(data, allow_nan=False, indent=2) + "\n")
    print(data["supported"])
    for d, r in out.items():
        print(d, r["nodes"], r["channels"], r["labels"])
        if r["original"]["high"]["n"]:
            for tag in ("ordinary", "high", "missing"):
                print(tag, r["original"][tag])
