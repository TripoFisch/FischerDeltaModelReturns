"""Astronomical interpolation in historical replay. Station training never includes targets."""

from __future__ import annotations

import sys

import numpy as np
import utide
from fdmr_plugins.fvcom import extend
from utide._time_conversion import _normalize_time
from utide.constituent_selection import ut_cnstitsel
from utide.harmonics import ut_E

from forecast_strait import HOUR, LEADS, STORE, WEATHER, H, source
from score_strait import run
from shore import metadata
from support_strait import LEVELS, dump


def select(t, two_hour=False):
    dt = _normalize_time(t.astype("datetime64[s]"))
    ref = float(dt.mean())
    nr, _ = ut_cnstitsel(ref, 1 / (24 * np.ptp(dt)), "auto", None)
    common = np.isin(nr.NR.name, [s.upper() for s in extend.SPEEDS])
    assert common.sum() == 15
    high = 72 if two_hour else 144
    broad = (nr.NR.frq * 360 >= 9) & (nr.NR.frq * 360 <= high)
    keep = common | broad
    names = nr.NR.name[keep]
    f = nr.NR.frq[keep]
    sep = float(np.diff(np.sort(f)).min() * 24 * np.ptp(dt))
    assert sep >= 1
    return {
        "ref": ref,
        "names": names,
        "frq": f,
        "lind": nr.NR.lind[keep],
        "separation": sep,
        "subsets": {
            "nodal": common[keep],
            "broad": broad[keep],
            "long": np.ones(len(names), dtype=bool),
        },
    }


def harmonic(t, data, lat, adjust=True):
    dt = _normalize_time(t.astype("datetime64[s]"))
    return ut_E(
        dt,
        data["ref"],
        data["frq"],
        data["lind"],
        lat,
        [False, not adjust, False, not adjust],
        None,
    )


def fit_variant(m, mask, y):
    x = np.column_stack([np.ones(len(m)), m.real, m.imag])
    beta, _, rank, sv = np.linalg.lstsq(x[mask], y[mask], rcond=1e-10)
    cond = float(sv[0] / sv[-1])
    if rank != x.shape[1] or cond > 1e5:
        raise ValueError("ill-conditioned astronomical columns")
    a, b = np.split(beta[1:], 2)
    return (beta[0], a - 1j * b), cond


def fields(sample, parity=None):
    """The evaluation clock can be known in advance. Return no measured targets."""
    x = np.load("fit-inputs.npz")
    t0 = x["t"]
    y = x["obs"]
    t = np.load(sample + "-inputs.npz")["t"]
    data = select(t0, parity is not None)
    valid = np.isfinite(y)
    if parity is not None:
        valid &= (t0[:, None] // 3600) % 2 == parity
    meta = metadata()
    out = {
        k: np.zeros((len(t), len(LEVELS)))
        for k in ("annual_alt", "nodal", "broad", "long", "fixed")
    }
    groups = np.zeros((len(t), len(LEVELS), 9))
    groups[:, :, 0] = 1
    conditioning = {}
    for j, s in enumerate(LEVELS):
        lat = meta[s]["lat"]
        ok = valid[:, j]
        beta = np.linalg.lstsq(source(t0)[ok], y[:, j][ok], rcond=None)[0]
        out["annual_alt"][:, j] = source(t) @ beta
        train = harmonic(t0, data, lat)
        target = harmonic(t, data, lat)
        for name, mask in data["subsets"].items():
            (mu, a), cond = fit_variant(train[:, mask], ok, y[:, j])
            conditioning[s + "-" + name] = cond
            response = target[:, mask] * a[None, :]
            out[name][:, j] = mu + response.real.sum(1)
            if name == "broad":
                species = np.rint(data["frq"][mask] * 24).astype(int)
                for g in range(1, 5):
                    z = response[:, species == g].sum(1)
                    groups[:, j, 2 * g - 1] = z.real
                    groups[:, j, 2 * g] = z.imag
        mask = data["subsets"]["broad"]
        unmod = harmonic(t0, data, lat, False)[:, mask]
        (mu, a), cond = fit_variant(unmod, ok, y[:, j])
        conditioning[s + "-fixed"] = cond
        out["fixed"][:, j] = mu + (harmonic(t, data, lat, False)[:, mask] @ a).real
    suffix = "hourly" if parity is None else str(parity)
    dump(
        "orbit-fit-" + suffix,
        {
            "utide": utide.__version__,
            "minimum_separation": data["separation"],
            "stations": list(LEVELS),
            "samples": valid.sum(0).tolist(),
            "condition": conditioning,
            "names": {k: data["names"][m].tolist() for k, m in data["subsets"].items()},
            "cycles_per_hour": dict(zip(data["names"].tolist(), data["frq"].tolist())),
        },
    )
    return out, groups


def relaxation(a, delay):
    """History of level residuals ends at issue minus the declared delay."""
    x = np.nanmean(a[-25:], 0)
    earlier = np.nanmean(a[-50:-25], 0)
    d = x - np.nanmean(a[-72:], 0)
    coastal = np.median(d[list(WEATHER)])
    tau = (LEADS + delay - 1)[:, None]
    fade = np.exp(-tau / 36)
    local = np.exp(-tau / 12)
    return {
        "recent": d * fade,
        "common": coastal * fade + (d - coastal) * local,
        "drift": (d + (x - earlier) * (12 / 25) * (1 - local)) * fade,
    }


def predict(sample):
    f, groups = fields(sample)
    src = np.load(sample + "-inputs.npz")
    t, y, p = src["t"], src["obs"], src["external"]
    # Published predictions are used by the comparator alone.
    guards = {d: np.load(STORE / f"water-{sample}-{d}.npz") for d in (1, 5)}
    all_out = {d: {} for d in guards}
    for delay, record in guards.items():
        issues = record["t"]
        out = all_out[delay]
        ind = np.searchsorted(t, issues)
        recent = ind[:, None] - delay - np.arange(71, -1, -1)
        target = ind[:, None] + LEADS
        assert np.array_equal(t[recent[:, -1]], issues - delay * HOUR)
        assert np.array_equal(t[target], issues[:, None] + HOUR * LEADS)

        def offset(harmonics, recent=recent):
            return np.nanmean(y[recent] - harmonics[recent], axis=1)[:, None, :]

        for k in ("nodal", "broad", "long", "fixed"):
            out[k] = f[k][target] + offset(f[k])
        # No fresh stage value from the API is passed to any astronomical fit.
        out["reference_adjusted"] = p[target] + offset(p)
        np.testing.assert_allclose(
            f["annual_alt"][target] + offset(f["annual_alt"]),
            record["control"],
            atol=1e-9,
        )
        corrected = []
        for i, r in enumerate(ind):
            h = slice(r - delay + 1 - H, r - delay + 1)
            err = y[h] - f["broad"][h]
            ok = np.isfinite(err)
            correction = []
            for j in range(len(LEVELS)):
                z = groups[h, j]
                c = np.linalg.lstsq(z[ok[:, j]], err[ok[:, j], j], rcond=1e-10)[0]
                correction.append(
                    groups[target[i], j] @ c - (z[-72:][ok[-72:, j]] @ c).mean()
                )
            corrected.append(np.array(correction).T)
        out["adapted"] = out["broad"] + np.stack(corrected)
        # Separately registered synthesis, anchored to the longer tide.
        alternative = []
        for i, r in enumerate(ind):
            h = slice(r - delay + 1 - H, r - delay + 1)
            err = y[h] - f["long"][h]
            ok = np.isfinite(err)
            correction = []
            for j in range(len(LEVELS)):
                z = groups[h, j]
                c = np.linalg.lstsq(z[ok[:, j]], err[ok[:, j], j], rcond=1e-10)[0]
                correction.append(
                    groups[target[i], j] @ c - (z[-72:][ok[-72:, j]] @ c).mean()
                )
            alternative.append(np.array(correction).T)
        out["long_grouped"] = out["long"] + np.stack(alternative)
        updated = [relaxation(a, delay) for a in y[recent] - f["long"][recent]]
        drift = np.stack([r["drift"] for r in updated])
        recent_pulse = np.stack([r["recent"] for r in updated])
        out["long_drift"] = out["long"] + drift
        out["long_both"] = out["long_grouped"] + drift
        out["long_pulse"] = out["long_grouped"] + recent_pulse
        for basis, base in (("annual_alt", record["grouped"]), ("broad", out["broad"])):
            h = y[recent] - f[basis][recent]
            changes = [relaxation(v, delay) for v in h]
            for kind in changes[0]:
                label = "family" if basis == "annual_alt" else "astronomy"
                out[label + "_" + kind] = base + np.stack([r[kind] for r in changes])
    for parity in (0, 1):
        fh, _ = fields(sample, parity)
        for delay, record in guards.items():
            out = all_out[delay]
            ind = np.searchsorted(t, record["t"])
            recent = ind[:, None] - delay - np.arange(71, -1, -1)
            target = ind[:, None] + LEADS
            for k, harmonics in fh.items():
                residual = y[recent] - harmonics[recent]
                even = np.where(
                    (t[recent] // 3600 % 2 == parity)[:, :, None], residual, np.nan
                )
                for arm, arr in (("recent", residual), ("sparse", even)):
                    out[f"grid{parity}_{arm}_{k}"] = (
                        harmonics[target] + np.nanmean(arr, axis=1)[:, None, :]
                    )
    for delay, record in guards.items():
        np.savez_compressed(
            STORE / f"orbit-{sample}-{delay}.npz", t=record["t"], **all_out[delay]
        )


if __name__ == "__main__":
    for s in sys.argv[1:]:
        predict(s)
        run(s, "orbit", ["orbit"])
