"""Only fixed-flow responses to weather. Do not fit an exchange coefficient."""

import numpy as np
from hz_model import scenarios
from of_models import invert, route

from bl_thermo import drivers, solve

PRIMARY = "cooling"
CHECK = "overturn_only"


def start_data(f, strict):
    q = f["TFB20"] + f["ORF20"]
    r = f["TAB272"]
    volume = f["TAB15"]
    src = f["ORF25"]
    sink = invert(f["FTA"], f["FRA"], q, r)
    share = np.divide(r, q + r, out=np.zeros_like(q), where=q + r > 0)
    measured = f["checked_total"]
    gap = np.divide(
        abs(q + r - measured), measured, out=np.full_like(q, np.nan), where=measured > 0
    )
    mask = (
        (r > 0)
        & (q >= 0)
        & (volume > 0)
        & (src >= 0.5)
        & (src <= 35)
        & np.isfinite(volume + src + sink)
    )
    mask &= (gap <= (0.05 if strict else 0.1)) & (share >= (0.5 if strict else 0.2))
    rate = np.divide(86400 * r, volume, out=np.zeros_like(q) + 0.2, where=mask)
    passable = np.isfinite(f["total"] + f["riffle"] + f["branch"][:, 0])
    usable = mask[:, None] & np.logical_and.accumulate(passable, axis=1)
    return (np.where(mask, src, 15.0), np.where(mask, sink, 15.0), rate), share, usable


def original(f, n, strict):
    a = f["TFB20"] + f["ORF20"] + f["TAB272"]
    still = np.where(np.isfinite(f["total"]), a[:, None], np.nan)
    options, diag = scenarios(f | {"total": still}, strict=strict, substeps=n)
    old = f["branch"][:, 0]
    new = options["low_two_difference"][:, 0]
    return np.where(np.isfinite(old), new - old, 0.0), diag["admissible"]


def estimate(f, met, strict=False, full=True):
    base, count = original(f, 8, strict)
    final = f["air"][:, -7:].mean(1) - f["air"][:, 0]
    cool = final < 0
    d = {"full": base, PRIMARY: base * cool[:, None]}
    diagnostic = {"active": count, "cool": int(cool.sum()), "issue": f["issue"]}
    if full:
        info, share, allowed = start_data(f, strict)
        forcing = drivers(met)
        audit = {}

        def path(key, group="daily", geometry="coupled", rate=0.0, boost=False, n=4):
            v, good, m = solve(*info, forcing[group], geometry, rate, boost, n)
            chosen = allowed & good
            audit[key] = {
                "n": chosen.sum(),
                "inverted_steps": m["inversions"][chosen].sum(),
                "inverted_days": m["inversions"][chosen].any(-1).sum(),
                "strong_days": m["strong"][chosen].any(-1).sum(),
                "max_heat_residual": m["max_budget"],
                "max_extrema_violation": m["max_over"],
                "dt": m["dt_days"],
            }
            return v, chosen

        def diff(a, b):
            x, first = a
            y, second = b
            return np.where(first & second, share[:, None] * (x - y), 0.0)

        check, _ = original(f, 12, strict)
        matching = diff(path("two", geometry="two"), path("single", geometry="one"))
        np.testing.assert_allclose(matching, check, atol=1e-10, rtol=0)
        diagnostic["reference_maximum"] = abs(matching - check).max()
        d.update(
            warm=base * (~cool)[:, None],
            graded=base * np.clip(-final[:, None] / 3, 0, 1),
            refined=matching * cool[:, None],
        )
        days = np.pad(f["air"], ((0, 0), (1, 0)), mode="edge")
        mean = np.lib.stride_tricks.sliding_window_view(days, 3, axis=1).mean(-1)
        change = mean - f["air"][:, :1]
        d.update(rolling=base * (change < 0), gradual=base * np.clip(-change / 3, 0, 1))
        for g in ("falling", "recovery"):
            d[g] = diff(path(g + "_two", g, "two"), path(g + "_one", g, "one"))
        single = path("daily_bulk", geometry="one")
        stable = path("no_convective")
        full_mix = path("convective", rate=1.0)
        partial = path("partial", rate=0.5)
        conduct = path("enhanced", boost=True)
        d.update(
            stratified=diff(stable, single),
            convective=diff(full_mix, single),
            exchange=diff(conduct, stable),
            overturn_only=diff(full_mix, stable),
            partial_only=diff(partial, stable),
        )
        daily = full_mix
        for g in ("cycle", "reverse", "neutral"):
            off = path(g + "_no_mix", g)
            alt = path(g + "_mixed", g, rate=1.0)
            d[g + "_overturn"] = diff(alt, off)
            if g != "neutral":
                d[g + "_vs_daily"] = diff(alt, daily)
        for g in ("daily", "cycle"):
            active = path(g + "_half_mixed", g, rate=1.0, n=8)
            fixed = path(g + "_half_stable", g, n=8)
            d[g + "_half_step"] = diff(active, fixed)
        diagnostic["methods"] = audit
        diagnostic["event_counts"] = {
            k: {
                "days": (abs(v) > 1e-9).sum(),
                "max": abs(v).max(),
                "sum_absolute": abs(v).sum(),
            }
            for k, v in d.items()
        }
        np.testing.assert_allclose(
            d["warm"] + d[PRIMARY], d["full"], rtol=0, atol=1e-10
        )
    return {k: route(f, v, "half") for k, v in d.items()}, diagnostic
