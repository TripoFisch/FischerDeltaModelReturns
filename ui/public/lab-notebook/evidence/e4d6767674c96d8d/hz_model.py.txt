"""Apply one reservoir calculation to each launch. No future observation or image input."""

import numpy as np
from of_models import divide, invert, mix, model, route

from hz_budget import CASES, integrate, start


def scenarios(f, site="ORF25", strict=False, substeps=8):
    q = f["TFB20"] + f["ORF20"]
    r = f["TAB272"]
    v = f["TAB15"]
    total = f["checked_total"]
    inlet = f[site]
    return_t = invert(f["FTA"], f["FRA"], q, r)
    share = np.divide(r, r + q, out=np.zeros_like(r), where=(r + q) > 0)
    gap = np.divide(
        (r + q) - total, total, out=np.full_like(q, np.nan), where=total > 0
    )
    good = (
        (v > 0)
        & (r > 0)
        & (q >= 0)
        & (inlet >= 0.5)
        & (inlet <= 35)
        & np.isfinite(v + return_t + inlet)
    )
    quality = (np.abs(gap) <= (0.05 if strict else 0.1)) & (
        share >= (0.5 if strict else 0.2)
    )
    use = good & quality
    b = f["branch"]
    n = len(b)
    hist = {
        "stated_branch": int(good.sum()),
        "admissible": int(use.sum()),
        "share": np.where(np.isfinite(share), share, 0),
        "gap": [float(z) if np.isfinite(z) else None for z in gap],
        "selected": use,
        "checks": {},
    }
    steady = 0.2
    flow0 = np.divide(86400 * r, v, out=np.full_like(q, steady), where=use)
    src = np.where(use, inlet, 16.0)
    sink = np.where(use, return_t, 16.0)
    forecasts = {}
    for mode in ("low", "split"):
        low, ret = divide(f["total"], q[:, None], r[:, None], mode)
        valid = np.isfinite(low + ret + f["riffle"] + b[:, 0]) & (ret >= 0)
        # A missing flux disrupts subsequent reservoir evolution.
        keep = np.logical_and.accumulate(valid, axis=1) & use[:, None]
        qhat = np.divide(
            86400 * ret, v[:, None], out=np.full_like(ret, steady), where=keep
        )
        reference = None
        summary = {}
        for name, config in CASES.items():
            deep, surface, eq = start(src, sink, flow0, config)
            all_t = np.column_stack([deep, surface])
            physical = (
                use
                & (all_t.min(1) >= 0.5)
                & (all_t.max(1) <= 35)
                & (eq >= 0)
                & (eq <= 45)
            )
            support = keep & physical[:, None]
            sky = eq[:, None] + f["air"][:, 1:] - f["air"][:, :1]
            assert np.isfinite(sky).all()
            answer, residual, bound = integrate(
                (deep, surface), qhat, src, sky, config, substeps
            )
            combined = mix(f["riffle"], answer, low, ret)
            ref = b[:, 0]
            support &= (
                (combined >= 0.5) & (combined <= 35) & (answer >= 0.5) & (answer <= 35)
            )
            support = np.logical_and.accumulate(support, axis=1)
            forecasts[mode + "_" + name + "_direct"] = route(
                f, np.where(support, combined - ref, 0.0), "half"
            )
            forecasts[mode + "_" + name + "_blend"] = route(
                f, np.where(support, 0.5 * (combined - ref), 0.0), "half"
            )
            if name == "one":
                reference = combined, support
            else:
                control, flag = reference
                delta = np.where(support & flag, combined - control, 0.0)
                forecasts[mode + "_" + name + "_difference"] = route(f, delta, "half")
            summary[name] = {
                "valid_start": physical,
                "days": support.sum(),
                "final": support[:, -1].sum(),
                "max_conservation_error": residual,
                "max_excursion": bound,
            }
            if mode == "low":
                summary[name]["states"] = [
                    {
                        "south": float(surface[i, -1]),
                        "north": float(surface[i, 0]),
                        "deep": float(deep[i, -1]),
                        "equilibrium": float(eq[i]),
                    }
                    if physical[i]
                    else None
                    for i in range(n)
                ]
        hist["checks"][mode] = summary
    for name, kind in (("previous_hold", "held"), ("previous_adjusted", "depart")):
        delta, _ = model(f, "low", kind)
        forecasts[name] = route(f, delta, "half")
    for x in forecasts.values():
        np.testing.assert_array_equal(np.isfinite(b), np.isfinite(x))
        assert (x[np.isfinite(x)] > 0).all()
    return forecasts, hist
