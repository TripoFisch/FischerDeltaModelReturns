"""Optional 1–3 h CO-OPS point levels, independent of the hydraulic fields."""

import numpy as np
from fdmr_adapters.noaa_tides import SOURCE as TIDE_SOURCE

from .writer import utc

HOUR = 3600
WINDOW = 72 * HOUR
LEADS = (1, 2, 3)


def fit(times, residual, cutoff, valid):
    """Separate a station's harmonic error from the last hour's anomaly."""
    keep = (times <= cutoff) & (times > cutoff - WINDOW) & np.isfinite(residual)
    t, y = times[keep], residual[keep]
    recent = t > cutoff - HOUR
    if len(t) < 540 or cutoff - t[-1] > 720 or recent.sum() < 5:
        return None

    def design(x):
        phase = np.outer((x - cutoff) / HOUR, 2 * np.pi / np.array([24, 12.4206]))
        return np.column_stack([np.ones(len(x)), np.cos(phase), np.sin(phase)])

    h = design(t)
    c, _, rank, _ = np.linalg.lstsq(h, y, rcond=None)
    if rank != h.shape[1]:
        return None
    return design(valid) @ c, np.mean((y - h @ c)[recent]), int(t[-1])


def predict(t, v, at):
    """Interpolate quarter-hour astronomical predictions, never across missing intervals."""
    if len(t) < 2:
        return np.full(len(at), np.nan)
    j = np.searchsorted(t, at).clip(1, len(t) - 1)
    valid = (t[j] - t[j - 1] <= 900) | (at == t[j]) | (at == t[j - 1])
    return np.where(valid, np.interp(at, t, v, left=np.nan, right=np.nan), np.nan)


def build(store, cfg, issued):
    """Use only readings already in the store, at least 30 min old at issue."""
    cutoff = issued - 1800
    valid = issued + HOUR * np.array(LEADS)

    def series(site, parameter, end):
        rows = store.values(
            TIDE_SOURCE, site, parameter, cutoff - WINDOW - 900, end + 1, present=True
        )
        return (
            np.asarray(
                [
                    (p.t, p.value)
                    for p in rows
                    if p.qualifier == cfg["datum"]
                    and p.value is not None
                    and np.isfinite(p.value)
                ],
                dtype=float,
            )
            .reshape(-1, 2)
            .T
        )

    def station(site):
        t, y = series(site, "water_level", cutoff)
        p, v = series(site, "tide_prediction", int(valid[-1]) + 900)
        return fit(t, y - predict(p, v, t), cutoff, valid), predict(p, v, valid)

    reference, _ = station(cfg["inlet"])
    if reference is None:
        return None
    rows = []
    for site in cfg["sites"]:
        local, tide = station(site)
        if local is None or not np.isfinite(tide).all():
            continue
        level = tide + local[0] + (local[1] + reference[1]) / 2
        rows.append(
            {
                "site": site,
                "last_observation": utc(local[2]),
                "level_m": level.round(4).tolist(),
                "table_m": tide.round(4).tolist(),
            }
        )
    if not rows:
        return None
    return {
        "issued": utc(issued),
        "cutoff": utc(cutoff),
        "inlet": cfg["inlet"],
        "inlet_observation": utc(reference[2]),
        "datum": cfg["datum"],
        "valid": [utc(int(t)) for t in valid],
        "stations": rows,
    }
