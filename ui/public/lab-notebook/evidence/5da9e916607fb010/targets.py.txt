"""Frozen forecast and verification clocks for direct thermometers."""

import os
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import campaign
import numpy as np
from clockgrid import donor_inputs
from dailyrange import fast_terms, fit
from fdmr_plugins.river_routing.heat import RHO_CP
from networklag import SITES, latest, setup, transferred
from newwater import screened
from point_shadow import Clock, Source, estimate
from records import PRIOR, load
from replay_sites import EARLY, FRESH, LAYOUT, SOURCE, WEATHER

U = Path(os.environ["U"])
PREVIOUS = load(PRIOR / "coolwindow.json")
DAILY = load(PRIOR / "cooldonors.json")
LATER = tuple(f"cdec:{s}" for s, v in EARLY.items() if v["eligible"])
OLD = tuple(f"cdec:{s}" for s in SITES)
ROLES = ("earlier", "additional", "new")
BASE = ("channel", "hold", "damped", "daily", "rolling")


def restore(day):
    folder = U / "extended"
    file = folder / (day + "-targets.npz")
    info = load(folder / (day + "-receipt.json"))
    assert info["extended"] == campaign.digest(file)
    with np.load(file, allow_pickle=False) as f:
        assembled = {k: f[k] for k in f.files}
    weather = WEATHER[day]
    n = int(weather["common_s"] // 900)
    times = assembled["times"][:n]
    assert times[0] == info["issue"] + 900 and len(times) == n
    assert tuple(assembled["names"]) == tuple(LAYOUT)
    with patch.object(campaign, "LOCAL", Path(os.environ["WX"])):
        proof, x, data = setup(day)
    assert proof["issue"] == info["issue"] and proof["water"] == info["water"]
    np.testing.assert_array_equal(x["history"], assembled["history"])
    np.testing.assert_array_equal(x["times"], times)
    for j, name in enumerate(LAYOUT):
        if name in FRESH:
            continue
        index = campaign.TARGETS.index(name.split(":")[1])
        np.testing.assert_array_equal(
            assembled["channel"][:n, j], x["temperature"][:, index]
        )
        np.testing.assert_array_equal(
            assembled["channel_loss"][:n, j], x["derivative"][:, index]
        )
        np.testing.assert_allclose(
            assembled["volume"][672 : 672 + n, j] / assembled["area"][672 : 672 + n, j],
            x["depth"][:, index],
            atol=1e-6,
            rtol=1e-6,
        )
    donors, inc = donor_inputs(x, data, 0)
    present = {}
    for site in SITES:
        code = EARLY[site]["channel"]
        if code in donors:
            stamp, _ = latest(
                x["history"],
                x["observed"][:, campaign.TARGETS.index(site)],
                proof["issue"],
            )
            present[code] = (Source(stamp), inc[code]["tendency"])
    issue = info["issue"]
    clock = Clock(
        issue,
        issue,
        info["cycle"],
        issue - weather["margin_s"],
        issue + weather["common_s"],
    )
    clock.check(times)
    return info, assembled, donors, present, clock, times


def prior(db, key, issue):
    history = issue + 900 * np.arange(-671, 1)
    rows, diagnostic = screened(db, key, int(history[0]), issue)
    stamp, anchor = latest(
        history, np.array([rows.get(i, (np.nan, None))[0] for i in history]), issue
    )
    values = np.array([rows.get(i, (np.nan, None))[0] for i in history])
    return history, values, stamp, anchor, diagnostic


def predict(db, name, params, sampling="channel"):
    _, assets, donors, series, clock, times = params
    issue = clock.issue
    key = tuple(name.split(":"))
    hist, z, last, anchor, diagnostic = prior(db, key, issue)
    if last is None:
        return None
    fitted = fit((hist - issue) / 3600, z)
    if fitted is None:
        return None
    b, bins, cond = fitted
    harmonics = fast_terms((times - issue) / 3600, (last - issue) / 3600, b, None)
    section = LAYOUT[name]["channel"]
    j = list(LAYOUT).index(name)
    n = len(times)
    flux = assets[sampling + "_flux"][:n, j]
    coef = assets[sampling + "_loss"][:n, j]
    wet = assets["volume"][672 : 672 + n, j].astype(float)
    depth = wet / assets["area"][672 : 672 + n, j].astype(float)
    water = assets[sampling][:n, j]
    f = campaign.survival(coef, depth)
    peers = [donors[k] for k in sorted(donors) if k != section]
    _, regular = transferred(water, anchor, f, peers)
    pred = {"channel": water, "hold": np.full_like(water, anchor), "damped": regular}
    for name2 in ("daily", "rolling"):
        y, proof = estimate(
            clock,
            times,
            section,
            anchor,
            Source(last),
            series,
            water,
            harmonics["combined"],
            flux,
            depth,
            coef,
            RHO_CP,
            rolling=name2 == "rolling",
        )
        assert not proof["issued"] and not proof["fallback"]
        pred[name2] = y
    detail = {
        "channel": section,
        "last": last,
        "hours": bins,
        "condition": cond,
        "donors": len(peers),
        "n": diagnostic["valid"],
    }
    return pred, detail


def scored(db, name, clock, times):
    start = int(times[0])
    assert start == clock.issue + 900 and times[-1] == clock.support_end
    rows, rec = screened(db, tuple(name.split(":")), start, int(times[-1]))
    at = np.flatnonzero(np.isin(times, list(rows)))
    if len(at) < 168 or len(set(times[at] // 86400)) < 7:
        return None
    y = np.array([rows[int(t)][0] for t in times[at]])
    assert len(y) == rec["valid"]
    return at, y


def sample(db, name, d, params):
    clock, times = params[-2:]
    candidate = predict(db, name, params)
    obs = scored(db, name, clock, times)
    if not candidate or obs is None:
        if name in FRESH:
            assert not SOURCE[name]["starts"][d]["usable"]
        else:
            assert name.split(":")[1] not in PREVIOUS["issues"][d]["scores"]
        return None
    predictions, details = candidate
    idx, y = obs
    previous = {"daily": DAILY, "rolling": PREVIOUS}
    lead = times[idx] - clock.issue
    if name in FRESH:
        prior = SOURCE[name]["starts"][d]
        assert prior["usable"] and len(y) == prior["later"]["valid"]
        assert prior["age"] == clock.issue - details["last"]
    else:
        site = name.split(":")[1]
        for m, reference in previous.items():
            old = reference["issues"][d]["scores"][site]["all"]
            values = dict(zip(reference["methods"], old[1:], strict=True))
            assert old[0] == len(y)
            for k in ("channel", "hold", "damped", m):
                expected = values[k if k != m else "daily0"]
                observed = np.sqrt(np.mean((predictions[k][idx] - y) ** 2))
                assert abs(expected - observed) < 1e-8, (name, d, k, expected, observed)
    return predictions, details, idx, y, lead


def matching(db, d, params):
    result = {}
    # Re-verify every prior control and denominator before new evaluation.
    for name in OLD + LATER + tuple(FRESH):
        normal = sample(db, name, d, params)
        if normal is not None:
            result[name] = normal
    return result


def each():
    assert campaign.digest(campaign.SOURCE) == campaign.ARCHIVE
    with closing(campaign.connect(campaign.SOURCE)) as db:
        for d in WEATHER:
            params = restore(d)
            yield d, params, db, matching(db, d, params)
