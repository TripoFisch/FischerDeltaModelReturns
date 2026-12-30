"""Fixed issue-day and continuously centred differences between bank and river."""

import margin
import numpy as np

NAMES = ("cycles", "retain", "multiple", "sliding", *margin.NAMES)


def centre(delta):
    result = np.empty_like(delta)
    for start in range(0, len(delta), 96):
        block = slice(start, start + 96)
        result[block] = delta[block] - delta[block].mean()
        if abs(result[block].sum()) >= 1e-10:
            raise ValueError("Daily mean shift")
    return result


def continuous(delta):
    # Half-weight both 12-hour endpoints for a 24-hour mean.
    if len(delta) < 97:
        raise ValueError("Insufficient history for a full cycle")
    w = np.ones(97)
    w[0] = w[-1] = 0.5
    baseline = np.convolve(delta, w, mode="same") / np.convolve(
        np.ones_like(delta), w, mode="same"
    )
    return delta - baseline


def jumps(correction):
    edge = [
        abs(correction[i] - correction[i - 1]) for i in range(96, len(correction), 96)
    ]
    inside = [
        abs(np.diff(correction[i - 96 : i])).max()
        for i in range(96, len(correction), 96)
    ]
    return {
        "count": sum(int(x > y) for x, y in zip(edge, inside, strict=True)),
        "largest_C": float(max(edge)),
    }


def predict(features):
    old, diagnostic = margin.predict(features)
    y = features["pair"]
    passive = old["passive"]
    candidate = {
        "cycles": y + centre(old["margin"] - y),
        "retain": passive + centre(old["margin"] - passive),
        "multiple": passive + centre(old["spectrum"] - passive),
        "sliding": y + continuous(old["margin"] - y),
    }
    info = {m: jumps(p - y) for m, p in candidate.items()}
    info["closure"] = diagnostic["heat_error"]
    return {**old, **candidate}, info
