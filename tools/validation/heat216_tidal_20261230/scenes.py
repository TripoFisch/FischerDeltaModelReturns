"""Reconstruct local point components without verification measurements."""

from dataclasses import dataclass

import numpy as np
from dailyrange import fast_terms, fit
from fdmr_plugins.river_routing.heat import RHO_CP
from point_shadow import attenuation
from targets import BASE, LAYOUT, U, campaign, each, prior
from tidalreach import metrics


@dataclass(frozen=True)
class Frame:
    t: np.ndarray
    observed_clock: np.ndarray
    observed: np.ndarray
    issue: int
    last: int
    anchor: float
    thermal: np.ndarray
    energy: np.ndarray
    wind_loss: np.ndarray
    sun: np.ndarray
    hydraulic: np.ndarray
    stage_volume: np.ndarray
    area: np.ndarray
    length: float
    daily: np.ndarray
    lunar: np.ndarray
    trend: np.ndarray
    response: np.ndarray
    damping: np.ndarray
    steps: np.ndarray

    @property
    def fast(self):
        return self.daily + self.lunar

    @property
    def local(self):
        return self.anchor + self.fast

    @property
    def base(self):
        return self.thermal + self.damping * (self.local + self.trend - self.thermal)

    @property
    def physical(self):
        return self.thermal + self.damping * (self.local - self.thermal)


def transport(rate, doses):
    if len(doses) != len(rate) - 1 or not np.all((rate > 0) & (rate <= 1)):
        raise ValueError(
            "Expected positive bounded retention and one dose per increment"
        )
    result = np.zeros(len(rate))
    for i, v in enumerate(doses, 1):
        result[i] = rate[i] * result[i - 1] + v
    return result


def compose(db, name, params, style="channel"):
    _, x, _, source, clock, t = params
    issue = clock.issue
    section = LAYOUT[name]["channel"]
    other = [v for k, (_, v) in source.items() if k != section]
    assert len(other) >= 3
    increments = np.median(other, axis=0)
    j = list(LAYOUT).index(name)
    n = len(t)
    history, z, last, anchor, _ = prior(db, tuple(name.split(":")), issue)
    assert last <= issue
    harmonic, _, _ = fit((history - issue) / 3600, z)
    fast = fast_terms((t - issue) / 3600, (last - issue) / 3600, harmonic, None)
    ch = x[style][:n, j]
    loss = x[style + "_loss"][:n, j]
    energy = x[style + "_flux"][:n, j]
    volume = x["volume"][: n + 672, j].astype(float)
    surface = x["area"][: n + 672, j].astype(float)
    cost = 900 * loss / (RHO_CP * (volume[672:] / surface[672:]))
    rate = np.exp(-cost)
    trend = transport(rate, increments)
    cumulative = cost * attenuation(energy, True)
    damping = np.exp(-(np.cumsum(cumulative) - cumulative[0]))
    return Frame(
        t,
        history,
        z,
        issue,
        last,
        anchor,
        ch,
        energy,
        loss,
        x["sun"][: n + 672],
        x["flow"][: n + 672, j],
        volume,
        surface,
        float(x["length"][j]),
        fast["diurnal"],
        fast["lunar"],
        trend,
        rate,
        damping,
        increments,
    )


def compact(y, lead, values):
    samples = metrics(y, lead, values)
    main = samples["all"]
    return {
        "band": {k: [r["n"], *r["rmse"]] if r else None for k, r in samples.items()},
        "mae": main["mae"],
        "bias": main["bias"],
    }


def review(study, modes, calc):
    methods = (*BASE, *modes)
    rec = {"archive": campaign.ARCHIVE, "methods": methods, "issues": {}}
    for day, params, db, source in each():
        forecasts = {}
        for name, (controls, _, index, y, lead) in source.items():
            frame = compose(db, name, params)
            np.testing.assert_allclose(
                frame.base, controls["rolling"], atol=1e-10, rtol=0
            )
            changed, evidence = calc(frame, name, params, db)
            assert tuple(changed) == tuple(modes)
            complete = controls | changed
            assert tuple(complete) == methods
            data = np.array([complete[k] for k in methods])
            assert np.isfinite(data).all() and data.min() >= -2 and data.max() <= 45
            score = compact(y, lead, data[:, index])
            forecasts[name] = {"scores": score, "details": evidence}
        rec["issues"][day] = {
            "issue": params[0]["issue"],
            "receipt": params[0]["extended"],
            "sites": forecasts,
        }
    campaign.save(U / (study + ".json"), rec)
