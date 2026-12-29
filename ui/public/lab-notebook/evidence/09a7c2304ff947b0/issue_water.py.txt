"""Restart alternatives, restricted to inputs available at issue."""

import sys
from unittest.mock import patch
import numpy as np
from fdmr_plugins.transport import salt_restart
import research_start as reference
from breach import HERE, save
import replay_tide as rt

MODES = (
    "identity",
    "passes",
    "hours",
    "agreement",
    "balanced",
    "flowweighted",
    "exchange",
    "onevolume",
    "minimum",
)
ANCHORS = {"OH4", "VCU", "FAL", "DSJ"}


def rebalance(x, v, change, lower, upper):
    """One constrained increment with zero volume integral."""
    centered = change - np.average(change, weights=v)
    room = np.where(centered >= 0, upper - x, x - lower)
    assert min(room) >= 0
    scale = float(
        np.min(
            np.divide(room, abs(centered), out=np.ones_like(room), where=centered != 0),
            initial=1.0,
        )
    )
    return x + scale * centered


def trace(v, q, x, dt, records, n):
    # A water parcel at material coordinate M has dM/dt = upstream Q.
    # All boundaries are absorbing. An earlier exit breaks the inference.
    assert len(v) == len(q) == len(records) and 0 <= x <= 1 and min(v) > 0
    pos = x * v.copy()
    mask = np.isfinite(records) & (records > 0)
    for j in range(1, len(v)):
        pos[:j] += q[j, 0] * dt
        mask[:j] &= (pos[:j] >= 0) & (pos[:j] < v[j])
    idx = np.flatnonzero(mask)
    cell = np.minimum(n - 1, np.floor(n * pos[idx] / v[-1]).astype(int))
    return idx, cell


def adjust(tr, g, flow, vol, obs, values, info, mode, shift=0):
    active = {
        r["channel"]
        for key in ("river", "western")
        for r in info[key]["gauges"]
        if "added" in r
    }
    if info["fallback"]["active"]:
        active.update((117, 229))
    out = {}
    for i, (name, k, x) in enumerate(obs):
        code = g.channel_ids[k]
        if code not in active:
            continue
        v, q = vol[:, k], flow[:, k, :]
        n = tr.net.n[k]
        col = tr.net.first[k] + np.arange(n)
        where = np.clip(x / g.net.length[k] + shift / n, 0.0, 1.0)
        y = values[:, i]
        keep, cell = trace(v, q, where, g.dt, y, n)
        bins = []
        for m in np.unique(cell):
            jj = keep[cell == m]
            speed = q[jj, :].mean(axis=1)
            if mode == "passes" and not (speed.min() < 0 < speed.max()):
                continue
            if len(set(((len(y) - 1 - jj) // 12).tolist())) < 2:
                continue
            bins.append((m, np.median(y[jj])))
        report = out[str(code)] = {
            "labels": len(keep),
            "supported": len(bins),
            "cells": int(n),
        }
        if len(bins) < 2:
            continue
        parts = col[[j for j, _ in bins]]
        z = np.array([y0 for _, y0 in bins])
        before = tr.c[parts].copy()
        vol0 = tr.v[parts]
        assert min(vol0) > 0
        inc = np.array(
            [reference.beyond(a, a - b) for a, b in zip(z, before, strict=True)]
        )
        y1 = rebalance(
            before, vol0, inc, np.minimum(before, z).min(), np.maximum(before, z).max()
        )
        err = abs(vol0 @ (y1 - before)) / max(1.0, vol0 @ before)
        assert min(y1) >= 0 and err < 1.0e-10
        report.update(
            residual=err, maximum=np.max(abs(y1 - before)), supported_m3=vol0.sum()
        )
        tr.c[parts] = y1
    return out


def direction(g, flow, values, obs, mode):
    original = salt_restart._stretch_report

    def analyze(grid, times, history, station, readings):
        r = original(grid, times, history, station, readings)
        if (
            "difference" not in r
            or station["site"] not in ANCHORS
            or station.get("confirm")
        ):
            return r
        k = g.channel_ids.index(station["channel"])
        (idx,) = [j for j, row in enumerate(obs) if row[1] == k]
        q = flow[:, k, :].mean(1)
        err = values[:, idx] - history[:, k]
        good = np.isfinite(err) & (values[:, idx] > 0)
        bins = []
        for s in (1, -1):
            for half in (True, False):
                sel = (
                    good
                    & (s * q > 0)
                    & (((times - times[0]) > 45000) == half)
                    & (times > times[0])
                )
                if sel.sum() < 3:
                    return r
                bins.append(float(np.mean(err[sel])))
        r.update(raw=r["difference"], bins=bins)
        if mode == "agreement":
            r["difference"] = reference.common(bins)
        elif mode == "flowweighted":
            used = good & (times > times[0])
            r["difference"] = np.average(err[used], weights=abs(q[used]))
        else:
            r["difference"] = float(np.mean(bins))
        return r

    return analyze


def replacement(v, volume_in, volume_out):
    f = volume_out / v[:-1]
    assert np.all((f >= 0) & (f <= 1))
    resident = v[0] * np.prod(1 - f)
    assert resident <= v[-1] * (1.0 + 1.0e-5)
    return dict(
        exchange=float(np.clip(1.0 - resident / v[-1], 0, 1)),
        onevolume=float(volume_in.sum() >= v.mean()),
        minimum=float(max(0.0, 1.0 - v[0] / v[-1])),
    )


def initialize(
    cfg, g, water, tr, issue, t, h, obs, values, *, mode, shift=0, scales=None
):
    assert mode in MODES and len(t) == 301 and t[-1] == g.t0 + issue * 300
    span = slice(issue - 300, issue + 1)
    flow = water.flow[span].astype(float)
    vol = water.volume[span].astype(float)
    before, added = tr.mass(), tr.added
    if scales:
        values = values.copy()
        for k, (_, i, _) in enumerate(obs):
            values[:, k] *= scales.get(g.channel_ids[i], 1.0)
    fn = (
        direction(g, flow, values, obs, mode)
        if mode in ("balanced", "flowweighted", "agreement")
        else salt_restart._stretch_report
    )
    with patch.object(salt_restart, "_stretch_report", fn):
        info = reference.initialize(cfg, g, water, tr, issue, t, h, obs, values)
    if mode in ("passes", "hours"):
        info["parcels"] = adjust(tr, g, flow, vol, obs, values, info, mode, shift)
    if mode in ("exchange", "onevolume", "minimum"):
        p = g.pool_names.index("franks_tract")
        v = water.pool_volume[span, p].astype(float)
        q = water.opening_flow[span][1:, g.net.open_pool == p].astype(float)
        inward = np.maximum(0.0, q).sum(1) * g.dt
        outward = np.maximum(0.0, -q).sum(1) * g.dt
        f = replacement(v, inward, outward)
        adjust_m = (f[mode] - 1) * info["bound"]
        tr.cp[p] += adjust_m / v[-1]
        tr.added += adjust_m
        info.update(fractions=f, adjustment=adjust_m)
    res = abs(tr.mass() - before - (tr.added - added)) / before
    assert min(tr.c) >= 0 and min(tr.cp) >= 0 and res < 1.0e-10
    info["ledger"] = res
    return info


def replay(c, mode, name=None, **kwargs):
    from functools import partial

    name = name or mode
    with patch.object(rt, "initialize", partial(initialize, mode=mode, **kwargs)):
        st, proof, obs, info = rt.start(c)
    w, src, g, i, last, tr, clock, *_ = st
    low = float("inf")

    def audit(j, q, *_):
        nonlocal low
        for a in (q.c, q.cn, q.cp):
            assert np.isfinite(a).all()
            low = min(low, float(a.min()))

    rr, y, _, b = rt.qd.run(w, src, g, i, last, obs, every=3, start=tr, tally=audit)
    notes = rt.validate(c, st, proof, rr, y, b, low)
    with np.load(rt.HERE / (c + "-margin.npz")) as z:
        np.testing.assert_array_equal(z["t"], clock[rr])
        maximum = float(abs(z["y"] - y).max())
    if mode == "identity" and not kwargs:
        assert maximum == 0
    notes.update(initial=info, max_change=maximum)
    np.savez_compressed(HERE / (c + "-" + name + ".npz"), t=clock[rr], y=y)
    save(c + "-" + name + ".json", notes)
    print(c, name, maximum, notes["residual"])


if __name__ == "__main__":
    for a in sys.argv[2:] or MODES:
        replay(sys.argv[1], a)
