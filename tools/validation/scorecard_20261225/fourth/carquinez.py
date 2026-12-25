"""Independent Carquinez subdomain, driven by the unadjusted hydraulic network."""

import sys
from functools import lru_cache
from unittest.mock import patch

import numpy as np
from bay_data import (
    CFS,
    DATES,
    SPIN,
    WEST,
    clock,
    gaps,
    inputs,
    mallard,
    pts,
    save,
    score,
    stats,
    tide,
)
from fdmr_plugins.layered import sample_p1_profile
from strait import profiles
from vertical import fixed_areas, transfer


@lru_cache(None)
def forcing(p):
    b = inputs()
    geo = profiles()
    t = clock(p)

    def get(v):
        return np.interp(t, *np.array(v).T)

    def flow(s):
        return get(pts(p, s)) * CFS

    h = {
        "tg": t,
        "spin": SPIN,
        "dt": 900.0,
        "z_gg": tide(p, "9414290", t) - 0.969,
        "q_sac": np.clip(flow("11447650"), 90, 7500) + np.maximum(0, flow("11453000")),
        "q_sjr": np.clip(flow("11303500"), 15, 2500),
        "z_pch_mod": np.zeros(len(t)),
        "obs": {"port_chicago_wl": tide(p, "9415144", t) - 0.969},
    }
    ctor = b.fdmr_py.SaintVenant
    history = []

    def grid(nodes, chs, *args):
        for i, start in [(3, 18), (4, 23)]:
            a, j, length, mann, _ = chs[i]
            chs[i] = (
                a,
                j,
                length,
                mann,
                [tuple(geo[start + k]["section"][:3]) for k in (0, 1, 2, 4, 5)],
            )
        obj = ctor(nodes, chs, *args)

        class Proxy:
            def step(self, *a):
                obj.step(*a)
                history.append((obj.node_levels(), obj.end_flows()))

            def node_levels(self):
                return obj.node_levels()

        return Proxy()

    with (
        patch.object(b.fdmr_py, "SaintVenant", grid),
        patch.object(b, "fetch_noaa_sfbofs", lambda *_: []),
        patch.object(b, "score_series", lambda *a: {}),
    ):
        b.run_c100c_port_chicago_suisun_stage(h)
    z, q = map(np.asarray, zip(*history[-len(t) :]))
    cells = [
        tuple(geo[i]["section"]) for i in range(18, 29)
    ] + b.build_corridor_with_carquinez_trench(False)[0][29:33]
    sources = [pts(p, WEST, d) for d in ("UPPER", "LOWER")] + [mallard(p)]
    missing = [gaps(s, t) for s in sources]
    if max(missing) > 24 * 60:
        return None
    top, deep, east = [
        np.array([b.ec2psu(v) for v in get(series)]) for series in sources
    ]
    west = np.column_stack((top, (top + deep) / 2, deep))
    return b, cells, z, q, west, east, missing


def paired(p, mode):
    if forcing(p) is None:
        return {"unavailable": "boundary gap > 24 hours"}
    b, cells, z, _q, west, east, missing = forcing(p)
    n = len(cells)
    faces = (
        [(-1, 0, 1000.0, 90.0, -1, 1)]
        + [
            (i, i + 1, 2000.0, 90.0, i, i + 2 if i + 2 < n else -1)
            for i in range(n - 1)
        ]
        + [(n - 1, -2, 1000.0, 90.0, n - 1, -1)]
    )
    block = b.fdmr_py.Layered(
        cells,
        faces,
        2,
        layers=3,
        manning=0.021,
        interfacial=2.2e-4,
        entrainment=3.5e-5,
        exchange=2.5e-5,
        instability_exchange=1.0e-3,
        dispersion=320.0,
    )
    block.set_transport_scheme("PortSplitMinmod")
    block.set_ri_damping(6.0, 2.5)
    if mode == "braked":
        block.set_ri_braked_exchange(True)
    block.set_still(float(z[0, 3]), [-5.0, -11.5], [0.14] * 3)
    for i, a in enumerate(block.areas()):
        r = (i + 0.5) / n
        block.set_cell(i, a, ((1 - r) * west[0] + r * east[0]).tolist())

    def bc(k):
        return [
            ("level", z[k, 3], [-6.0, -15.0], west[k].tolist()),
            ("level", z[k, 6], [-4.0, -8.0], [east[k]] * 3),
        ]

    target = fixed_areas(cells, (5.0, 11.5)) if mode in ("remap", "mixed") else None
    before = np.array(block.totals())[:2]
    budget = np.zeros((2, 4))
    flags = steps = 0
    model = []
    heights = []
    for k in range(len(z)):
        if k:
            sub, bad, ports = block.advance(
                900.0, bc(k - 1), bc(k), (0.0, 0.0), (0.0, 0.0)
            )
            budget += np.array(ports)[:, :4]
            steps += sub
            if target is not None or mode == "shear":
                transfer(block, target, 900.0, diffusion=mode in ("mixed", "shear"))
            flags += bad
        j = 5
        y = block.levels()[j]
        s = block.salinities()[j]
        heights.append(y)

        def ec(d, y=y, s=s, j=j):
            return b.psu2ec(
                sample_p1_profile(
                    y, s, -0.794 - d, section_z=cells[j][0], section_w=cells[j][1]
                )
            )

        model.append(
            [ec(d) for d in (24.4 - 71 * 0.3048, 24.4 - 19 * 0.3048, 2.4, 18.6)]
        )
    after = np.array(block.totals())[:2]
    flux = budget.sum(0)
    rel = abs(after - before - flux[::2] + flux[1::2]) / np.maximum(
        before + flux[::2], 1
    )
    if not np.all(rel < 1.0e-9):
        raise ValueError(("mass balance", rel))
    x = np.array(model)
    stage = tide(p, "9415102", clock(p)) - 0.969
    return dict(
        score(p, x[:, :2]),
        tabulated=score(p, x[:, 2:]),
        relative_error=rel,
        flags=flags,
        steps=steps,
        gaps_min=missing,
        martinez=stats(stage[SPIN:], np.array(heights)[SPIN:, 0]),
        mean_flow=budget[:, 0:2] @ np.array([1.0, -1.0]) / ((len(z) - 1) * 900.0),
    )


if __name__ == "__main__":
    for mode in sys.argv[1:]:
        out = {}
        for p in DATES:
            z = out[p] = paired(p, mode)
            print(
                mode,
                p,
                [round(v["rmse"]) for v in z.get("all", {}).values()],
                z.get("mean_flow"),
                flush=True,
            )
            save("strait_" + mode, out)
