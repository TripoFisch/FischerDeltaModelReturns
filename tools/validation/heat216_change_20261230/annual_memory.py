"""A component transfer to pre-issue GEFS daily air statistics, open 2024 only."""

import hashlib
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np
import seasonal_check as sc
from yearpulse import LEAD, MET, compute, energy, partition, pulse

K = Path(os.environ["K"])
MODES = ("carry", "zero", "first")


def drive(previous, current):
    # The prior window contains only three forecast phases per launch, all valid
    # before that launch. No 2024 air observation history is inferred from it.
    if (
        previous.shape != (7, 3)
        or current.shape != (15, 3)
        or not np.array_equal(previous[-1], current[0])
    ):
        raise ValueError("Require matching fixed-phase input")
    d = previous.mean(axis=1) - previous.mean()
    power = d[:-1] @ d[:-1]
    weight = np.clip((d[:-1] @ d[1:]) / power, 0, 1) if power > 0 else 0.0
    cycle = previous.mean(axis=0)
    result = {}
    for mode in MODES:
        state = np.zeros_like(current)
        for j in range(1 if mode == "first" else 2, 15):
            state[j] = (
                (0 if mode == "zero" else weight) * state[j - 1]
                + current[j]
                - current[j - 1]
            )
        result[mode] = 0.5 * (cycle + state[1:] - current[1:]).mean(axis=1)
    return result, float(weight)


def eligible():
    x, rho = sc.obtain()
    assert np.all(np.diff(x["times"]) == 86400)
    for day, stamp in enumerate(sc.ENTRY["clocks"]):
        start = x["times"][day]
        assert stamp["start"] == start and stamp["cycle"] == start - 20 * 3600
        assert stamp["latest_modified"] <= start and stamp["verified_entries"] == 90
        assert all(stamp["cycle"] + lead * 3600 < start for lead in (6, 12, 18))
    for name in ("air-daily-2024.json", "air-extra-2024.json", "air-weights.json"):
        assert (
            hashlib.sha256((sc.INPUT / name).read_bytes()).hexdigest()
            == sc.ENTRY["files"][name]
        )
    return x, rho


def trial(x, rho, entry):
    previous = compute(x, rho)[0]["entry"]
    ref = previous if entry else x["direct"]
    arms = {k: ref.copy() for k in MODES}
    counts = dict.fromkeys(sc.NAMES, 0)
    weights = []
    for i in range(6, len(x["times"])):
        changes, r = drive(x["sky"][i - 6 : i + 1, 0, :], x["sky"][i])
        weights.append(r)
        baseline = energy(x, x["times"], i)
        for j, s in enumerate(sc.NAMES):
            if not x["active"][i, j]:
                continue
            counts[s] += 1
            factor = MET["sites"][s]["gain"]
            fixed, dose, original = partition(x, rho, i, j, baseline)
            np.testing.assert_allclose(
                fixed + original, x["direct"][i, j], rtol=0, atol=1e-10
            )
            np.testing.assert_allclose(
                fixed + 0.5 * pulse(dose, rho[j], discount=True),
                previous[i, j],
                rtol=0,
                atol=1e-10,
            )
            for k, v in changes.items():
                impulse = pulse(dose + factor * v, rho[j], discount=entry)
                scale = 0.5 if entry else 0.5 * rho[j] ** (LEAD / 24)
                value = fixed + scale * impulse
                assert np.isfinite(value).all() and -2 <= min(value) <= max(value) <= 45
                arms[k][i, j] = value
    return {"entry": previous, **arms}, counts, weights


def paired(x, candidates):
    output = {}
    methods = (*sc.BASE, *candidates)
    all_values = x | candidates
    for group, names in sc.GROUPS.items():
        idx = [sc.NAMES.index(s) for s in names]
        truth = x["truth"][:, idx, :]
        delta = truth[:, :, 24:] - truth[:, :, :-24]
        valid = np.isfinite(delta)
        shifts = {}
        offsets = {}
        for k in methods:
            model = all_values[k][:, idx, :]
            e = (model[:, :, 24:] - model[:, :, :-24] - delta)[valid]
            assert np.isfinite(e).all()
            shifts[k] = float(np.sqrt(np.mean(e * e)))
        for i in range(14):
            target = truth[i::14].reshape(-1, len(idx), 14, 24)
            members = {
                k: all_values[k][i::14][:, idx, :].reshape(target.shape)
                for k in methods
            }
            offsets[str(i)] = sc.scores(target, members, methods)
        output[group] = {"changes": shifts, "n": int(valid.sum()), "offsets": offsets}
    return output


def run(study, entry):
    x, rho = eligible()
    arms, counts, weights = trial(x, rho, entry)
    evidence = {"adjustments": counts, "memory": weights, "checks": paired(x, arms)}
    with patch.object(sc, "U", K):
        sc.grade(x, arms, evidence, study)
