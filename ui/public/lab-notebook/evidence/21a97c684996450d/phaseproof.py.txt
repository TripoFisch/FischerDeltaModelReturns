"""Compare physical cycles using only the most recent pre-issue hours."""

import numpy as np
from clockset import run
from dailyrange import basis, fit
from heatdelay import lagged
from tideflow import speed, trailing

MODES = ("weighted", "best", "physical")


def solar_signals(frame, name):
    sun = lagged(
        frame.sun, frame.stage_volume / frame.area, np.full(len(frame.sun), 1 / 86400.0)
    )
    v = speed(frame, name)
    return np.column_stack(
        (sun, frame.stage_volume - trailing(frame.stage_volume), v - trailing(v))
    )


def solve(frame, fields, cut):
    n = len(frame.observed_clock)
    early = frame.observed_clock <= cut
    ok = early & np.isfinite(frame.observed) & np.isfinite(fields[:n]).all(axis=1)
    hours = (frame.observed_clock - frame.issue) / 3600
    m = fields[:n][ok]
    _, rev, count = np.unique(
        np.ceil(hours[ok]), return_inverse=True, return_counts=True
    )
    if len(count) < 120:
        return None
    scale = m.std(axis=0)
    if np.min(scale) < 1e-9:
        return None
    unit = (np.clip(fields, m.min(axis=0), m.max(axis=0)) - m.mean(axis=0)) / scale
    design = np.column_stack((np.ones(n), hours / 24, unit[:n]))[ok]
    w = count[rev] ** (-0.5)
    params, _, rank, sv = np.linalg.lstsq(
        design * w[:, None], frame.observed[ok] * w, rcond=None
    )
    if rank != len(params) or sv[0] >= 1000 * sv[-1] or params[2] < 0:
        return None
    return unit @ params[2:], float(params[2] / scale[0]), len(count)


def weights(y, t, cycles):
    _, rev, n = np.unique(np.ceil(t), return_inverse=True, return_counts=True)
    if len(n) < 12:
        return None
    diff = cycles - y
    delta = np.array([(np.bincount(rev, weights=z) / n) for z in diff])
    error = np.var(delta, axis=1)
    if min(error) == 0:
        share = (error == 0).astype(float)
    else:
        share = 1 / error
    return share / share.sum(), int(np.argmin(error)), len(n)


def pretest(frame, name, end):
    t = frame.observed_clock
    cut = end - 18 * 3600
    valid = (t > cut) & (t <= end) & np.isfinite(frame.observed)
    hours = (t - frame.issue) / 3600
    prior = fit(hours, np.where(t <= cut, frame.observed, np.nan))
    z = solar_signals(frame, name)
    both = solve(frame, z, cut)
    reduced = solve(frame, z[:, :2], cut)
    if prior is None or both is None or reduced is None:
        return None
    old = basis(hours)[:, 2:] @ prior[0][2:]
    cycles = np.array([old, both[0][: len(t)], reduced[0][: len(t)]])
    answer = weights(frame.observed[valid], hours[valid], cycles[:, valid])
    if answer is None:
        return None
    share, key, nt = answer
    return share, key, int(min(prior[1], both[2], reduced[2])), nt


def effect(frame, name, issue, controls):
    check = pretest(frame, name, issue.cutoff)
    if check is None:
        share = np.array([1.0, 0, 0])
        key = 0
        note = {"fallback": True}
    else:
        share, key, n, count = check
        note = {
            "weights": share.tolist(),
            "choice": key,
            "prior": n,
            "validation": count,
            "split": issue.cutoff - 18 * 3600,
        }
    stack = np.array([controls[m] for m in ("rolling", "joint", "volume")])
    return {
        "weighted": share @ stack,
        "best": stack[key],
        "physical": np.mean(stack[1:], axis=0),
    }, note


if __name__ == "__main__":
    run("phaseproof", MODES, effect)
