"""Surveyed waterline joins for overbank extrapolation only."""

import numpy as np

from flume_bench import bench
from flume_geometry import shape
from flume_join import joins
from flume_measurements import BED, LOW, PRIMARY, measures
from flume_physics import Params, predict
from flume_scores import current, errors, partition, score_card, short, summary
from flume_sources import read, save


def line(stock, sec, p, q, q0, s, steps):
    q = np.asarray(q)
    f = np.maximum(q, q0)
    x = f / q0 - 1
    nodes, weights = np.polynomial.legendre.leggauss(steps)
    t = x[..., None] * (nodes + 1.0) * 0.5
    # Geometry anchor. Hold stage at its area-equivalent fitted value at q0.
    z0 = sec.level(stock.area(q0))
    w0 = sec.wet(z0).totals()[1]
    werr = stock.width(q0) - w0
    allx = np.column_stack([np.zeros_like(x), x, t])
    slope = s[..., None] if np.ndim(s) > 0 else s
    ph, _, _, gap = predict(sec, q0 * (1 + allx), p, "exchange", slope)
    assert np.max(abs(gap)) < 1.0e-8
    corrected = ph + np.exp(-allx / 0.25) * (z0 - ph[:, 0, None])
    h = corrected[:, 1]
    a, w = sec.wet(h).totals()
    results = {"survey": (a, w)}
    for duration in (0.1, 0.25, 0.5):
        # Integration by parts of delta_width*dh between the two sections.
        # This also works as x tends to zero, without a derivative of h.
        dw = werr * np.exp(-x / duration)
        area = dw * (h - z0) + werr * x / (2 * duration) * (
            ((corrected[:, 2:] - z0) * np.exp(-t / duration)) @ weights
        )
        results[f"integral_{duration}"] = (a + area, w + dw)

    def original(left, first):
        return np.where(q <= q0, left(q), first)

    return {
        name: (original(stock.area, area), original(stock.width, width))
        for name, (area, width) in results.items()
    }


def rowset(kind="high", slope=BED, offset=0.0, meter=1.0, alt=False, simple=False):
    if simple:
        base = bench(kind, slope, offset, meter, alt)
    else:
        base = read(kind)
    panels = {}
    checks = {}
    for key in PRIMARY:
        if key not in base["fits"]:
            continue
        z = measures(key).copy()
        train, hold = partition(z, kind)
        z[:, 0] += offset
        z[:, 1] *= meter
        sec = shape(key, alt)
        stock, _ = current(sec, z[train])
        p = Params(**base["fits"][key]["fitted"]["exchange"])
        ctrl = score_card(stock, sec, z[hold])
        q0 = z[train, 1].max()
        q = z[hold, 1]
        scores = {"sturgeon": ctrl}
        actual = z[hold, 2] if slope == "recorded" else slope
        choices = line(stock, sec, p, q, q0, actual, 16)
        if not simple:
            choices["anchor_0.25"] = joins(stock, sec, p, q, q0)["anchor_0.25"]
            coarse = line(stock, sec, p, q, q0, actual, 8)
            trial = (
                q0
                * np.r_[
                    1.0 - 1.0e-7,
                    1.0,
                    1.0 + 1.0e-7,
                    np.linspace(1.0001, max(1.01, q.max() / q0), 201),
                ]
            )
            samples = line(stock, sec, p, trial, q0, actual, 16)
            report = {}
            for name, (area, width) in samples.items():
                jump = (width[2] / width[1] - 1) * 100
                if name != "survey":
                    assert abs(jump) < 0.0001
                err = np.max(abs(coarse[name][0] - choices[name][0]))
                surveyed = sec.wet(sec.level(area)).totals()[1]
                report[name] = {
                    "area_falls": int((np.diff(area) < -1.0e-10).sum()),
                    "width_falls": int((np.diff(width) < -1.0e-10).sum()),
                    "width_step_pct": jump,
                    "max_width_mismatch_pct": np.max(100 * abs(width / surveyed - 1)),
                    "quadrature_delta_m2": err,
                }
            checks[key] = report
        for name, (a, w) in choices.items():
            v = errors(sec, z[hold], sec.level(a), a, w)
            for col in ctrl:
                ix = q <= q0
                np.testing.assert_allclose(
                    ctrl[col][ix], v[col][ix], atol=1.0e-10, rtol=0
                )
            scores[name] = v
        panels[key] = scores
    report = summary(panels)
    return {"scores": report, "checks": checks}


def main():
    for k in ("high", "interior"):
        t = rowset(k)
        print(k, short(t["scores"]))
        save("waterline-" + k, t)
    variants = {
        "other_slope": {"slope": LOW},
        "recorded_gradient": {"slope": "recorded"},
        "grouped": {"kind": "grouped"},
        "other_wall": {"alt": True},
    }
    for stage in (-1.0, -0.5, 0.5, 1.0):
        variants[f"shift_mm_{stage}"] = {"offset": stage / 1000}
    for flow in (-3, -1, 1, 3):
        variants[f"flow_pct_{flow}"] = {"meter": 1 + flow / 100}
    out = {}
    for case, params in variants.items():
        t = rowset(simple=True, **params)
        out[case] = {
            name: {
                k: {
                    c: v[c]["rmse"]
                    for c in ("level_mm", "width_pct", "area_pct", "mean_speed_pct")
                }
                for k, v in rules.items()
            }
            for name, rules in t["scores"].items()
        }
    save("waterline-stress", out)


if __name__ == "__main__":
    main()
