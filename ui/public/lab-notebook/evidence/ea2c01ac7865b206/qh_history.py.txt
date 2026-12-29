"""Use only previously observed water. Separate the local and inlet cycles."""

import az_records
import numpy as np
from rr_data import mean

from qh_parcel import DEPTH, thermal_path


def history(y, raw, x, mode):
    issue = x["start"]
    t, obs, _, clock = az_records.hourly(y, raw[2], mode)
    j = np.searchsorted(t, issue)
    hist = j[:, None] + np.arange(-9, 1)
    late = (mode == "embargo") | ((mode == "civil") & (issue < clock))
    observed = obs["ORF25"][hist].copy()
    observed[late, -1, -1] = np.nan
    np.testing.assert_array_equal(mean(observed), x["history"][:, :, 1])
    for i, end in enumerate(j):
        check = obs["ORF25"].copy()
        check[end + 1 :] = np.nan
        if late[i]:
            check[end, -1] = np.nan
        np.testing.assert_array_equal(check[hist[i]], observed[i])
    return observed


def median(v, fallback):
    complete = np.isfinite(v).all(-1)
    rows = []
    for a, ok, b in zip(v, complete, fallback, strict=True):
        if not ok.any():
            rows.append(b)
        else:
            delta = a[ok] - a[ok].mean(-1, keepdims=True)
            shape = np.median(delta, axis=0)
            rows.append(shape - shape.mean())
    return np.stack(rows), complete.sum(-1)


def delay(block, tau):
    raw = block.reshape(len(tau), -1)
    target = np.arange(72, 240, dtype=float)[None, :] - tau[:, None]
    left = np.floor(target).astype(int)
    alpha = target - left
    a = np.take_along_axis(raw, np.maximum(0, left), axis=1)
    b = np.take_along_axis(raw, np.clip(left + 1, 0, 239), axis=1)
    shifted = np.where(left < 0, np.nan, np.where(alpha == 0, a, a + (b - a) * alpha))
    return shifted.reshape(len(tau), 7, 24)


def projected(x, upstream):
    block = x["cycle"][:, -7:]
    low, tau, retain = thermal_path(x, DEPTH)
    held = np.where(
        np.isfinite(block[:, -1]).all(-1, keepdims=True),
        block[:, -1] - block[:, -1].mean(-1, keepdims=True),
        0.0,
    )
    centre, count = median(block, np.zeros_like(held))
    into = delay(upstream, tau)
    removed, n = median(block - retain[:, None, None] * into, centre)
    reverse, _ = median(block + retain[:, None, None] * into, centre)
    zero, _ = median(block - retain[:, None, None] * upstream[:, -7:], centre)
    valid = low[:, None]
    out = {
        "cycle": held,
        "median": centre,
        "flat": np.zeros_like(held),
        "local": np.where(valid, removed, centre),
        "zero": np.where(valid, zero, centre),
        "wrong": np.where(valid, reverse, centre),
    }
    return {k: v[:, None, :] for k, v in out.items()}, {
        "any": (count > 0).sum(),
        "paired": ((n > 0) & low).sum(),
        "days": n,
    }
