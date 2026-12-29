"""Development alternatives for explicit bench obstacles and selective coupling."""

from dataclasses import asdict, dataclass, replace

import numpy as np
from scipy.optimize import least_squares

from flume_geometry import shape
from flume_measurements import CHALLENGE, MYERS, PRIMARY, ROUGH, TRAIN, G, measures
from flume_physics import coupled, speed
from flume_scores import current, errors, partition, score_card, short, summary
from flume_sources import read, save


@dataclass(frozen=True)
class Surface:
    main: float
    multiplier: float
    obstacle_per_m: float
    drag_smooth: float
    drag_rough: float
    variation: str


def velocities(wet, rough, slope, p):
    n = np.array([p.main, p.main * (p.multiplier if rough else 1.0)])
    base = speed(wet.area, wet.perimeter, n, slope)
    if rough and p.obstacle_per_m > 0:
        # Geometric obstacle drag F/rho/length = beta * A * U^2.
        # At equilibrium F is supplied by the same finite driving force.
        w = base[..., 1]
        base[..., 1] = w / np.sqrt(1.0 + p.obstacle_per_m * w * w / (G * slope))
    k = p.drag_rough if rough else p.drag_smooth
    if p.variation == "area":
        k = k * wet.area[..., 1] / np.maximum(1.0e-20, wet.area.sum(-1))
    if p.variation == "contrast":
        k = k * abs(base[..., 1] - base[..., 0]) / np.maximum(1.0e-20, base.max(-1))
    return base, k, coupled(base, wet, k, slope)


def rating(sec, wet, p):
    _, _, v = velocities(wet, sec.name in ROUGH, sec.slope, p)
    return (v * wet.area).sum(-1)


def solve(cal, style, rule, fixed=None):
    rough = any(s.name in ROUGH for s, z in cal)
    variable = {"n": (0.01, 0.004, 0.035)}
    if rough:
        if style == "pressure":
            variable["beta"] = (0.2, 0.0, 30.0)
        else:
            variable["factor"] = (2.0, 1.0, 10.0)
    if fixed is None:
        if rule != "divided":
            variable["k"] = (0.01, 0.0, 0.25)
        if rule == "separate":
            variable["extra"] = (0.01, 0.0, 0.25)

    def params(x):
        v = dict(zip(variable, x, strict=True))
        ks = v.get("k", 0.0) if rule != "rough" else 0.0
        kr = v.get("extra", v.get("k", 0.0))
        if fixed:
            ks, kr = fixed.drag_smooth, fixed.drag_rough
        return Surface(v["n"], v.get("factor", 1.0), v.get("beta", 0.0), ks, kr, rule)

    data = [(s, s.wet(z[:, 0]), z[:, 1]) for s, z in cal]

    def loss(x):
        p = params(x)
        return np.concatenate([np.log(rating(s, w, p) / q) for s, w, q in data])

    start, lo, hi = np.array(list(variable.values())).T
    result = least_squares(
        loss, start, bounds=(lo, hi), loss="soft_l1", f_scale=0.03, max_nfev=250
    )
    assert result.success
    return params(result.x)


def assess(sec, z, p):
    h, q, _ = z.T
    wet = sec.wet(h)
    u, k, v = velocities(wet, sec.name in ROUGH, sec.slope, p)
    # The fitted pressure coefficient is embedded in the free balance.
    driving = G * sec.slope * wet.area
    gain = driving * (1 - np.divide(v, u, out=np.ones_like(v), where=u > 0) ** 2)
    dv = v[:, 0] - v[:, 1]
    drag = k * wet.interface * dv * abs(dv)
    gap = np.column_stack([gain[:, 0] - drag, gain[:, 1] + drag])
    assert np.max(np.abs(gap)) < 1.0e-10

    def forward(d):
        return rating(sec, sec.wet(d), p)

    pred = sec.invert(q, forward)
    a, w = sec.wet(pred).totals()
    out = errors(sec, z, pred, a, w)
    out["flow_pct"] = 100 * (forward(h) / q - 1.0)
    out["inversion_m3_s"] = forward(pred) - q
    out["balance_m3_s2"] = np.max(abs(gap), axis=1)
    return out


def suite(split):
    local = split in ("high", "interior")
    if local:
        sites = PRIMARY
        training = {}
        target = {}
        for name in sites:
            z = measures(name)
            fit, test = partition(z, split)
            assert fit.sum() >= 8 and test.sum() > 0
            training[name] = z[fit]
            target[name] = z[test]
    else:
        sites = {"transfer": CHALLENGE, "myers": MYERS, "diagnostics": ("A7B", "A5")}[
            split
        ]
        training = {name: measures(name) for name in TRAIN}
        target = {name: measures(name) for name in sites}
    cal = [(shape(name), z) for name, z in training.items()]
    fits = {}
    panels = {name: {} for name in sites}
    if local:
        for name in sites:
            sec = shape(name)
            stock, _ = current(sec, training[name])
            panels[name]["sturgeon"] = score_card(stock, sec, target[name])
    for style in ("manning", "pressure"):
        for rule in ("divided", "shared", "rough", "separate", "area", "contrast"):
            name = style + "_" + rule
            p = solve(cal, style, rule)
            fits[name] = {"global": asdict(p), "local": {}}
            for site in sites:
                sec = shape(site)
                if local:
                    use = solve([(sec, training[site])], style, rule, p)
                    fits[name]["local"][site] = asdict(use)
                elif site in MYERS:
                    use = replace(p, main=0.01)
                else:
                    use = p
                panels[site][name] = assess(sec, target[site], use)
    report = summary(panels)
    benchmark = read(split)["scores"]
    for site in sites:
        for a, b in [("manning_divided", "divided"), ("manning_shared", "exchange")]:
            for col in ("level_mm", "area_pct", "mean_speed_pct"):
                np.testing.assert_allclose(
                    report[site][a][col]["rmse"],
                    benchmark[site][b][col]["rmse"],
                    atol=1.0e-4,
                    rtol=1.0e-5,
                )
    print(split, short(report))
    save("surface-" + split, {"fits": fits, "scores": report})


if __name__ == "__main__":
    for split in ("high", "interior", "transfer", "myers", "diagnostics"):
        suite(split)
