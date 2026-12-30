"""Benchmark the sampled flows and clocks over all addressed Delta junctions."""

import json
import sys
from pathlib import Path

import numpy as np
from archive import read
from system import System


def apply(mask, s):
    return np.where(mask[:, None, :], s.reference, s.mean)


def routing(s, q):
    # Total variation in outgoing shares. Include waiting as a separate outcome.
    x = np.maximum(q, 0.0).reshape(-1, q.shape[-1])
    totals = (s.junction @ x.T).T
    x /= np.where(totals > 0, totals, 1.0)[:, s.groups]
    return x, totals > 0


def changed(s, q):
    a, b = routing(s, q)
    base, active = s.route
    v = ((s.graph @ abs(a - base).T).T + (active[:, : s.n] != b[:, : s.n])) / 2
    v[:, s.boundary] = 0.0
    return v.reshape(s.count, 3, s.n)


def guarded(s, tol, tv=None):
    nodes = s.node_event.copy()
    if tv is not None:
        nodes[:, : s.n] |= s.tv0 > tv
    first = nodes[:, s.groups]
    rounds = 0
    while True:
        full = nodes[:, s.groups]
        step = apply(full, s)
        volume = s.vsmall[1:].reshape(s.count, 3, -1)
        extra = s.balance(step) - s.basevolume
        bad = (np.abs(extra) > tol * np.maximum(volume, 1.0e-9)) | (
            (volume > 0) & (volume + extra <= 0)
        )
        bad |= (s.basevolume + volume > 0) & (s.basevolume + volume + extra <= 0)
        if not bad.any():
            break
        faces = (s.links.T @ bad.any(axis=1).T).T > 0
        restore = (s.junction @ faces.T).T > 0
        assert (restore & ~nodes).any()
        nodes |= restore
        rounds += 1
    return step, int(full.sum()), rounds, int(first.sum())


def stats(s, q, detailed):
    diff = q - s.reference
    volume = s.vsmall[1:].reshape(s.count, 3, -1)
    residual = s.balance(q)
    drift = residual - s.basevolume
    extra = (s.graph @ diff.reshape(-1, q.shape[-1]).T).T
    residual_j = (s.graph @ q.reshape(-1, q.shape[-1]).T).T
    nonsea = ~s.boundary
    tv = changed(s, q)
    quarter = 300 * abs(diff.sum(axis=1))
    gross = 300 * abs((abs(q) - abs(s.reference)).sum(axis=1))
    relative = abs(drift) / np.maximum(volume, 1.0e-9)
    m = abs(300 * diff.cumsum(axis=1))
    worst = np.unravel_index(int(abs(residual).argmax()), residual.shape)
    location = int(s.activevol[worst[2]])
    r = {
        "extra_quarters": int(detailed),
        "detailed_fraction": detailed / s.event.size,
        "flow_scalar_share": (1 + 2 * detailed / s.event.size) / 3,
        "sign_conflicts": int(np.count_nonzero(np.sign(q) != np.sign(s.reference))),
        "opposite": int(np.count_nonzero(q * s.reference < 0)),
        "net_error_m3": float(quarter.sum()),
        "gross_error_m3": float(gross.sum()),
        "gross_channel_error_m3": float(gross[:, s.kinds == "channel"].sum()),
        "net_channel_error_m3": float(quarter[:, s.kinds == "channel"].sum()),
        "peak_passage_m3": float(m.max()),
        "mean_passage_m3": float(m.mean()),
        "base_plus_clock_junction_m3s": float(abs(residual_j[:, nonsea]).max()),
        "additional_junction_m3s": float(abs(extra[:, nonsea]).max()),
        "peak_storage_residual_m3": float(abs(residual).max()),
        "peak_storage_index": location,
        "peak_channel_residual_m3": float(abs(residual[:, :, s.activevol < s.p]).max()),
        "peak_pool_residual_m3": float(abs(residual[:, :, s.activevol >= s.p]).max()),
        "peak_storage_extra_m3": float(abs(drift).max()),
        "peak_storage_extra_fraction": float(relative.max()),
        "storage_over_1pct": int((relative > 0.01).sum()),
        "closed_wet": int(((volume <= 0) & (volume + drift > 0)).sum()),
        "wet_closed": int(((volume > 0) & (volume + drift <= 0)).sum()),
        "new_nonpositive": int(
            ((volume + s.basevolume > 0) & (volume + residual <= 0)).sum()
        ),
        "peak_share": float(tv.max()),
        "mean_share": float(tv[:, :, nonsea].mean()),
        "share_over_1pp": int((tv > 0.01).sum()),
    }
    return r


def run(root, day):
    s = System(*read(root, day))
    s.route = routing(s, s.reference)
    coarse = apply(np.zeros_like(s.event), s)
    s.tv0 = changed(s, coarse).max(axis=1)
    v = s.reference
    f = v[:, -1:, :]
    previous = s.q[:-1:3, None, :]
    t = (np.arange(3)[None, :, None] + 0.5) / 3
    rows = {}
    info = s.info()
    strong = s.event & (abs(v).max(axis=1) > 0.01)
    info.update(
        {
            "event_faces": int(s.event.sum()),
            "event_quarters": int(s.event.any(axis=1).sum()),
            "volume_records": int(s.basevolume.size),
            "face_quarters": int(s.event.size),
            "strong_faces": int(strong.sum()),
            "strong_quarters": int(strong.any(axis=1).sum()),
            "true_channel_gross": float(abs(v[:, :, s.kinds == "channel"]).sum() * 300),
        }
    )
    rows["reference"] = stats(s, v, s.event.size)
    rows["sampled"] = stats(s, previous * (1 - t) + f * t, 0)
    rows["last"] = stats(s, np.broadcast_to(f, v.shape), 0)
    rows["mean"] = stats(s, coarse, 0)
    masks = {
        "global": np.broadcast_to(s.event.any(axis=1)[:, None], s.event.shape),
        "independent": s.event,
        "node": s.node_event[:, s.groups],
    }
    for name, mask in masks.items():
        rows[name] = stats(s, apply(mask, s), int(mask.sum()))
    for tol in (0.01, 0.001, 0.0001):
        for shares in (None, 0.01):
            q, m, r, orig = guarded(s, tol, shares)
            a = stats(s, q, m)
            a.update({"passes": r, "initial_count": orig})
            rows[f"guard{tol}" + ("_tv" if shares else "")] = a
    return {"start": day, "setup": info, "tests": rows}


if __name__ == "__main__":
    day = sys.argv[3]
    r = run(Path(sys.argv[1]), day)
    (Path(sys.argv[2]) / (day + ".json")).write_text(
        json.dumps(r, indent=2, allow_nan=False) + "\n"
    )
    print(day, r["setup"])
