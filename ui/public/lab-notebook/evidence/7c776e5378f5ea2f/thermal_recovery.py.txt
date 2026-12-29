"""Independently test issue-only recovery and shorter-term bias estimates."""

import json
import os
from pathlib import Path

import numpy as np

from thermal_anchor import scale
from thermal_guard import plateau
from thermal_memory import DAY, ISSUES, H, inputs, put, sun
from thermal_scores import collect, evaluate

ARMS = (
    *sun.METHODS,
    "isolated",
    "hourbias",
    "mature",
    "beforemean",
    "beforelast",
    "carry",
)


def cycles(h):
    return sun.cycles.habitat.waves(h, [12.4206, 24.0])


def residuals(b, t):
    h = (b[:, 0] - t) / H
    wave = cycles(h)
    d = np.column_stack((np.ones(len(b)), h / 168.0, wave))
    w, _, rank, _ = np.linalg.lstsq(d, b[:, 1], rcond=None)
    assert rank == 6
    return b[:, 1] - wave @ w[2:], w[2:]


def differences(a, t):
    b = sun.history(a, t)[0]
    d, _ = residuals(b, t)
    h = (b[:, 0] - b[-1, 0]) / H
    recent = h > -3
    prior = (h > -25) & ~recent
    abnormal = abs(np.median(d[recent]) - np.median(d[prior])) > 3 * scale(d[prior])
    first = np.median(d[h > -25]) - d[-1] if abnormal else 0.0
    offsets = []
    for day in range(1, 8):
        end = t - day * DAY
        prev = sun.history(a, end)
        if prev is None:
            continue
        seq = prev[0]
        if seq[-1, 0] - end != b[-1, 0] - t:
            continue
        v, _ = residuals(seq, end)
        offsets.append(v[-1] - np.median(v[seq[:, 0] > end - 25 * H]))
    second = 0.0
    if len(offsets) == 7:
        median = np.median(offsets)
        second = -np.sign(median) * max(
            0.0, abs(median) - np.median(abs(np.asarray(offsets) - median))
        )
    return [first, second]


def matured(i, past):
    # Day one at origin i-1 has just ended at the current 08 UTC cutoff.
    block = past[max(0, i - 28) : i]
    z = block[np.isfinite(block)]
    if len(z) < 14:
        return 0.0
    median = np.median(z)
    return -np.sign(median) * max(0.0, abs(median) - 1.2533 * scale(z) / len(z) ** 0.5)


def repair(b, t, reference, previous):
    d, w = residuals(b, t)
    target = cycles(sun.HOURS) @ w
    seasonal = reference[:, 4] - reference[:, 2]
    tail = b[:, 0] > b[-1, 0] - DAY
    assert tail.sum() >= 18
    median = np.median(d[tail]) + target + seasonal
    latest = d[-1] + target + seasonal
    carry = latest.copy()
    if previous is not None and np.isfinite(previous).all():
        carry[:-24] = previous[24:]
    return np.stack((median, latest, carry), axis=1)


def main():
    groups, data = inputs()
    with np.load(Path(os.environ["RESEARCH"]) / "build/heat.npz") as z:
        names = z["names"].tolist()
        truth = z["truth"]
        base = z["pred"][:, :, :, :, :5]
    out = np.full((*truth.shape, len(ARMS)), np.nan)
    out[:, :, :, :, :5] = base
    cold = np.full((len(ISSUES), len(names)), np.nan)
    alerts = []
    sensitivities = {"3": [], "12": [], "1C": [], "3C": [], "strict": []}
    for i, t in enumerate(ISSUES):
        for j, s in enumerate(names):
            if not np.isfinite(base[i, j, 0, 0, 0]):
                continue
            a = data[s]
            past = a[a[:, 0] <= t]
            correction = differences(past, t) + [matured(i, cold[:, j])]
            if i % 14 == 0:
                poison = a.copy()
                poison[poison[:, 0] > t, 1] = 1.0e5
                np.testing.assert_array_equal(differences(poison, t), correction[:2])
                future = cold[:, j].copy()
                future[i:] = 1.0e6
                assert matured(i, future) == correction[-1]
            original = base[i, j].reshape(336, 5)
            pred = out[i, j].reshape(336, len(ARMS))
            pred[:, 5:8] = original[:, 4, None] + np.array(correction)
            pred[:, 8:] = original[:, 4, None]
            b = plateau(past, t)
            for key, kw in zip(
                sensitivities,
                [
                    {"count": 3},
                    {"count": 12},
                    {"jump": 1.0},
                    {"jump": 3.0},
                    {"gap": 1},
                ],
                strict=True,
            ):
                if plateau(past, t, **kw) is not None:
                    sensitivities[key].append((i, s))
            if b is not None:
                prior = base[i - 1, j, :, :, 4].ravel() if i else None
                pred[:, 8:] = repair(b, t, original, prior)
                alerts.append(
                    {
                        "site": s,
                        "issue": i,
                        "last_trusted": b[-1, 0],
                        "post": b[-1, 1],
                        "value": past[-1, 1],
                    }
                )
                np.testing.assert_array_equal(plateau(a, t), b)
            if np.isfinite(truth[i, j, 0]).any():
                cold[i, j] = np.nanmean(out[i, j, 0, :, 4] - truth[i, j, 0])
    scores, flags = collect(
        names,
        groups,
        truth,
        out,
        ARMS,
        json.loads((sun.HERE / "summer.json").read_text()),
    )
    report = evaluate(scores, flags, ARMS)
    for group, sites in groups.items():
        for arm in ARMS[5:]:
            gain = {}
            for site in sites:
                avg = scores[group]["sites"][site]["all"]
                gain[site] = avg["days"] * (
                    avg["daily"]["solar"]["rms"] ** 2 - avg["daily"][arm]["rms"] ** 2
                )
            key = max(gain, key=lambda k: abs(gain[k]))
            report[arm][group].update(
                contributions=gain,
                largest=key,
                sse_without=sum(gain.values()) - gain[key],
            )
    put("guard-scores.json", scores)
    put("guard-flags.json", flags)
    put("guard-checks.json", report)
    put("guard-alarms.json", {"alerts": alerts, "sensitivity": sensitivities})
    print(alerts[:3], len(alerts), {k: len(v) for k, v in sensitivities.items()})


if __name__ == "__main__":
    main()
