"""Current replays at the actual PORTS meter clocks, with no external field supplied."""

from __future__ import annotations

import sys

import numpy as np
from fdmr_plugins.fvcom import extend
from utide._time_conversion import _normalize_time
from utide.constituent_selection import ut_cnstitsel

from collect_strait import LEVELS, METERS
from forecast_strait import HOUR, STORE
from orbit import fit_variant, harmonic, select
from score_strait import BANDS
from shore import metadata
from support_strait import CURRENT_FLOOD, civil, dump, timestamp

DRIVERS = {
    "s06010": ("9415102", "9415144"),
    "s08010": ("9414290", "9414863"),
    "s09010": ("9414290", "9414750"),
    "s10010": ("9414290", "9414750"),
}
CANDIDATES = (
    "control",
    "nodal",
    "broad",
    "recent",
    "rate",
    "nonlinear",
    "mixed",
    "hold",
    "zero",
)


def drivers(t, site):
    """Area and derivative proxies on a fixed 2022 reconstructed tide, even in history."""
    fit = np.load("fit-inputs.npz")
    start = fit["t"]
    info = select(start)
    m = info["subsets"]["long"]
    meta = metadata()
    levels = []
    for gauge in DRIVERS[site]:
        j = LEVELS.index(gauge)
        z = fit["obs"][:, j]
        lat = meta[gauge]["lat"]
        (mu, a), _ = fit_variant(harmonic(start, info, lat)[:, m], np.isfinite(z), z)
        # Include adjacent whole hours for a centered derivative at each
        # native minute, including at gaps and at the forecast endpoints.
        clock = np.unique(np.concatenate([t - HOUR, t, t + HOUR])).astype(np.int64)
        predicted = mu + np.real(harmonic(clock, info, lat)[:, m] @ a)
        idx = np.searchsorted(clock, t)
        current = predicted[idx]
        rate = (
            predicted[np.searchsorted(clock, t + HOUR)]
            - predicted[np.searchsorted(clock, t - HOUR)]
        ) / 2
        levels.append((current, rate))
    (west, dw), (east, de) = levels
    return np.column_stack(
        [
            np.ones(len(t)),
            west,
            east,
            dw,
            de,
            (east - west) ** 2,
            (east + west) * (de + dw),
        ]
    )


def calendar(sample):
    a, b = (
        ("2023-09-06", "2023-10-17")
        if sample == "develop"
        else ("2024-05-07", "2024-12-15")
    )
    return np.arange(timestamp(a + " 09:00"), timestamp(b + " 09:00") + 1, 72 * HOUR)


def columns(t, lat):
    span = 35 * 24
    names = extend.resolvable(span, 1)
    direct = extend.design(t, np.zeros(len(t)), names)
    direct = np.delete(direct, 1, axis=1)
    # Dates only set the phase reference. Rayleigh separation stays at 35 days.
    ref = float(_normalize_time(t[:1].astype("datetime64[s]"))[0]) + 17.5
    nr, _ = ut_cnstitsel(ref, 1 / span, "auto", None)
    auto = nr.NR.name[(nr.NR.frq >= 1 / 40) & (nr.NR.frq <= 1 / 2.5)]
    # The 35-day automatic selection breaks ties differently (e.g. MSF, MF).
    # Use its full broad list and preserve the engine's original short list.
    union = sorted(set(auto.tolist()) | {name.upper() for name in names})
    selected, _ = ut_cnstitsel(ref, 1 / span, union, None)
    a = selected.NR
    base = np.isin(a.name, [name.upper() for name in names])
    assert base.sum() == len(names)
    broad = np.isin(a.name, auto)
    z = harmonic(t, {"ref": ref, "frq": a.frq, "lind": a.lind}, lat)

    def basis(mask):
        return np.column_stack([np.ones(len(t)), z[:, mask].real, z[:, mask].imag])

    return direct, basis(base), basis(broad), a.name[broad].tolist()


def load_case(series, site):
    t = series[:, 0].astype(np.int64)
    if not len(t):
        return None
    assert len(np.unique(t // HOUR)) == len(t)
    direct, nodal, broad, terms = columns(t, metadata()[site]["lat"])
    rate = drivers(t, site)
    return {
        "t": t,
        "observed": series[:, 1:3],
        "published": series[:, 3:5],
        "vertical": series[:, 5],
        "direct": direct,
        "nodal": nodal,
        "broad": broad,
        "terms": terms,
        "rate": rate,
    }


def solve(case, now, delay):
    t = case["t"]
    last = now - HOUR * delay
    h = np.flatnonzero(
        (t <= last) & (t > last - 35 * 24 * HOUR) & np.isfinite(case["observed"]).all(1)
    )
    recent = t[h] > last - 72 * HOUR
    if len(h) < 35 * 24 * 0.60 or recent.sum() < 36:
        return None
    target = np.flatnonzero((t > now) & (t <= now + 336 * HOUR))
    if not len(target):
        return None
    assert t[h[-1]] < now
    y = case["observed"][h]
    lead = (t[target] - now) / HOUR
    phase = (t[target] - now - 1) // HOUR
    pred = {
        "hold": np.broadcast_to(y[-1], (len(target), 2)),
        "zero": np.zeros((len(target), 2)),
    }
    condition = {}

    def fit(key, basis, rec=recent):
        c, _, rank, sv = np.linalg.lstsq(basis[h], y, rcond=1e-10)
        condition[key] = float(sv[0] / sv[-1])
        if rank < basis.shape[1] or condition[key] > 1e6:
            raise ValueError("ill-conditioned current design")
        resid = y - basis[h] @ c
        correction = resid[rec].mean(0) if np.any(rec) else np.zeros(2)
        pred[key] = basis[target] @ c + np.exp(-lead[:, None] / 12) * correction

    x, z = case["direct"], case["rate"]
    fit("control", x)
    fit("nodal", case["nodal"])
    fit("broad", case["broad"])
    fit("recent", case["broad"], t[h] > last - 25 * HOUR)
    fit("rate", z[:, :5])
    fit("nonlinear", z)
    residual = z[:, 1:5] - x @ np.linalg.lstsq(x[h], z[h, 1:5], rcond=1e-10)[0]
    fit("mixed", np.column_stack([x, residual]))
    ix = np.full(336, -1, dtype=int)
    ix[phase] = target
    compare = dict(
        observed=case["observed"][target], published=case["published"][target], **pred
    )
    ret = {k: np.full((336, 2), np.nan) for k in compare}
    for key, value in compare.items():
        ret[key][phase] = value
    return (
        ret,
        {
            "history": len(h),
            "recent": int(recent.sum()),
            "last": civil(t[h[-1]]),
            "maximum_condition": max(condition.values()),
        },
        ix,
    )


def score(y, models, site):
    angle = np.deg2rad(CURRENT_FLOOD[site])
    flood = np.array([np.sin(angle), np.cos(angle)])
    out = {}
    for band, (lo, hi) in BANDS.items():
        z = y[:, lo - 1 : hi]
        m = {k: x[:, lo - 1 : hi] for k, x in models.items()}
        mask = np.isfinite(z).all(2)
        for p in m.values():
            mask &= np.isfinite(p).all(2)
        enough = mask.sum(1) >= 0.7 * (hi - lo + 1)
        mask &= enough[:, None]
        n = int(mask.sum())
        summary = {"starts": int(enough.sum()), "pairs": n, "models": {}}
        if n:
            truth = z[mask]
            q = truth @ flood
            active = abs(q) > 0.1
            summary["active"] = int(active.sum())
            for k, p in m.items():
                value = p[mask]
                e = value - truth
                r = np.linalg.norm(e, axis=1)
                opposite = ((value @ flood) * q <= 0)[active]
                summary["models"][k] = {
                    "rmse": float(np.sqrt(np.mean(r * r))),
                    "mae": float(r.mean()),
                    "flood_bias": float((e @ flood).mean()),
                    "wrong_direction": float(opposite.mean())
                    if len(opposite)
                    else None,
                }
        out[band] = summary
    return out


def run(sample):
    src = np.load(sample + "-inputs.npz")
    dates = calendar(sample)
    report = {}
    for loc in [*METERS, *[s + "_b2" for s in METERS[1:]]]:
        site = loc.split("_")[0]
        case = load_case(src[loc], site)
        result = {}
        report[loc] = result
        if case is None:
            continue
        result["broad"] = case["terms"]
        for delay in (1, 5):
            rows = []
            records = []
            requested = []
            chosen = []
            indices = []
            for i, now in enumerate(dates):
                item = solve(case, now, delay)
                if item is not None:
                    p, check, idx = item
                    records.append(dict(issue=civil(now), **check))
                    rows.append(p)
                    chosen.append(now)
                    indices.append(idx)
                    requested.append(i)
            result["starts" + str(delay)] = records
            if not rows:
                continue
            all_x = {k: np.stack([row[k] for row in rows]) for k in rows[0]}
            np.savez_compressed(
                STORE / f"{loc}-{sample}-{delay}.npz",
                **all_x,
                t=np.array(chosen),
                indices=np.array(indices),
            )
            for test in (
                ["main", "spaced", "matched", "vertical"] if delay == 1 else ["delayed"]
            ):
                use = (
                    np.array(requested) % 5 == 0
                    if test == "spaced"
                    else np.ones(len(rows), dtype=bool)
                )
                forecasts = {k: all_x[k][use] for k in CANDIDATES}
                if test in ("matched", "vertical"):
                    forecasts["published"] = all_x["published"][use].copy()
                    if test == "vertical":
                        idx = np.array(indices)[use]
                        forecasts["published"][
                            (idx < 0) | (case["vertical"][idx] < 1)
                        ] = np.nan
                result[test] = score(all_x["observed"][use], forecasts, site)
        counts = result.get("matched", {}).get("whole", {})
        print(
            loc,
            counts.get("starts"),
            counts.get("pairs"),
            [round(r["rmse"], 3) for r in counts.get("models", {}).values()],
        )
    dump(sample + "-vectors", report)


if __name__ == "__main__":
    for s in sys.argv[1:]:
        run(s)
