"""Where does tagged river water first leave the four-reach Skagit subnetwork?"""

import numpy as np
from fdmr_plugins import open_network, transport
from stage import DATES, build
from support import ROOT, save

LIMITED = ["main-basin-north", "main-basin-central", "rich-passage", "tacoma-narrows"]


def run(window, n, limited, *, days=None):
    drive, _ = build("puget-sound", window, n, limited)
    sim = open_network.simulate(drive, channels=True)
    net = drive.net
    arms = [
        "skagit-north-fork",
        "skagit-south-fork",
        "deception-pass",
        "saratoga-north",
    ]
    ids = [net.channel_ids.index(c) for c in arms]
    lengths = np.array([net.channels[i][2] for i in ids])
    pool = net.pool_names.index("skagit-padilla-flats-pool")
    nodes = [
        net.node_ids.index(k)
        for k in [
            "skagit-mount-vernon",
            "skagit-bay",
            "deception-outer",
            "saratoga-mid",
        ]
    ]
    up, down = [0, 0, 1, 1], [1, 1, 2, 3]
    for j, i in enumerate(ids):
        assert list(net.channels[i][:2]) == [nodes[up[j]], nodes[down[j]]]
    assert net.pools[pool][1][0][0] == nodes[1]
    cfg = open_network.load(ROOT / "regions/puget-sound", "tidal")[0]["salt"]
    tn = transport.Network(
        4,
        up,
        down,
        lengths,
        cfg["dispersion_m"] * np.array([drive.dispersion_factor[i] for i in ids]),
        pools=1,
        openings=[(0, 1)],
        boundary_nodes=[2, 3],
        cell_length=cfg["cell_m"],
    )
    vol = sim["ch_area"][:, ids] * lengths
    pv = sim["pool_vol"][:, [pool]]
    q = sim["end_q"][:, ids]
    pq = sim["pool_q"][:, [pool]]
    flow = np.asarray(dict(drive.run.inflow)[nodes[0]])
    k0 = np.searchsorted(sim["times"], DATES[window], side="right")
    tracer = transport.Transport(
        tn, vol[k0 - 1], pool_volume=pv[k0 - 1], track_boundary_export=True
    )
    theta = drive.run.theta
    for k in range(k0, len(q)):
        # Endpoint discharge must use the same time integration as the
        # modeled branch fluxes, including the trailing fraction of the pulse.
        inflow = np.array([theta * flow[k] + (1 - theta) * flow[k - 1], 0.0, 0.0, 0.0])
        # A one-day pulse at Mount Vernon. No tracer returns from either exit.
        loads = np.zeros(4)
        if k - k0 < 288:
            loads[0] += theta * flow[k]
        if 0 < k - k0 <= 288:
            loads[0] += (1 - theta) * flow[k - 1]
        tracer.step(
            transport.Water(
                dt=drive.run.dt,
                volume=vol[k],
                q_end=theta * q[k] + (1 - theta) * q[k - 1],
                pool_volume=pv[k],
                opening_flow=theta * pq[k] + (1 - theta) * pq[k - 1],
                node_inflow=inflow,
                node_load=loads,
                boundary_conc=np.zeros(4),
            )
        )
        if days is not None and k - k0 + 1 in (14*288, 30*288, 60*288, 75*288):
            north, south = tracer.boundary_export[2:]
            days[int((k-k0+1)//288)] = dict(
                fraction_north_exited=north/(north+south),
                fraction_retained=tracer.mass()/tracer.inn,
                budget=(tracer.inn-north-south-tracer.mass())/tracer.inn,
            )
    north, south = tracer.boundary_export[2:]
    budget = (tracer.inn - north - south - tracer.mass()) / tracer.inn
    if abs(budget) > 1.0e-6:
        raise ValueError(budget)
    return dict(
        introduced_m3=tracer.inn,
        north_m3=north,
        south_m3=south,
        retained_m3=tracer.mass(),
        north_fraction_of_exited=north / (north + south),
        retained_fraction=tracer.mass() / tracer.inn,
        relative_mass_error=budget,
    )


if __name__ == "__main__":
    out = {}
    for key, n, limited in (
        ("baseline", 0.025, ()),
        ("regional", 0.031, ()),
        ("local", 0.031, LIMITED),
    ):
        for period in DATES:
            data = out[key + "_" + period] = run(period, n, limited)
            print(
                key,
                period,
                data["north_fraction_of_exited"],
                data["relative_mass_error"],
                flush=True,
            )
    save("skagit", out)
