"""Controlled comparison with the earlier C120 synthetic section."""

from dataclasses import replace

import numpy as np

from fc_fetch import save
from fc_model import integral
from fc_trace import Strips, renton

FT = 0.3048
EZ = 0.133 * FT**2


def historical():
    y = np.arange(0.5, 165.0, 1.0)
    d = 1.1 + 3.4 * np.sin(np.pi * y / 165.0) ** 0.85 * (0.78 + 0.42 * y / 165.0)
    u = 0.92 * d ** (2 / 3)
    u *= 310.0 / (u @ d)
    mean = 310.0 / d.sum()
    excess = (u - mean) * d
    # Original cumulative edge convention retained for the one
    # historical replication. All comparisons below use common faces.
    old = -excess @ np.cumsum(np.cumsum(excess) / (0.133 * d)) / d.sum()
    assert round(old, 1) == 39.2
    return Strips(
        FT,
        d * FT,
        u * FT,
        0.161 * FT,
        mean * FT,
        np.average((u - mean) ** 2, weights=d) * FT**2,
        np.ones(len(u)),
    ), old


def details(g):
    return {
        "width_ft": g.w() / FT,
        "area_ft2": g.w() * g.depth.mean() / FT**2,
        "mean_ft_per_s": g.mean_u() / FT,
        "discharge_cfs": g.discharge() / FT**3,
        "K_constant_ft2_per_s": integral(g, EZ) / FT**2,
        "K_local_ft2_per_s": integral(g) / FT**2,
    }


def execute():
    hist, value = historical()
    field = renton()
    forced = replace(field, u=field.u * (310 * FT**3 / field.discharge()))
    alt = replace(field, u=field.u * (0.949 * FT / field.mean_u()))
    # Separate local-clock times and locations. A historical model
    # input peak is not the same statistic as the measured centroid.
    clock = {
        "Orillia_release": "09:30",
        "Renton_mean": "12:04:30",
        "C120_Renton_input_peak": "10:48",
        "C131_C139_Renton_input_center": "08:51",
        "C131_C139_center_relative_to_upstream_release_min": 51 - 90,
    }
    save(
        "section",
        {
            "C120_replication_ft2_per_s": value,
            "C120_with_common_quadrature": details(hist),
            "current_section": details(field),
            "same_discharge": details(forced),
            "Aug3_mean_speed": details(alt),
            "station_ft": {"Orillia": 80646, "Renton": 69270, "Cherry": 53640},
            "C139_model_distance_m": 13200.0,
            "source_distance_m": (69270 - 53640) * FT,
            "Aug3": clock,
            "PP582A_integral_ft2_per_s": 88.0,
        },
    )


if __name__ == "__main__":
    from fc_lock import check

    check()
    execute()
