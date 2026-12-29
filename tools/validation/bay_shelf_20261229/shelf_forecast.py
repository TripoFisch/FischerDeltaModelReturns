"""Generate hourly predictions from fixed earlier observations and dated weather."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from barometer import GRAVITY, RHO, memory
from forecast_strait import source
from orbit import fit_variant, harmonic, select
from support_strait import dump

from archive_shelf import BAR, DAYS, LEADS, LEVELS, SITES, ST, H
from shelf_support import DURATION, TRAIN_END, eligible

HORIZON = 336
LEAD = np.arange(1, HORIZON + 1)
DECAY = np.exp(-LEAD / 168.0)
REF = ("hold", "published", "published_recent", "annual15", "control")
ATM = (
    "instant",
    "slow",
    "weighted",
    "linear",
    "published_weighted",
    "common",
    "regional",
)


def astronomy(t, train, stations):
    # train contains no observations later than the 2020 training cutoff.
    cut = 362 * 24
    assert train.shape == (cut, len(SITES)) and t[cut] == TRAIN_END
    assert np.all(np.diff(t) == H)
    law = select(t[:cut])
    modes = law["subsets"]["long"]
    result = {
        label: np.full((len(t), len(SITES)), np.nan)
        for label in ("annual15", "control")
    }
    report = {
        "names": law["names"][modes].tolist(),
        "separation": law["separation"],
        "stations": {},
    }
    assert len(report["names"]) == 56
    fixed = source(t)
    for j, s in enumerate(SITES):
        y = train[:, j]
        valid = np.isfinite(y)
        item = {"measurements": int(valid.sum())}
        report["stations"][s] = item
        if valid.mean() < 0.85:
            item["withheld"] = "insufficient annual observations"
            continue
        lat = stations[s]["station"]["lat"]
        design = harmonic(t, law, lat)[:, modes]
        try:
            (mean, amp), condition = fit_variant(design[:cut], valid, y)
        except ValueError as e:
            item["withheld"] = str(e)
            continue
        response = mean + (design * amp[None, :]).real.sum(axis=1)
        previous = np.linalg.lstsq(fixed[:cut][valid], y[valid], rcond=None)[0]
        result["control"][:, j] = response
        result["annual15"][:, j] = fixed @ previous
        item["condition"] = float(condition)
    return result, report


def heights(forecast, mean, last):
    # Forecast pressure at valid hours 1..336 after the simulated launch.
    assert len(forecast) == 336 and np.isfinite(forecast).all()
    equilibrium = -(forecast - mean) / (RHO * GRAVITY)
    response = -(memory(forecast, last, 24) - mean) / (RHO * GRAVITY)
    return {
        "instant": equilibrium,
        "slow": response,
        "weighted": response * DECAY,
        "linear": response * (1 - LEAD / 336),
    }


def weather(earlier, future):
    assert earlier.shape == (72, len(BAR))
    assert future.shape == (len(LEADS), len(BAR))
    outcome = {}
    for idx, site in enumerate(BAR):
        if not np.isfinite(future[:, idx]).all():
            continue
        p = np.interp(np.arange(346), LEADS, future[:, idx])
        # 00-08 UTC are predicted by the single 00 UTC weather cycle.
        regional = heights(p[10:], p[:9].mean(), p[8])["weighted"]
        p0 = earlier[:, idx]
        seen = p0[np.isfinite(p0)]
        arm = {"regional": regional}
        if len(seen) >= 58:
            arm.update(heights(p[10:], seen.mean(), seen[-1]))
        outcome[site] = arm
    return outcome


def predict(t, history, issue, delay, curves, earlier, future):
    # Only the historical observation vector through issue minus delay is passed.
    assert history.shape == (DURATION, len(SITES))
    assert t[-1] == issue - H * delay and np.all(np.diff(t) == H)
    assert all(z.shape == (72 + HORIZON, len(SITES)) for z in curves.values())
    ready = eligible(history)
    terms = weather(earlier, future)
    result = {k: np.full((HORIZON, len(SITES)), np.nan) for k in (*REF, *ATM)}
    last = [None] * len(SITES)
    for j, s in enumerate(SITES):
        if not ready[j]:
            continue
        y = history[:, j]
        valid = np.flatnonzero(np.isfinite(y))
        last[j] = int((issue - t[valid[-1]]) // H)
        result["hold"][:, j] = y[valid[-1]]
        result["published"][:, j] = curves["published"][72:, j]
        for k, curve in curves.items():
            delta = y[-72:] - curve[:72, j]
            if np.isfinite(delta).sum() >= 58:
                name = "published_recent" if k == "published" else k
                result[name][:, j] = curve[72:, j] + np.nanmean(delta)
        source_site = BAR[0] if s in LEVELS else s
        proposal = terms.get(source_site, {})
        tide = result["control"][:, j]
        for k, v in proposal.items():
            result[k][:, j] = tide + v
        if "weighted" in proposal:
            result["published_weighted"][:, j] = (
                result["published_recent"][:, j] + proposal["weighted"]
            )
        if "weighted" in terms.get(BAR[0], {}):
            result["common"][:, j] = tide + terms[BAR[0]]["weighted"]
    return result, {"ready": ready.tolist(), "latest_age_hours": last}


def issue_rows(data, curves, delay):
    assert delay in (1, 2, 5)
    batch = []
    audit = {}
    t = data["t"]
    for i, now in enumerate(data["origin"]):
        j = np.searchsorted(t, now)
        end = j - delay + 1
        start = end - DURATION
        past = t[start:end]
        target = j + LEAD
        assert np.array_equal(t[target], now + H * LEAD)
        index = np.r_[end - 72 : end, target]
        bases = {k: v[index] for k, v in curves.items()}
        met = data["prior"][i]
        p = met[5 - delay : 5 - delay + 72]
        result, record = predict(
            past, data["obs"][start:end], now, delay, bases, p, data["press"][i]
        )
        audit[DAYS[i]] = record
        batch.append(result)
    packed = {k: np.stack([r[k] for r in batch]) for k in batch[0]}
    np.testing.assert_allclose(packed["common"][:, :, :7], packed["weighted"][:, :, :7])
    return packed, audit


def create(data):
    cut = np.searchsorted(data["t"], TRAIN_END)
    stations = json.loads(Path("support.json").read_bytes())["stations"]
    curves, report = astronomy(data["t"], data["obs"][:cut], stations)
    curves["published"] = data["published"]
    return curves, report


def produce():
    data = dict(np.load(ST / "inputs.npz"))
    curves, report = create(data)
    for delay in (1, 2, 5):
        forecasts, checks = issue_rows(data, curves, delay)
        report[str(delay)] = checks
        np.savez_compressed(ST / f"forecast-{delay}.npz", **forecasts)
    dump("fit", report)


def test_sign_clock():
    shift = heights(np.full(336, 101225.0), 101325.0, 101325.0)
    assert 0.0098 < shift["instant"][0] < 0.0101
    np.testing.assert_allclose(
        shift["slow"][0], shift["instant"][0] * (1 - np.exp(-1 / 24))
    )
    np.testing.assert_allclose(shift["weighted"][167], shift["slow"][167] / np.e)
    assert shift["linear"][-1] == 0
    const = heights(np.full(336, 101325.0), 101325.0, 101325.0)
    for v in const.values():
        np.testing.assert_allclose(v, 0, atol=1e-11)


def test_meter_delay():
    raw = np.tile(np.arange(76)[:, None], (1, len(BAR))) + 101325.0
    grid = np.full((len(LEADS), len(BAR)), 101325.0)
    old = weather(raw[:72], grid)
    raw[-4:] += 500.0
    trial = weather(raw[:72], grid)
    recent = weather(raw[-72:], grid)
    for site in BAR:
        np.testing.assert_array_equal(old[site]["weighted"], trial[site]["weighted"])
        assert not np.allclose(trial[site]["weighted"], recent[site]["weighted"])


def test_station_mask():
    origin = 100_000_000
    t = origin + H * np.arange(-DURATION, 0)
    hist = np.ones((DURATION, len(SITES)))
    hist[-15:, 1] = np.nan
    elapsed = np.arange(-72, 337)
    clock = np.delete(elapsed, 72)
    basis = np.tile(np.cos(clock[:, None] / 12), (1, len(SITES)))
    fields = {k: basis.copy() for k in ("control", "published", "annual15")}
    p = np.full((len(LEADS), len(BAR)), 101325.0)
    before = np.full((72, len(BAR)), 101325.0)
    a, r = predict(t, hist, origin, 1, fields, before, p)
    assert not r["ready"][1] and np.isnan(a["control"][:, 1]).all()
    np.testing.assert_allclose(a["control"][:, 0], a["weighted"][:, 0], atol=1e-11)
    fields["published"] += 100
    b, _ = predict(t, hist, origin, 1, fields, before, p)
    np.testing.assert_array_equal(a["weighted"], b["weighted"])


if __name__ == "__main__":
    produce()
