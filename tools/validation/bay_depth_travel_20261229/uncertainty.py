"""Challenge the two receiving profiles using only data through an earlier cutoff."""

import numpy as np
from clocks import entire, matrices
from engine import TRAIN, N, good
from stage import generation, predicted

from intrusion import contact


def level(y, A, stop):
    tide = entire(A, y)
    residual = y - tide[:N]
    valid = np.isfinite(residual)
    line = np.column_stack([np.ones(N), (np.arange(N) - stop) / 96.0])
    intercept, slope = np.linalg.lstsq(line[valid], residual[valid], rcond=None)[0]
    closing = residual[stop - 100 : stop]
    recent = float(np.nanmean(closing)) if np.isfinite(closing).sum() >= 50 else 0.0
    change = (
        np.sign(recent) * min(abs(recent), abs(intercept))
        if recent * intercept > 0
        else 0.0
    )
    count = np.convolve(valid.astype(float), np.ones(100))[:N]
    total = np.convolve(np.where(valid, residual, 0.0), np.ones(100))[:N]
    past = np.where(count >= 75, total / np.maximum(count, 1), 0.0)

    def forecast(h):
        before = np.interp(h, TRAIN - stop / 4, past)
        return np.where(
            h < 0,
            before,
            change + 7 * slope * (1.0 - np.exp(-np.maximum(h, 0.0) / 168.0)),
        )

    return tide[N:], forecast


def run(w, k):
    frozen = predicted("intrusion", k)["lower"]
    site = k.split("-")[-1]
    west = site == "CM24"
    local = w["bottom"]
    remote = w["east"] if west else w["west"]
    nominal = all(good(q).sum() >= 0.8 * N for q in [local, remote, w["flow"]])
    programs = {
        "h0": (0, 0.0, 0),
        "h1": (1, 0.0, 0),
        "h6": (6, 0.0, 0),
        "h24": (24, 0.0, 0),
        "minus3": (0, -0.03, 0),
        "plus3": (0, 0.03, 0),
        "minus5": (0, -0.05, 0),
        "plus5": (0, 0.05, 0),
        "early": (0, 0.0, -1),
        "late": (0, 0.0, 1),
    }
    fields = {}
    info = {}
    for tag, (lag, gain, step) in programs.items():
        stop = N - 4 * lag
        q = local.copy() * (1.0 + gain)
        r = remote.copy() * (1.0 - gain)
        if step > 0:
            r = np.r_[np.nan, r[:-1]]
        elif step < 0:
            r = np.r_[r[1:], np.nan]
        u = w["flow"].copy()
        for x in (u, q, r):
            x[stop:] = np.nan
        A = matrices({"flow": u, "t": w["t"]})[0]
        active = nominal and all(good(x).sum() >= 0.8 * stop for x in (q, r, u))
        contrast = np.nanmean(r) - np.nanmean(q)
        floor = 0.03 * (np.nanmean(r) + np.nanmean(q))
        enabled = active and contrast > floor
        incoming = active and contrast < -floor
        g = TRAIN + lag
        wave, forecast = level(q, A, stop)
        base = forecast(g)
        x = entire(A, u[:, 0]) * (-1 if west else 1)
        lagged = {
            j: base
            for j in (
                "control",
                "travel",
                "internal",
                "first",
                "instant",
                "reverse",
                "dummy",
                "back",
            )
        }
        if enabled or incoming:
            L = w["L"]
            _, other = level(r, A, stop)
            speed = np.sqrt(2.0) * np.nanstd(u.mean(1))
            tidal = L / speed * np.pi / 3600.0
            internal = (
                2.0
                * L
                / np.sqrt(9.81 * w["H"] * 0.00075 / 1500.0 * max(1.0, abs(contrast)))
                / 3600.0
            )
            cap = min(1.0, speed * 12.420601 * 3600.0 / np.pi / L)
            for name, h in (("travel", tidal), ("internal", internal)):
                n = min(N, max(1, round(h * 4.0)))
                fraction = np.convolve(
                    (x > 0.0).astype(float), np.ones(n) / n, "valid"
                )[N - n + 1 :]
                diff = other(g - h) - base
                if enabled:
                    lagged[name] = base + cap * fraction * diff
                    if name == "travel":
                        lagged["reverse"] = base + cap * (1.0 - fraction) * diff
                        lagged["dummy"] = base + cap * fraction * (forecast(g) - base)
                elif name == "travel":
                    lagged["back"] = base + cap * fraction * diff
            if enabled:
                age, arrived = contact(x, L)
                lagged["first"] = np.where(arrived, other(g - age), base)
                lagged["instant"] = base + 0.5 * cap * (other(g) - base)
        for arm, p in lagged.items():
            fields[tag + "_" + arm] = np.clip(wave + p, 1.0, 60000.0) / (1.0 + gain)
        if tag == "h0":
            for a, b in (
                ("travel", "tidal"),
                ("back", "opposite_tidal"),
                ("first", "first"),
                ("control", "original"),
            ):
                np.testing.assert_allclose(fields["h0_" + a], frozen[b], atol=1.0e-7)
        info[tag] = {
            "eligible": bool(enabled),
            "reversed": bool(incoming),
            "gap": float(contrast),
            "threshold": float(floor),
            "scale": 1.0 + gain,
        }
    return {"lower": fields}, info


if __name__ == "__main__":
    generation("uncertainty", run)
