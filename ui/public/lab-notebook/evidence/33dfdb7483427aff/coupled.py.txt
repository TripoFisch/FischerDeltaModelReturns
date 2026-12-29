"""Additional geographic and vertical controls for the independent meter test."""

from __future__ import annotations

import sys

import numpy as np
from fdmr_plugins.fvcom import extend

from meter import HOUR, METERS, STORE, calendar, load_case, score, solve
from support_strait import dump


def combined(case, loc, second, sample, delay):
    """Preserve two separately measured bins. Fit their common component and shear."""
    mat = np.load(STORE / f"{loc}-{sample}-{delay}.npz")
    out = np.full_like(mat["mixed"], np.nan)
    if second is None:
        return out
    t, a, b = np.intersect1d(case["t"], second["t"], return_indices=True)
    # Retain the first bin's published and geometric data. These columns are not fitted.
    z = {k: (v[a] if isinstance(v, np.ndarray) else v) for k, v in case.items()}
    z["observed"] = (case["observed"][a] + second["observed"][b]) / 2
    shear = (case["observed"][a] - second["observed"][b]) / 2
    x = np.delete(
        extend.design(t, np.zeros(len(t)), ("M2", "S2", "N2", "O1", "K1")), 1, axis=1
    )
    for i, issue in enumerate(mat["t"]):
        forecast = solve(z, issue, delay)
        if forecast is None:
            continue
        center, _, idx = forecast
        stop = issue - delay * HOUR
        valid = (t > stop - 840 * HOUR) & (t <= stop) & np.isfinite(shear).all(1)
        beta = np.linalg.lstsq(x[valid], shear[valid], rcond=1e-10)[0]
        ok = idx >= 0
        # Missing data in one bin cannot help fit or score the other.
        out[i, ok] = center["mixed"][ok] + x[idx[ok]] @ beta
    return out


def extras(case, loc, sample, delay, second=None):
    mat = np.load(STORE / f"{loc}-{sample}-{delay}.npz")
    t = case["t"]
    yc = case["observed"]
    out = {
        k: np.full_like(mat["mixed"], np.nan)
        for k in ("broad_mixed", "gradient", "quadratic")
    }
    x = case["broad"]
    z = case["rate"]
    gradient = np.column_stack([z[:, 2] - z[:, 1], z[:, 3] + z[:, 4]])
    regressors = {"broad_mixed": z[:, 1:5], "gradient": gradient, "quadratic": z[:, 1:]}
    for row, now in enumerate(mat["t"]):
        end = now - delay * HOUR
        h = (t > end - 840 * HOUR) & (t <= end) & np.isfinite(yc).all(1)
        recent = t[h] > end - 72 * HOUR
        ix = mat["indices"][row]
        target = ix[ix >= 0]
        assert t[h].max() < now and t[target].min() > now
        for k, terms in regressors.items():
            res = terms - x @ np.linalg.lstsq(x[h], terms[h], rcond=1e-10)[0]
            basis = np.column_stack([x, res])
            beta, _, rank, sv = np.linalg.lstsq(basis[h], yc[h], rcond=1e-10)
            assert rank == basis.shape[1] and sv[0] / sv[-1] < 1e6
            correction = (yc[h] - basis[h] @ beta)[recent].mean(0)
            lead = (t[target] - now) / HOUR
            out[k][row, ix >= 0] = (
                basis[target] @ beta + np.exp(-lead[:, None] / 12) * correction
            )
    if second is not None:
        out["shear"] = combined(case, loc, second, sample, delay)
    np.savez_compressed(STORE / f"extra-{loc}-{sample}-{delay}.npz", **out, t=mat["t"])
    return mat, out


def run(sample):
    src = np.load(sample + "-inputs.npz")
    times = calendar(sample)
    report = {}
    for station in METERS:
        locs = [station] if station == "s06010" else [station, station + "_b2"]
        cases = {loc: load_case(src[loc], station) for loc in locs}
        for loc in locs:
            report[loc] = {}
            other = cases[locs[1 - locs.index(loc)]] if len(locs) == 2 else None
            for d in (1, 5):
                if not (STORE / f"{loc}-{sample}-{d}.npz").exists():
                    continue
                mat, added = extras(cases[loc], loc, sample, d, other)
                for tag in (
                    ["main", "spaced", "matched", "vertical"] if d == 1 else ["delayed"]
                ):
                    use = (
                        np.isin(mat["t"], times[::5])
                        if tag == "spaced"
                        else np.ones(len(mat["t"]), dtype=bool)
                    )
                    y = mat["observed"][use]
                    primary = {k: mat[k][use] for k in ("control", "broad", "mixed")}
                    if tag in ("matched", "vertical"):
                        primary["published"] = mat["published"][use]
                        if tag == "vertical":
                            ix = mat["indices"][use]
                            primary["published"][
                                (ix < 0) | (cases[loc]["vertical"][ix] < 1)
                            ] = np.nan
                    ext = {k: v[use] for k, v in added.items() if k != "shear"}
                    out = score(y, {**primary, **ext}, station)
                    report[loc][tag] = out
                    if "shear" in added:
                        report[loc]["paired_" + tag] = score(
                            y, {**primary, "shear": added["shear"][use]}, station
                        )
            print(
                loc,
                [
                    round(v["rmse"], 4)
                    for v in report[loc]
                    .get("main", {})
                    .get("whole", {})
                    .get("models", {})
                    .values()
                ],
            )
    dump(sample + "-coupled", report)


if __name__ == "__main__":
    for sample in sys.argv[1:]:
        run(sample)
