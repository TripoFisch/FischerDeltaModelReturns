"""Check modeled external sediment inputs and Turner Cut water paths."""

import heapq
import json
import pickle
import re
import sys
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

import analyze
import numpy as np
import replay
from detector import inverse
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_runner import delta
from first_split import arrivals, propagate, walk
from river_events import SPECS, observations
from score import fixed_rules

EAST = ("calaveras", "cosumnes", "moke")


def nearest(n, connections, seeds):
    adj = defaultdict(list)
    for start, end, length in connections:
        if length <= 0 or not np.isfinite(length):
            raise ValueError("Invalid length")
        adj[start].append((end, length))
        adj[end].append((start, length))
    d = np.full(n, np.inf)
    visit = []
    for i in seeds:
        d[i] = 0.0
        heapq.heappush(visit, (0.0, int(i)))
    while visit:
        p, i = heapq.heappop(visit)
        if p != d[i]:
            continue
        for j, w in adj[i]:
            distance = p + w
            if distance < d[j]:
                d[j] = distance
                heapq.heappush(visit, (distance, int(j)))
    return d


def classify(rules, name):
    default = []
    for key, patterns in rules.items():
        for pat in patterns:
            if pat == "*":
                default.append(key)
                continue
            if re.fullmatch(pat, name):
                return key
    if len(default) != 1:
        raise ValueError("Ambiguous")
    return default[0]


def volume(q, c):
    q = q.astype(float)
    if not np.isfinite(q + c).all() or np.min(c) < 0:
        raise ValueError("Invalid load")
    positive = np.maximum(q, 0.0)
    return np.array(
        [
            0.0003 * positive.sum(),
            0.0003 * np.maximum(-q, 0.0).sum(),
            0.3 * np.dot(positive, c),
            positive.mean(),
        ]
    )


def named_node(key):
    # Added model facilities can have compound keys. Only publish numeric IDs.
    return int(key) if isinstance(key, (int, np.integer)) else None


def discharges(g, w, conf, src, clock, issue):
    net = g.net
    core = g.channel_ids.index(172)
    links = zip(net.up, net.down, net.length, strict=True)
    distance = nearest(net.nodes, links, [net.up[core], net.down[core]])
    fields = ("entering_Mm3", "leaving_Mm3", "added_kg", "positive_mean_m3_s")
    output = {}
    groups = defaultdict(list)
    for j, name in enumerate(g.qext_names):
        group = classify(conf["sediment"]["inflows"], name)
        groups[group].append((j, name))
        if group == "none" and np.any(src.conc[name] != 0.0):
            raise ValueError("Sediment present")
    if set(EAST) - {name for _, name in groups["none"]}:
        raise ValueError("Branch changed")
    for label, valid in (
        ("spin", (clock <= issue) & (np.arange(len(clock)) > 1)),
        ("forecast", clock > issue),
    ):
        table = {}
        rows = {}
        for group, members in groups.items():
            total = np.zeros(4)
            for j, name in members:
                record = volume(
                    w.qext[valid, j], np.asarray(src.conc[name], float)[valid]
                )
                total += record
                if group == "none":
                    node = int(g.qext_at[j])
                    pool = bool(g.qext_pool[j])
                    item = {
                        **dict(zip(fields, record, strict=True)),
                        "pool": pool,
                        "node": None if pool else named_node(g.node_ids[node]),
                        "min_km": None
                        if pool or not np.isfinite(distance[node])
                        else distance[node] / 1000,
                    }
                    rows[name] = item
            table[group] = {
                **dict(zip(fields, total, strict=True)),
                "ports": len(members),
            }
        all_mean = sum(row["positive_mean_m3_s"] for row in table.values())
        for item in rows.values():
            rate = item["positive_mean_m3_s"]
            item["positive_share"] = rate / all_mean
            item["within_threshold"] = bool(
                rate / all_mean > 0.01
                or (item["min_km"] is not None and item["min_km"] <= 50 and rate >= 1.0)
            )
        output[label] = {
            "steps": int(valid.sum()),
            "groups": table,
            "unrepresented": rows,
            "total_positive_m3_s": all_mean,
        }
    return output


def corridor(g, w, t, clock):
    core = g.channel_ids.index(172)
    order, nodes, terminals = walk(g.net, core)
    columns = [j for j, _ in order]
    q = np.stack(
        [w.flow[:, j] if forward else -w.flow[:, j, ::-1] for j, forward in order],
        axis=1,
    ).astype(float)
    v = w.volume[:, columns].astype(float)
    if v.min() <= 0:
        raise ValueError("Dry cell")
    keys = []
    sides = []
    for end, arms in enumerate(terminals):
        if not arms:
            raise ValueError("No exterior support")
        discharge = np.stack(
            [
                w.flow[:, j, 1] if g.net.down[j] == nodes[end] else -w.flow[:, j, 0]
                for j in arms
            ],
            axis=1,
        ).astype(float)
        sides.append(
            arrivals(
                discharge, np.maximum(q[:, 0, 0] if end == 0 else -q[:, -1, 1], 0.0)
            )
        )
        keys.extend([str(g.channel_ids[j]) for j in arms])
    keys.append("unknown")
    where = 0.3048 * SPECS["TRN"]["distance"] / g.net.length[core]
    position = columns.index(core)
    data = (q, v, sides, position, where)
    ix = np.searchsorted(clock, t)
    np.testing.assert_array_equal(clock[ix], t)
    flow = q[ix, position, :] @ np.array([1 - where, where])
    result = {
        "channels": [g.channel_ids[j] for j in columns],
        "ends": [int(g.node_ids[j]) for j in nodes],
        "labels": keys,
    }
    labels = {}
    for name, factor in (("original", 1), ("double", 2)):
        tags, audit = propagate(data, np.asarray(g.net.n)[columns] * factor)
        labels[name] = tags[ix]
        result[name] = audit
    return result, labels, flow


def record(water, folder, d, values, bench):
    if d not in replay.DATES:
        raise ValueError("Unsupported clock")
    spec = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    path = water if d == "11-19" else water / d
    network = path / "network.pickle"
    forcing = path / "wired" / oq.INPUT
    if (
        replay.digest(network) != spec["water_sha256"]
        or replay.digest(forcing) != spec["input_sha256"]
    ):
        raise ValueError("Input mismatch")
    with network.open("rb") as f:
        g, w, _, _ = pickle.load(f)
    config = delta.load(replay.ROOT / "regions/sf-bay-delta")
    clock = oq.clock_of(g, w)
    if not np.all(np.diff(clock) == 300) or clock[-1] != spec["last"]:
        raise ValueError("Unexpected times")
    src, _, _ = oq.forcing(json.loads(forcing.read_bytes()), config, "ssc", g, clock)
    summary = discharges(g, w, config, src, clock, spec["issue"])
    t, raw, derived, flow, _ = values
    m, labels, model_q = corridor(g, w, t[100:], clock)
    raw = raw[100:]
    derived = derived[100:]
    flow = flow[100:]
    row = bench["cases"][d + "-TRN"]
    lo, hi = row["options"]["ordinary"]["calibration"]["minmax"]
    receipt = json.loads((folder / f"{d}-both.json").read_bytes())
    if receipt["channel_hash"] != spec["sediment"]["channel_sha256"]:
        raise ValueError("Wrong model")
    with np.load(folder / f"{d}-both.npz") as data:
        np.testing.assert_array_equal(data["times"], t[100:])
        z = data["ssc"][:, data["sites"].tolist().index("TRN")].astype(float)
    ok = np.isfinite(raw)
    within = (z >= lo) & (z <= hi)
    has = np.isfinite(flow)
    if (ok & ~within).sum() != row["options"]["ordinary"]["scores"]["outside"]["n"]:
        raise ValueError("Exposure changed")
    opt = inverse(fixed_rules()["TRN"], z)
    groups = {
        "all": ok,
        "below": ok & (z < lo),
        "inside": ok & within,
        "above": ok & (z > hi),
        "positive": ok & (flow > 0),
        "negative": ok & (flow < 0),
        "no_flow": ok & ~has,
    }
    m["groups"] = {}
    for name, mask in groups.items():
        n = mask.sum()
        target = m["groups"][name] = {"n": int(n)}
        if not n:
            continue
        common = mask & has
        target.update(
            sign_support=int(common.sum()),
            signs_differ=int((np.sign(flow[common]) != np.sign(model_q[common])).sum()),
            flow_measured_m3_s=np.mean(flow[common]) if common.any() else None,
            flow_modeled_m3_s=np.mean(model_q[common]) if common.any() else None,
            measured_FNU=float(raw[mask].mean()),
            model_FNU=float(opt[mask].mean()),
            estimated_mg_L=float(derived[mask].mean()),
            model_mg_L=float(z[mask].mean()),
            mean_field_error_FNU=float((opt[mask] - raw[mask]).mean()),
            mean_mass_error_mg_L=float((z[mask] - derived[mask]).mean()),
        )
        for k, y in labels.items():
            target[k] = dict(zip(m["labels"], y[mask].mean(axis=0), strict=True))
        target["largest_shift"] = max(
            abs(target["original"][k] - target["double"][k]) for k in m["labels"]
        )
    m["historical_mg_L"] = [lo, hi]
    return {"hydrology": summary, "turner": m}


def run(water, obs, folder):
    bench = json.loads(
        (
            Path(__file__).resolve().parents[1] / "ssc216_detector_20261230/replay.json"
        ).read_bytes()
    )
    with patch.object(analyze, "DATES", replay.DATES):
        series = {d: x for d, s, x in observations(obs) if s == "TRN"}
    cases = {d: record(water, folder, d, series[d], bench) for d in replay.DATES}
    eligible = [
        k
        for k in EAST
        if all(
            cases[d]["hydrology"]["forecast"]["unrepresented"][k]["within_threshold"]
            for d in ("11-02", "11-19")
        )
    ]
    return {"cases": cases, "eligible": eligible}


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:4]))
    text = json.dumps(data, allow_nan=False, indent=2, default=lambda x: x.item())
    with Path(sys.argv[4]).open("x") as f:
        f.write(text + "\n")
    print("eligible", data["eligible"])
    for d, r in data["cases"].items():
        rates = r["hydrology"]["forecast"]["unrepresented"]
        print(
            d,
            [
                (
                    k,
                    round(float(rates[k]["positive_mean_m3_s"]), 2),
                    rates[k]["min_km"],
                    rates[k]["positive_share"],
                )
                for k in EAST
            ],
        )
        print(r["turner"]["channels"], r["turner"]["historical_mg_L"])
        for key in ("below", "inside", "above"):
            row = r["turner"]["groups"][key]
            print(
                key,
                row["n"],
                row.get("signs_differ"),
                row.get("sign_support"),
                row.get("original"),
            )
