"""New predictors use only historical observations, with archive forecasts fixed."""

import numpy as np
from mt_data import prepare
from mt_predict import week

from qs_assemble import data, link

METHODS = ("blend", "week", "median", "dense", "curved", "pulse", "upper")
PANELS = ("prior", "restored", "quarter")


def prior_only(t, h, e, ht, et, index, mask=False):
    cut = (index + 1) * 24
    hours = h[:cut].copy()
    event = e[: 4 * cut].copy()
    # The direct event-only records on the Feather need no added hourly values.
    # Only a separate FRA feed is eligible to restore a missing antecedent.
    use = (
        link(hours[:, 8], event[:, 8])[1]
        and not np.any(ht[:cut, 8] == "conflict")
        and not np.any(et[: 4 * cut, 8] == "conflict")
    )
    raw = hours[-7 * 24 :].reshape(7, 24, 9).transpose(2, 0, 1)
    dense = event[-7 * 96 :].reshape(7, 96, 9).transpose(2, 0, 1)
    restored = raw.copy()
    if use:
        restored[8] = np.where(np.isfinite(raw[8]), raw[8], dense[8, :, 3::4])
    if mask:
        raw[:, -1, -1] = np.nan
        restored[:, -1, -1] = np.nan
        dense[:, -1, -1] = np.nan
    return raw, restored, dense, use


def history(t, source, launch, verify):
    t, h, e, ht, et, _, _ = source
    i = np.searchsorted(t, launch)
    np.testing.assert_array_equal(t[i], launch)
    assert i.min() >= 6
    rows = []
    for j in i:
        row = prior_only(t, h, e, ht, et, j)
        if verify:
            stop = (j + 1) * 24
            a = h.copy()
            a[stop:] = np.nan
            b = e.copy()
            b[stop * 4 :] = np.nan
            after = prior_only(t, a, b, ht, et, j)
            for first, second in zip(row, after, strict=True):
                np.testing.assert_array_equal(first, second)
            masked = prior_only(t, h, e, ht, et, j, True)
            for day in masked[:3]:
                assert not np.isfinite(day).all((-2, -1)).any()
        rows.append(row)
    return [np.stack(z, 0) for z in zip(*rows, strict=True)]


def bend(d):
    # Temperature at a possible interior maximum in a three-sample parabola.
    idx = np.argmax(d, axis=-1)

    def at(n):
        return np.take_along_axis(d, n[..., None], axis=-1)[..., 0]

    left = at(np.maximum(0, idx - 1))
    mid = at(idx)
    right = at(np.minimum(idx + 1, 23))
    slope = 0.5 * (right - left)
    acceleration = left + right - 2 * mid
    v = (idx > 0) & (idx < 23) & (acceleration < -1e-10)
    offset = np.where(v, -slope / np.where(v, acceleration, 1.0), 0.0)
    height = np.where(abs(offset) <= 0.5 + 1e-10, 0.5 * slope * offset, 0.0)
    return mid + np.maximum(height, 0)


def predictors(p, history, field):
    raw, restored, dense, _ = history
    h = raw if p == "prior" else restored
    samples = dense if p == "quarter" else h
    ok = np.isfinite(samples).all((-2, -1)) & field["ready"]
    if p == "quarter":
        h = dense[..., 3::4]
    base = field["t_branch_blend"]
    residual = h.max(-1) - h.mean(-1)
    prior = samples.max(-1).mean(-1, keepdims=True)
    result = {
        "blend": field["hour_cycle_branch_blend"].max(-1),
        "week": np.broadcast_to(prior, base.shape),
        "median": base + np.median(residual, -1, keepdims=True),
    }
    if p == "quarter":
        dense_peak = dense.max(-1)
        excess = dense_peak - dense.mean(-1)
        med = np.median(excess, -1, keepdims=True)
        rising = excess[..., -3:].mean(-1) > excess[..., :3].mean(-1)
        omega = np.arange(96) * 2 * np.pi / 96.0
        basis = np.stack(
            [np.sin(omega), np.cos(omega), np.sin(2 * omega), np.cos(2 * omega)], 0
        )
        d = dense - dense.mean(-1, keepdims=True)
        smooth = d @ basis.T @ basis / 48.0
        pulse = np.median(excess - smooth.max(-1), -1, keepdims=True).clip(0, 0.5)
        result.update(
            dense=base + med,
            curved=base + np.median(bend(h) - h.mean(-1), -1, keepdims=True),
            pulse=result["blend"] + pulse * np.exp(-np.arange(1, 15) / 3),
            upper=base
            + np.where(
                rising[..., None],
                np.quantile(excess, 0.75, axis=-1, keepdims=True),
                med,
            ),
        )
        assert tuple(result) == METHODS
    return {k: week(np.where(ok[..., None], v, np.nan)) for k, v in result.items()}


def experiment(y, source):
    launch, _, field = prepare(y)
    t, _, _, _, _, _, _ = source
    i = np.searchsorted(t, launch["time"])
    after = i[:, None] + np.arange(1, 15)
    assert np.all(t[after] > launch["time"][:, None])
    histories = history(t, source, launch["time"], True)
    np.testing.assert_array_equal(histories[0], launch["hourly"][:, :, -7:])
    filled = (~np.isfinite(histories[0]) & np.isfinite(histories[1])).any((-2, -1))
    pred = {k: predictors(k, histories, field) for k in PANELS}
    targets = {}
    for case in ("base", "clean", "clock"):
        arrays = data(source, case)
        panels = {}
        for k, arr in zip(PANELS, arrays[1:4], strict=True):
            obs = arr[after].transpose(0, 2, 1, 3)
            panels[k] = week(obs.max(-1))
        targets[case] = panels
    return (
        pred,
        targets,
        {
            "masked_issues": len(i),
            "eligible_history_links": histories[3].sum(),
            "added_histories": filled,
            "launch": launch["time"],
        },
    )
