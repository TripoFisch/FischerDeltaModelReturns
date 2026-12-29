"""Transport only the part of a residual with evidence of a source upstream."""

import numpy as np
from bay_forecast_layers_20261229.hybrid import research
from clocks import entire, matrices
from engine import TRAIN, N
from stage import generation, predicted

from travel import history


def contact(u, L):
    # Backward characteristic with constant velocity over each 15-minute step.
    # The first crossing in the previous 24.75 hours is sufficient.
    paths = 900.0 * np.lib.stride_tricks.sliding_window_view(u, 99)[N - 98 :, ::-1]
    offsets = np.cumsum(paths, axis=1)
    found = np.any(offsets >= L, axis=1)
    assert found.shape == (N,)
    ix = np.argmax(offsets >= L, axis=1)
    endpoint = offsets[np.arange(N), ix]
    last = paths[np.arange(N), ix]
    elapsed = 0.25 * (ix + 1) - (endpoint - L) * 0.25 / np.where(found, last, 1.0)
    assert np.all((elapsed[found] > 0) & (elapsed[found] <= 24.75))
    return np.where(found, elapsed, 0.0), found


def run(w, k):
    from travel import travel

    control = predicted("travel", k)
    _, info = travel(w, k)
    A = matrices(w)[0]
    v = entire(A, w["flow"])
    site = k.split("-")[-1]
    west = site == info["west"]
    other = w["east" if west else "west"]
    remote = np.nanmean(other)
    here = np.nanmean(w["bottom"])
    delta = remote - here
    allowed = info["enabled"] and abs(delta) > 0.03 * (remote + here)
    proceed = bool(allowed and delta > 0.0)
    forbid = bool(allowed and delta < 0.0)
    u = v[:, 0] * (-1 if west else 1)
    age, arrival = contact(u, w["L"])
    info = {
        "enabled": proceed,
        "reverse": forbid,
        "contrast": float(delta),
        "crossed": int(arrival.sum()),
        "age_h": float(np.mean(age[arrival])) if arrival.any() else None,
        "turns": int((np.diff(np.sign(u[N:])) != 0).sum()),
    }
    low = control["lower"]
    if proceed:
        tide, _local = history(w["bottom"], A)
        _, far = history(other, A)
        adjusted = np.clip(tide + far(TRAIN - age), 1.0, 60000.0)
        trace = np.where(arrival, adjusted, low["prior"])
    else:
        trace = low["prior"]
    lo = {"original": low["prior"], "first": trace}
    for rule in ("tidal", "internal", "net"):
        lo[rule] = low[rule] if proceed else low["prior"]
        lo["opposite_" + rule] = low[rule] if forbid else low["prior"]
    ans = {"lower": lo}
    if "upper" in control:
        _, s, _ = research(w, k)
        hi = control["upper"]
        lo["exchange"] = lo["tidal"]
        lo["contrast"] = lo["tidal"]
        h = {tag: hi["prior"] for tag in lo}
        if forbid:
            h["exchange"] = hi["tidal"]
        upper = lo["contrast"] - s["shift"]
        h["contrast"] = np.clip(upper, 1.0, 60000.0)
        ans["upper"] = h
        ans["delta"] = {tag: x - h[tag] for tag, x in lo.items()}
        info["limited"] = int((h["contrast"] != upper).sum())
    return ans, info


if __name__ == "__main__":
    generation("intrusion", run)
