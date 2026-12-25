"""Resolution and section tests. Avoid estimating hydraulic parameters from the dye record."""

import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from newark import flow, july_tide, wind
from support import experiment, save


def newark(dt, wide, dxs):
    b = experiment(130)
    load = b.open_network.load

    def network(*args, **kwargs):
        cfg, grid = load(*args, **kwargs)
        return dict(cfg, network=dict(cfg["network"], dt_s=dt)), grid

    with (
        patch.object(b.open_network, "load", network),
        patch.object(b.c96, "fetch_noaa_coops", july_tide),
        patch.object(b.c119.c106_mod, "fetch_noaa_met_wind", wind),
        patch.object(b.c119.c106_mod, "fetch_usgs_nwis_dv_m3s", flow),
    ):
        h = b._build_ny_hydraulics_with_ak_option(
            "2002-07-11",
            "2002-07-29",
            dt=dt,
            passaic_storm=False,
            ak_north_conveyance_fix=wide,
        )
        for dx in dxs:
            name = f"sf6_{dt}_{dx}" + ("_wide" if wide else "")
            save(
                name,
                b._evaluate_newark_domain_and_front(
                    h, name, cell_length=dx, metric_grid=True
                ),
            )


if __name__ == "__main__":
    if sys.argv[1] == "fish":
        b = experiment(132)
        save(
            "length535",
            b.run_followup3_lake658_equal_fish_recaptures_and_whitefish_chaoborus(
                factorial=True, exact_length=True
            ),
        )
    else:
        newark(int(sys.argv[1]), sys.argv[2] == "wide", list(map(int, sys.argv[3:])))
