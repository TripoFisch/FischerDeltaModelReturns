"""Bench-only joins of the measured response to physical extrapolation."""

import numpy as np

from flume_geometry import shape
from flume_measurements import PRIMARY, measures
from flume_physics import Params, predict
from flume_scores import current, errors, partition, score_card, short, summary
from flume_sources import read, save


def joins(stock, sec, p, q, q0):
    # Include a copy of the anchor in this call, so the two corrections
    # only depend on the last flow with a measurement and fitting data.
    f = np.r_[q0, q]
    relative = f / q0 - 1
    _, a, w, _ = predict(sec, f, p, "exchange")
    simulation = np.stack([a, w])
    empirical = np.stack([stock.area(f), stock.width(f)])
    answers = {"step": simulation}
    for scale in (0.1, 0.25, 0.5):
        residual = np.exp(-np.maximum(relative, 0.0) / scale)
        diff = empirical - simulation
        answers[f"anchor_{scale}"] = simulation + diff[:, 0, None] * residual
        answers[f"blend_{scale}"] = simulation + diff * residual
    return {
        model: np.where(f[1:] <= q0, empirical[:, 1:], arr[:, 1:])
        for model, arr in answers.items()
    }


def continuity(stock, sec, p, q0, q1):
    # Use relative discharges independent of the test residuals.
    z1 = max(1.01, q1 / q0)
    q = q0 * np.r_[1 - 1.0e-7, 1.0, 1 + 1.0e-7, np.linspace(1.0001, z1, 513)]
    data = joins(stock, sec, p, q, q0)
    output = {}
    for key, (a, w) in data.items():
        u = q / a
        assert np.all(np.isfinite(a + w + u)) and np.min(a) > 0 and np.min(w) > 0
        expected = sec.wet(sec.level(a)).totals()[1]
        jump = 100 * (a[2] / a[1] - 1)
        wjump = 100 * (w[2] / w[1] - 1)
        output[key] = {
            "area_step_pct": jump,
            "width_step_pct": wjump,
            "area_falls": int((np.diff(a) < -1.0e-10).sum()),
            "width_falls": int((np.diff(w) < -1.0e-10).sum()),
            "speed_falls": int((np.diff(u) < -1.0e-10).sum()),
            "area_log_slope_below": (1 - a[0] / a[1]) * 1.0e7,
            "area_log_slope_above": jump * 1.0e5,
            "max_width_mismatch_pct": np.max(100 * abs(w / expected - 1)),
        }
        if key != "step":
            assert abs(jump) < 0.0001 and abs(wjump) < 0.0001
    return output


def assess(kind):
    base = read(kind)
    panels = {}
    checks = {}
    for label in PRIMARY:
        if label not in base["fits"]:
            continue
        z = measures(label)
        train, hold = partition(z, kind)
        section = shape(label)
        stock, _ = current(section, z[train])
        p = Params(**base["fits"][label]["fitted"]["exchange"])
        ctrl = score_card(stock, section, z[hold])
        q0 = z[train, 1].max()
        q = z[hold, 1]
        scores = {"sturgeon": ctrl}
        for key, (a, w) in joins(stock, section, p, q, q0).items():
            v = errors(section, z[hold], section.level(a), a, w)
            for col in ctrl:
                ix = q <= q0
                np.testing.assert_allclose(
                    ctrl[col][ix], v[col][ix], atol=1.0e-10, rtol=0
                )
            scores[key] = v
        panels[label] = scores
        checks[label] = {
            "held_above": int(sum(q > q0)),
            "held_within": int(sum(q <= q0)),
            "boundary": continuity(stock, section, p, q0, q.max()),
        }
    report = summary(panels)
    print(kind, short(report))
    save("join-" + kind, {"checks": checks, "scores": report})


if __name__ == "__main__":
    for kind in ("high", "interior"):
        assess(kind)
