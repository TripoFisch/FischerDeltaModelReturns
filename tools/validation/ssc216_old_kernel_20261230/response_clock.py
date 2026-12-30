"""Reverse local sensitivity of the observation to an entering concentration."""

import json
import pickle
import sys
from pathlib import Path

import first_split as junction
import numpy as np
import replay
from fdmr_plugins.dsm2 import operated_quality as oq
from river_events import SPECS, event, observations

SPEEDS = (0.0, 0.15, 0.25, 0.38)


def reverse(data, counts, targets, depth):
    q, vol, shares, home, pos = data
    ids = np.repeat(np.arange(len(counts)), counts)
    offset = np.arange(len(ids)) - np.r_[0, counts.cumsum()[:-1]][ids]
    cells = vol[:, ids] / counts[ids]
    left, right = np.moveaxis(q[:, ids], -1, 0)
    a = offset / counts[ids]
    b = (offset + 1) / counts[ids]
    q0 = left * (1 - a) + right * a
    q1 = left * (1 - b) + right * b
    nleft = shares[0].shape[1]
    width = nleft + shares[1].shape[1]
    point = np.clip(pos * counts[home] - 0.5, 0, counts[home] - 1)
    j = int(point) + sum(counts[:home])
    k = min(j + 1, sum(counts[: home + 1]) - 1)
    visits = {int(ix): n for n, ix in enumerate(targets)}
    if len(visits) != len(targets) or min(targets) < 1 or max(targets) >= len(q):
        raise ValueError("Invalid times")
    speed = np.asarray(SPEEDS) * 0.001
    adj = np.zeros((len(speed), len(targets), len(ids)))
    gain = np.zeros((len(speed), len(targets), width, len(q)))
    unknown = np.zeros(adj.shape[:2])
    for i in range(max(targets), 0, -1):
        if i in visits:
            adj[:, visits[i], j] += 1 - point % 1
            adj[:, visits[i], k] += point % 1
        old = cells[i - 1]
        target = cells[i]
        take = np.maximum(-q0[i], 0) + np.maximum(q1[i], 0)
        n = max(1, int(np.ceil((300 * take / np.minimum(old, target)).max() / 0.8)))
        dt = 300.0 / n
        west = np.maximum(q0[i], 0.0) * dt
        east = np.maximum(-q1[i], 0.0) * dt
        debit = take * dt
        carry = np.minimum(west[1:], np.maximum(q1[i, :-1], 0.0) * dt)
        back = np.minimum(east[:-1], np.maximum(-q0[i, 1:], 0.0) * dt)
        src0 = west[0] * shares[0][i]
        src1 = east[-1] * shares[1][i]
        residual = (target - old) / n + debit - west - east
        needed = west + east + np.maximum(residual, 0.0)
        needed[0] -= src0.sum()
        needed[-1] -= src1.sum()
        needed[1:] -= carry
        needed[:-1] -= back
        settle = np.exp(-dt * speed[:, None, None] / depth[i, ids])
        for sub in reversed(range(n)):
            after = old + (target - old) * ((sub + 1) / n)
            before = old + (target - old) * (sub / n)
            coeff = adj * settle / (after + np.maximum(-residual, 0.0))
            gain[:, :, :nleft, i] += coeff[:, :, 0, None] * src0
            gain[:, :, nleft:, i] += coeff[:, :, -1, None] * src1
            unknown += coeff @ np.maximum(needed, 0.0)
            adj = coeff * (before - debit)
            adj[:, :, :-1] += coeff[:, :, 1:] * carry
            adj[:, :, 1:] += coeff[:, :, :-1] * back
    if gain.min() < 0.0 or np.max(np.diff(gain, axis=0)) > 1e-11:
        raise ValueError("Attenuation must be monotone")
    initial = adj.sum(axis=2)
    simulated = np.concatenate(
        (gain[0].sum(axis=2), (unknown[0] + initial[0])[:, None]), axis=1
    )
    reference = junction.propagate(data, counts)[0][targets]
    error = np.max(abs(simulated - reference))
    if error > 1e-8:
        raise ValueError("Forward versus reverse mismatch")
    return gain, initial, unknown, error


def concentration(weight, ix, gap):
    if np.any(weight[ix + 1 :]):
        raise ValueError("Future influence")
    transfer = weight.sum()
    peak = np.max(np.convolve(weight, np.ones(12), mode="valid"))
    result = {"constant": transfer, "hour": peak}
    if transfer > 1e-12:
        rank = np.cumsum(weight[ix::-1]) / transfer
        result["minutes"] = (np.searchsorted(rank, [0.25, 0.5, 0.75]) * 5).tolist()
        result["lower_demand_mg_L"] = [gap / transfer, gap / peak]
    return result


def events_for(raw, obs, t, y):
    tags = event(raw, 6)[0]
    edge = np.diff((tags == 4).astype(int), prepend=0, append=0)
    out = []
    for a, b in zip(np.flatnonzero(edge > 0), np.flatnonzero(edge < 0), strict=True):
        i = a + int(np.argmax(obs[a:b]))
        controls = [
            p for p in (i - 100, i + 100) if 0 <= p < len(tags) and tags[p] == 0
        ]
        out.append((int(t[i]), [int(t[p]) for p in controls], max(0.0, obs[i] - y[i])))
    return out


def evaluate(water, source, d, values):
    if d not in replay.DATES:
        raise ValueError("Unexpected start")
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    path = (water if d == "11-19" else water / d) / "network.pickle"
    if replay.digest(path) != ref["water_sha256"]:
        raise ValueError("Water vintage")
    receipt = json.loads((source / f"{d}-both.json").read_bytes())
    if receipt["channel_hash"] != ref["sediment"]["channel_sha256"]:
        raise ValueError("Sediment vintage")
    t, raw, obs, *_ = values
    with np.load(source / f"{d}-both.npz") as bundle:
        np.testing.assert_array_equal(t[100:], bundle["times"])
        y = bundle["ssc"][:, bundle["sites"].tolist().index("OH4")]
    events = events_for(raw[100:], obs[100:], t[100:], y)
    if not events:
        return {"n": 0}
    with path.open("rb") as f:
        g, w, ch, z = pickle.load(f)
    core = g.channel_ids.index(90)
    order, nodes, arms = junction.walk(g.net, core)
    columns = [j for j, _ in order]
    flow = np.stack(
        [w.flow[:, j] if forward else -w.flow[:, j, ::-1] for j, forward in order],
        axis=1,
    ).astype(float)
    vol = w.volume[:, columns].astype(float)
    area = oq.surface_exchange.sections(ch, z, w).surface[:, columns]
    if area.min() <= 0 or vol.min() <= 0:
        raise ValueError("Invalid effective depth")
    shares = []
    keys = []
    for end, (node, side) in enumerate(zip(nodes, arms, strict=True)):
        q = np.stack(
            [
                w.flow[:, j, 1] if g.net.down[j] == node else -w.flow[:, j, 0]
                for j in side
            ],
            axis=1,
        ).astype(float)
        shares.append(
            junction.arrivals(
                q, np.maximum(flow[:, 0, 0] if end == 0 else -flow[:, -1, 1], 0.0)
            )
        )
        keys.extend([str(g.channel_ids[j]) for j in side])
    request = sorted({p for event, control, _ in events for p in [event, *control]})
    clock = oq.clock_of(g, w)
    targets = np.searchsorted(clock, request)
    np.testing.assert_array_equal(clock[targets], request)
    info = (
        flow,
        vol,
        shares,
        columns.index(core),
        0.3048 * SPECS["OH4"]["distance"] / g.net.length[core],
    )
    n = np.asarray(g.net.n)[columns]
    out = {"n": len(events), "arms": keys}
    for mode, counts in (("original", n), ("double", 2 * n)):
        transfer, first, residual, error = reverse(info, counts, targets, vol / area)
        rows = []
        for peak, controls, gap in events:
            ix = request.index(peak)
            refid = [request.index(c) for c in controls]
            meta = {
                "quarter": int((peak - t[99]) // 900),
                "extra_mg_L": gap,
                "matched_ordinary": len(controls),
                "initial": first[:, ix].tolist(),
                "unidentified": residual[:, ix].tolist(),
                "paths": {},
            }
            for j, arm in enumerate(keys):
                meta["paths"][arm] = {
                    str(ws): concentration(transfer[h, ix, j], targets[ix], gap)
                    for h, ws in enumerate(SPEEDS)
                }
                meta["paths"][arm]["ordinary_025"] = [
                    transfer[2, l, j].sum() for l in refid
                ]
            rows.append(meta)
        out[mode] = {"forward_error": error, "peaks": rows}
    return out


def summarize(data):
    active = {d: r for d, r in data.items() if r["n"]}
    keys = next(iter(active.values()))["arms"]
    out = {}
    for arm in keys:
        periods = {}
        for d, case in active.items():
            base = case["original"]["peaks"]
            alt = case["double"]["peaks"]
            a = [r["paths"][arm] for r in base]
            b = [r["paths"][arm]["0.25"]["constant"] for r in alt]
            speed = {
                str(w): np.median([r[str(w)]["constant"] for r in a]) for w in SPEEDS
            }
            z = [r["0.25"] for r in a if "minutes" in r["0.25"]]
            refs = [
                r["0.25"]["constant"] - np.mean(r["ordinary_025"])
                for r in a
                if r["ordinary_025"]
            ]
            periods[d] = {
                "n": len(a),
                "median": speed,
                "valid": len(z),
                "shift_on_doubling": abs(speed["0.25"] - np.median(b)),
                "paired": len(refs),
                "paired_contrast": np.median(refs) if refs else None,
                "hour": np.median([r["0.25"]["hour"] for r in a]),
                "minutes": np.median([v["minutes"] for v in z], axis=0).tolist()
                if z
                else None,
                "minimum_increment_mg_L": np.median(
                    [v["lower_demand_mg_L"] for v in z], axis=0
                ).tolist()
                if z
                else None,
            }
        out[arm] = {"periods": periods}
    for arm, row in out.items():
        periods = row["periods"]
        row["survey"] = bool(
            len(periods) >= 2
            and all(
                z["n"] >= 2
                and z["median"]["0.25"] > 0.25
                and z["shift_on_doubling"] < 0.05
                and all(
                    v > out[k]["periods"][d]["median"][s]
                    for s, v in z["median"].items()
                    for k in keys
                    if k != arm
                )
                for d, z in periods.items()
            )
        )
        row["preferential"] = bool(
            row["survey"]
            and all(
                z["paired"] and z["paired_contrast"] >= 0.15 for z in periods.values()
            )
        )
    return out


if __name__ == "__main__":
    cases = {
        d: evaluate(Path(sys.argv[1]), Path(sys.argv[3]), d, x)
        for d, s, x in observations(Path(sys.argv[2]))
        if d in replay.DATES and s == "OH4"
    }
    out = {"runs": cases, "summary": summarize(cases)}
    Path(sys.argv[4]).write_text(json.dumps(out, allow_nan=False, indent=2) + "\n")
    for k, r in out["summary"].items():
        print(k, r["survey"], r["preferential"])
        if k == "94":
            print(json.dumps(r["periods"]))
