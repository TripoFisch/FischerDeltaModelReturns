"""One launch at a time. External references and targets never enter launch()."""

from __future__ import annotations

import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from fdmr_plugins.fvcom import extend

from collect_strait import LEVELS
from support_strait import REGION, civil, dump, timestamp

STORE = Path(os.environ["ST"])
H = 59 * 24
HOUR = 3600
LEADS = np.arange(1, 337)
STATIONS = len(LEVELS)
WEATHER = (0, 1, 3)
MATRIX_NAMES = {
    "control": "72-hour stage offset",
    "annual": "Annual harmonic",
    "hold": "Hold last measured value",
    "recent": "25-hour offset",
    "decay": "Weather relaxes",
    "common": "Coherent weather relaxes",
    "local": "59-day harmonics",
    "grouped": "Four frequency families",
    "split": "Two half records",
    "volume": "Marsh water level",
    "rate": "Marsh filling rate",
    "drain": "Different filling and draining",
}


def training():
    d = np.load("fit-inputs.npz")
    t, y = d["t"], d["obs"]
    fits = []
    # Fit each site independently, preventing one outage masking a different shore.
    for j in range(STATIONS):
        fit = extend.fit(t, np.zeros(len(t)), {"level": y[:, j : j + 1]})
        fits.append(fit.coef["level"][:, 0])
    return np.array(fits).T


def source(t, names=tuple(extend.SPEEDS)):
    return extend.design(t, np.zeros(len(t)), names)


def family(basis, coef):
    # One gain and one quadrature for each species. Leave close strong/weak
    # pairs in their existing proportions instead of fitting nearly equal clocks.
    pairs = basis[:, 2:].reshape(len(basis), -1, 2)
    amp = coef[2:].reshape(-1, 2)
    species = np.rint(np.array(list(extend.SPEEDS.values())) / 15).astype(int)
    columns = [basis[:, 0]]
    for g in range(1, 5):
        m = species == g
        columns += [
            (pairs[:, m, :] * amp[m, :]).sum((1, 2)),
            (pairs[:, m, :] * (amp[m, ::-1] * [-1, 1])).sum((1, 2)),
        ]
    return np.column_stack(columns)


def fit_deviation(x, resid, mask):
    use = np.where(mask)[0]
    a = np.linalg.lstsq(x[use], resid[use], rcond=1e-10)[0]
    return x @ a


def zero_recent(value, ok):
    return value - value[H - 72 : H][ok[-72:]].mean(axis=0)


@lru_cache(None)
def pools():
    regions = json.loads((REGION / "marsh_storage.json").read_bytes())["areas"]
    support = json.loads(Path("shore.json").read_bytes())
    out = {}
    for i, s in enumerate(LEVELS):
        r = support[s]["storage"]
        if not r["eligible"]:
            continue
        u = [
            u
            for a in regions
            if s == a["station"].split()[1]
            for u in a.get("units", [])
        ]
        out[i] = (r["mllw_navd88_m"], [(v["levels"], v["volumes"]) for v in u])
    return out


def storage_effects(index, curve, regressors, remaining, ok):
    # curve includes a spare predicted hour on each side. Use a centered
    # one-hour difference on that curve. No future observation is differenced.
    if index not in pools():
        return np.zeros((len(curve) - 2, 3))
    level, units = pools()[index]
    volume = sum(np.interp(curve + level, z, v) for z, v in units)
    rate = (volume[2:] - volume[:-2]) / 7200
    volume = volume[1:-1]
    terms = np.column_stack([volume, rate, rate.clip(0)])
    use = np.where(ok)[0]
    # Residualize the storage functions against the existing sinusoidal
    # columns using the past only. Explicitly reject unidentifiable effects.
    ctrl = regressors[use]
    terms -= regressors @ np.linalg.lstsq(ctrl, terms[use], rcond=1e-10)[0]
    scale = np.sqrt((terms[use] ** 2).mean(0))
    terms /= np.where(scale > 1e-7, scale, 1)
    result = []
    for cols in ([0], [1], [0, 1, 2]):
        a = terms[:, cols]
        if np.any(scale[cols] <= 1e-7) or np.linalg.cond(a[use]) > 1e5:
            result.append(np.zeros(len(terms)))
        else:
            result.append(zero_recent(fit_deviation(a, remaining, ok), ok))
    return np.array(result).T


def launch(issue, obs_t, history, coef, delay=1):
    """History is exactly 59 days ending at issue minus the specified delay."""
    if history.shape != (H, STATIONS) or not np.array_equal(
        obs_t, issue + HOUR * np.arange(-H - delay + 1, -delay + 1)
    ):
        raise ValueError("bad cutoff or missing historical clocks")
    valid = np.isfinite(history)
    if (
        np.any(valid.sum(0) < H * 0.85)
        or np.any(valid[-25:].sum(0) < 20)
        or np.any(valid[-72:].sum(0) < 58)
    ):
        return None
    if not np.all(np.isfinite(coef)):
        raise ValueError("bad harmonic fit")
    whole = np.arange(obs_t[0] - HOUR, issue + 338 * HOUR, HOUR)
    basis = source(whole)
    annual = basis @ coef
    reference = annual[1:-1]
    times = whole[1:-1]
    assert np.array_equal(times[:H], obs_t)
    assert np.array_equal(times[-336:], issue + HOUR * LEADS)
    residual = history - reference[:H]
    med = np.nanmean(residual[-72:], 0)
    fast = np.nanmean(residual[-25:], 0)
    monthly = np.nanmean(residual[-H // 2 :], 0)
    base = reference + med
    recently = fast - monthly
    ocean = np.median(recently[list(WEATHER)])
    tau = (LEADS + delay - 1)[:, None]
    met = np.exp(-tau / 36)
    delta = monthly + recently * met
    common = monthly + ocean * met + (recently - ocean) * np.exp(-tau / 12)
    last = np.array([history[valid[:, j], j][-1] for j in range(STATIONS)])
    pred = {
        "control": base[-336:],
        "annual": reference[-336:],
        "hold": np.broadcast_to(last, (336, STATIONS)),
        "recent": reference[-336:] + fast,
        "decay": reference[-336:] + delta,
        "common": reference[-336:] + common,
    }
    for k in ("local", "grouped", "split", "volume", "rate", "drain"):
        pred[k] = np.empty_like(pred["control"])
    x = source(times, extend.resolvable(H, 1))
    for j in range(STATIONS):
        present = valid[:, j]
        y = residual[:, j]
        local = zero_recent(fit_deviation(x, y, present), present)
        bands = family(basis, coef[:, j])
        response = fit_deviation(bands[1:-1], y, present)
        grouped = zero_recent(response, present)
        raw = fit_deviation(bands[1:-1], y, present & (np.arange(H) < H // 2))
        other = fit_deviation(bands[1:-1], y, present & (np.arange(H) >= H // 2))
        split = zero_recent((raw + other) / 2, present)
        for k, c in (("local", local), ("grouped", grouped), ("split", split)):
            pred[k][:, j] = (base[:, j] + c)[-336:]
        full = annual[:, j] + med[j]
        # Apply exactly the same pooled-family correction at bracketing times.
        idx = np.flatnonzero(present) + 1
        previous = bands @ np.linalg.lstsq(bands[idx], y[present], rcond=1e-10)[0]
        curve = full + previous - response[H - 72 : H][present[-72:]].mean()
        np.testing.assert_allclose(curve[1:-1], base[:, j] + grouped, atol=1e-10)
        correction = storage_effects(
            j,
            curve,
            np.column_stack([x, bands[1:-1]]),
            history[:, j] - curve[1 : H + 1],
            present,
        )
        for col, key in enumerate(("volume", "rate", "drain")):
            pred[key][:, j] = pred["grouped"][:, j] + correction[-336:, col]
    if not all(np.isfinite(p).all() for p in pred.values()):
        raise ValueError("unsupported prediction")
    return pred


def calendar(sample):
    year = "2023" if sample == "develop" else "2024"
    start = timestamp(year + "-04-02 09:00")
    end = timestamp("2023-10-17 09:00" if sample == "develop" else "2024-12-15 09:00")
    return np.arange(start, end + 1, 72 * HOUR)


def run(sample, delay=1):
    coef = training()
    a = np.load(sample + "-inputs.npz")
    t, y = a["t"], a["obs"]
    issue = calendar(sample)
    if sample == "transfer":
        issue = np.union1d(
            issue,
            np.arange(
                timestamp("2024-11-01 09:00"),
                timestamp("2024-12-15 09:00") + 1,
                24 * HOUR,
            ),
        )
    usable = []
    output = []
    for now in issue:
        k = int(np.searchsorted(t, now))
        h = slice(k + 1 - delay - H, k + 1 - delay)
        result = launch(now, t[h], y[h], coef, delay)
        if result is not None:
            usable.append(now)
            output.append(result)
    print(sample, delay, "ready", len(usable), "requested", len(issue))
    label = f"water-{sample}-{delay}"
    dump(
        label + "-launches",
        {
            "requested": [civil(v) for v in issue],
            "unavailable": [civil(v) for v in issue if v not in usable],
        },
    )
    base = {"t": np.array(usable), "coef": coef}
    matrices = {name: np.stack([row[name] for row in output]) for name in MATRIX_NAMES}
    np.savez_compressed(STORE / (label + ".npz"), **base, **matrices)


if __name__ == "__main__":
    for phase in sys.argv[1:]:
        for delay_h in (1, 5):
            run(phase, delay_h)
