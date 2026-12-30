"""Response of a thermometer correction to rapid transitions in a bulk water forecast."""

import numpy as np
from changepeaks import transitions
from changesupply import BANDS, readings, run
from terms import prepare
from tidalreach import metrics


def integral(y, n):
    cumulative = np.cumsum(np.r_[0.0, y])
    return cumulative[1:] - cumulative[np.maximum(0, np.arange(1, len(y) + 1) - n)]


def alternatives(estimated, reach):
    water = np.asarray(reach.water_c, float)
    delta = estimated - water
    n = len(water)
    # Decay the discrepancy over a day. Keep the very first point unchanged.
    smooth = delta.copy()
    loss = -np.expm1(-1 / 96)
    for i in range(1, n):
        smooth[i] = smooth[i - 1] + loss * (delta[i] - smooth[i - 1])
    # A heat tendency of one sign contributes a larger share than opposing
    # heating and cooling. Build up from no weight over the first day.
    dw = (
        np.asarray(reach.net_w_m2)
        * 900
        * reach.area_m2[-n:]
        / (4_186_000 * reach.volume_m3[-n:])
    )
    total = integral(abs(dw), 96)
    signed = integral(dw, 96)
    component = np.divide(abs(signed), total, out=np.zeros(n), where=total > 0)
    assert np.all(component >= 0) and max(component) < 1 + 1e-8
    w = np.minimum(component, 1) * np.minimum(1, np.arange(n) / 96)
    # Approximate lunar-day smoothing with 100 quarter-hour samples.
    slower = integral(delta, 100) / np.minimum(100, np.arange(1, n + 1))
    out = np.vstack([water + smooth, estimated - w * delta, water + slower])
    assert np.isfinite(out).all() and out.min() >= -2 and out.max() <= 45
    np.testing.assert_allclose(out[:, 0], estimated[0], atol=1e-10, rtol=0)
    return out


class Waves:
    name = "changewaves"
    omissions = False

    def site(self, sets, baseline, idx, y, lead):
        p, _ = readings(sets, "all")
        anchor = prepare(*sets[:3], allow_unverified_archive=True).original.anchor
        water = sets[-1].reach.water_c
        updated = alternatives(p[-1], sets[-1].reach)
        trajectories = np.vstack([np.full(len(water), anchor), p, water, updated])
        test = metrics(y, lead, trajectories[:, idx])
        row = {k: [test[k]["n"], *test[k]["rmse"]] for k in BANDS}
        return {"scores": row, "event": transitions(y, lead, trajectories[:, idx])}


if __name__ == "__main__":
    run([Waves()])
