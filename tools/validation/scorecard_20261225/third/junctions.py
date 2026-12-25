"""Conservative coupling of finite-volume diffusion across the internal Kills junctions."""

from unittest.mock import patch

import numpy as np
from fdmr_plugins import transport
from newark import flow, july_tide, wind
from support import experiment, save


def exchange(tr, w, ids):
    net = tr.net
    nodes = net.end_node
    cells = net.end_cell
    # K=lambda*abs(u). Each channel has half a cell to its common junction.
    conductance = (
        2
        * np.abs(w.q_end.T.ravel())
        * net.dispersion[net.channel_of[cells]]
        / net.dx[cells]
    )
    volumes = tr.v[cells]
    before = tr.c[cells]
    rate = w.dt * conductance
    weight = rate * volumes / (volumes + rate)
    weight[~np.isin(nodes, ids)] = 0
    totals = np.bincount(nodes, weights=weight, minlength=net.nodes)
    mass = np.bincount(nodes, weights=weight * before, minlength=net.nodes)
    mixed = mass / np.maximum(totals, 1e-20)
    transfer = weight * (mixed[nodes] - before)
    tr.c[cells] = before + transfer / volumes
    if abs(transfer.sum()) > 1e-12 or tr.c[cells].min() < -1e-14:
        raise ValueError("junction budget")
    return float(abs(transfer.sum()))


def main():
    b = experiment(130)
    with (
        patch.object(b.c96, "fetch_noaa_coops", july_tide),
        patch.object(b.c119.c106_mod, "fetch_noaa_met_wind", wind),
        patch.object(b.c119.c106_mod, "fetch_usgs_nwis_dv_m3s", flow),
    ):
        h = b._build_ny_hydraulics_with_ak_option(
            "2002-07-11",
            "2002-07-29",
            dt=300,
            passaic_storm=False,
            ak_north_conveyance_fix=False,
        )
    step = transport.Transport.step
    ids = [
        h["nd"][k]
        for k in (
            "newark-bay-mid",
            "kearny-point",
            "bergen-point",
            "shooters-island",
            "pralls-island",
            "perth-amboy",
            "st-george",
        )
    ]
    for dx in [200, 100]:
        residual = []

        def coupled(self, water, residual=residual):
            result = step(self, water)
            residual.append(exchange(self, water, ids))
            return result

        with patch.object(transport.Transport, "step", coupled):
            r = b._evaluate_newark_domain_and_front(
                h, "junctions", cell_length=dx, metric_grid=True
            )
        save(
            "junctions_" + str(dx),
            dict(r, largest_junction_imbalance_mol=max(residual)),
        )


if __name__ == "__main__":
    main()
