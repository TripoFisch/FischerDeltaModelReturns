"""Point Reyes as the only recent donor. Inland data are outside prediction."""

from __future__ import annotations

import sys

import numpy as np

from collect_strait import LEVELS
from forecast_strait import HOUR, LEADS, STORE, H, calendar
from orbit import fields, relaxation
from score_strait import BANDS, panel
from support_strait import dump


def transfer_fit():
    tide, _ = fields("fit")
    fit = np.load("fit-inputs.npz")
    error = fit["obs"] - tide["long"]
    # Three-day windows ending at each complete day. A linear intercept
    # avoids mixing local mean lower low water with the regional anomaly.
    points = []
    for end in range(72, len(error) + 1, 24):
        block = error[end - 72 : end]
        if np.isfinite(block).sum(0).min() >= 58:
            points.append(np.nanmean(block, 0))
    data = np.stack(points)
    x = data[:, 0]
    center = data.mean(0)
    slope = ((x - x.mean())[:, None] * (data - center)).sum(0) / (
        (x - x.mean()) ** 2
    ).sum()
    intercept = center - slope * x.mean()
    return slope, intercept, len(x)


def issue(tide, coast_history, history, targets, coefs, delay):
    """The only recent values accepted here are a vector of offshore heights."""
    assert coast_history.shape == (H,)
    ok = np.isfinite(coast_history)
    if ok.sum() < 0.85 * H or ok[-25:].sum() < 20 or ok[-72:].sum() < 58:
        return None
    tide15 = tide["annual_alt"]
    tide56 = tide["long"]
    e15 = coast_history - tide15[history, 0]
    e56 = coast_history - tide56[history, 0]
    old = np.nanmean(e15[-72:])
    recent = np.nanmean(e56[-72:])
    local = tide56[targets, 1:]
    slope, intercept, _ = coefs
    pulse = relaxation(np.tile(e56[:, None], (1, len(LEVELS))), delay)["drift"][:, 0:1]
    return {
        "control": tide15[targets, 1:] + old,
        "coast": local + recent,
        "slope": local + recent * slope[1:] + intercept[1:],
        "drift": local + recent + pulse,
        "unchanged": local,
    }


def run(sample):
    tide, _ = fields(sample)
    coefs = transfer_fit()
    a = np.load(sample + "-inputs.npz")
    t, y, raw = a["t"], a["obs"], a["raw"]
    out = {
        "slope": coefs[0].tolist(),
        "intercept": coefs[1].tolist(),
        "complete_days": coefs[2],
    }
    for delay in (1, 5):
        starts = []
        rows = []
        for j, day in enumerate(calendar(sample)):
            k = np.searchsorted(t, day)
            hist = slice(k + 1 - delay - H, k + 1 - delay)
            assert t[hist][-1] == day - delay * HOUR
            result = issue(tide, y[hist, 0], hist, k + LEADS, coefs, delay)
            if result:
                rows.append(result)
                starts.append(j)
        dates = calendar(sample)[starts]
        index = np.searchsorted(t, dates)[:, None] + LEADS
        model = {key: np.stack([r[key] for r in rows]) for key in rows[0]}
        np.savez_compressed(STORE / f"boundary-{sample}-{delay}.npz", t=dates, **model)
        model["published"] = a["external"][index][:, :, 1:]
        if delay == 1:
            out["main"] = panel(y[index][:, :, 1:], model, BANDS, LEVELS[1:])
            out["finite"] = panel(raw[index][:, :, 1:], model, BANDS, LEVELS[1:])
            selected = np.asarray(starts) % 5 == 0
            out["spaced"] = panel(
                y[index][selected, :, 1:],
                {k: v[selected] for k, v in model.items()},
                BANDS,
                LEVELS[1:],
            )
            delta = y - tide["long"]
            paired = np.isfinite(delta[:, :2]).all(1)
            out["gate_minus_coast_p10_50_90_m"] = np.quantile(
                delta[paired, 1] - delta[paired, 0], [0.1, 0.5, 0.9]
            ).tolist()
        else:
            out["delayed"] = panel(y[index][:, :, 1:], model, BANDS, LEVELS[1:])
        ref = np.load(STORE / f"orbit-{sample}-{delay}.npz")
        use = np.isin(dates, ref["t"])
        ii = np.searchsorted(ref["t"], dates[use])
        paired = {k: v[use] for k, v in model.items()}
        paired.update(
            local=ref["long"][ii, :, 1:],
            local_both=ref["long_both"][ii, :, 1:],
            reference_adjusted=ref["reference_adjusted"][ii, :, 1:],
        )
        out["with_local_" + str(delay)] = panel(
            y[index][use, :, 1:], paired, BANDS, LEVELS[1:]
        )
        keep = np.asarray(LEVELS[1:]) != "9414750"
        out["wet_" + str(delay)] = panel(
            y[index][use, :, 1:][:, :, keep],
            {k: v[:, :, keep] for k, v in paired.items()},
            BANDS,
            np.asarray(LEVELS[1:])[keep].tolist(),
        )
    dump(sample + "-boundary", out)
    print(
        sample,
        [
            (k, round(v["equal_rmse"] * 100, 3))
            for k, v in out["with_local_1"]["whole"]["models"].items()
        ],
    )


if __name__ == "__main__":
    for name in sys.argv[1:]:
        run(name)
