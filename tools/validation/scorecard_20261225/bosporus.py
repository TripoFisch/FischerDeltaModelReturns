"""C150 comparison using a surface-relative halocline and meteorological winds.

Mean upper thicknesses from Jarosz et al., 2011, doi:10.1029/2010JC006861.
The mean profiles are independent constraints, not simultaneous head observations.
"""

from __future__ import annotations

import math

import fdmr_py
import numpy as np
import tomllib
from support import ROOT, save

REGION = ROOT / "regions/bosporus"


def wind_from(speed, bearing):
    theta = math.radians(bearing)
    return (-speed * math.sin(theta), -speed * math.cos(theta))


def solve(
    head,
    wind,
    thickness=(39.0, 14.0),
    *,
    hours=48,
    interval=1800,
    bearings=False,
    observed=False,
    drag=None,
    geometry=None,
):
    cfg = tomllib.loads((REGION / "bosporus_2layer.toml").read_text())["exchange"]
    beds = [-60.0, -68.0, -68.0, -85.0, -85.0, -72.0, -55.0, -32.5, -45.0, -55.0]
    widths = [
        1700.0,
        1450.0,
        1350.0,
        720.0,
        880.0,
        1100.0,
        1300.0,
        1250.0,
        1800.0,
        2600.0,
    ]
    cells = [
        ([b, 0.0, 4.0], [w] * 3, [w, w - 2 * b, w + 2 * (4 - b)], 3100.0)
        for b, w in zip(beds, widths)
    ]
    angles = np.full(11, 180.0)
    if bearings:
        sites = tomllib.loads((REGION / "tidal.toml").read_text())["junctions"]
        path = np.array(
            [[s["lon"], s["lat"]] for s in sites if not s["id"].startswith("halic-")]
        )
        step = np.diff(path, axis=0) * [math.cos(math.radians(41.1)), 1.0]
        length = np.cumsum(np.linalg.norm(step, axis=1))
        seg = np.searchsorted(
            length, length[-1] * np.array([*range(1, 10), 0, 10]) / 10
        )
        angles = np.degrees(np.arctan2(*step[np.minimum(seg, len(step) - 1)].T)) % 360
    faces = [
        (i, i + 1, 3100.0, angles[i], i - 1, i + 1 if i < 8 else -1) for i in range(9)
    ]
    faces += [(-1, 0, 1550.0, angles[9], -1, 0), (9, -2, 1550.0, angles[10], 8, -1)]
    index = 3
    if geometry is not None:
        cells, faces, index = geometry
    if drag is None:
        drag = cfg["interfacial_drag"]
    blk = fdmr_py.Layered(
        cells,
        faces,
        2,
        layers=2,
        manning=0.024,
        interfacial=drag,
        entrainment=cfg["entrainment"],
        exchange=2e-6,
        courant=0.5,
    )
    blk.set_ri_damping(3.33, 0.0)
    blk.set_geometry_form_drag(True)
    sal = [cfg["black_sea_salinity_psu"], cfg["marmara_salinity_psu"]]
    blk.set_still(0.15, [-22.0], sal)
    zn, zs = (
        (-22.0, -22.0) if thickness is None else (head - thickness[0], -thickness[1])
    )
    # Endmember gradients reported by the Bosphorus field study
    # https://www.sciencedirect.com/science/article/pii/S0029801805002623
    # Apply these in the external pressure columns too. Outgoing water keeps
    # the interior donor salinity in the finite volume update.
    north, south = ([18.0, 33.0], [24.0, 38.0]) if observed else (sal, sal)
    bc = [("level", head, [zn], north), ("level", 0.0, [zs], south)]
    initial = np.asarray(blk.totals())
    net = np.zeros(2)
    samples = []
    exchanged = np.zeros(2)
    flags = 0
    for _ in range(hours * 3600 // interval):
        _, bad, ports = blk.advance(interval, bc, bc, wind, wind)
        flags += bad
        for vi, vo, si, so in ports:
            net += [vi - vo, si - so]
            exchanged += [vi + vo, si + so]
        q = blk.flows()[index]
        samples.append([q[0], -q[1]])
    residual = np.asarray(blk.totals()) - initial - net
    late = np.array(samples[-12 * 3600 // interval :])
    return dict(
        head_m=head,
        wind_east_north=wind,
        interface_z_m=[zn, zs],
        hours=hours,
        drag=drag,
        end_south_upper_north_lower=samples[-1],
        mean_last12h=late.mean(axis=0),
        fraction_counterflow=float(np.mean((late > 0).all(axis=1))),
        end_salinity=blk.salinities()[index + 1],
        unstable_cell_steps=flags,
        relative_water_salt_error=np.abs(residual) / np.maximum(exchanged, 1.0),
    )


def main():
    sw = wind_from(14, 225)
    result = {}
    for key, args in {
        "c150_calm": (0.30, (0.0, 0.0), None),
        "c150_east": (0.30, (14.0, 0.0), None),
        "wind_only": (0.30, sw, None),
        "profile": (0.30, (0.0, 0.0)),
        "profile_sw": (0.30, sw),
        "profile_ne": (0.30, wind_from(14, 45)),
        "head_15": (0.15, (0.0, 0.0)),
        "head_20": (0.20, (0.0, 0.0)),
        "head_25": (0.25, (0.0, 0.0)),
        "mapped": (0.30, (0.0, 0.0)),
        "mapped_sw": (0.30, sw),
        "mapped_ne": (0.30, wind_from(14, 45)),
        "mapped_week": (0.30, (0.0, 0.0)),
        "mapped_halfstep": (0.30, (0.0, 0.0)),
        "ends": (0.30, (0.0, 0.0)),
        "ends_sw": (0.30, sw),
        "ends_ne": (0.30, wind_from(14, 45)),
        "ends_week": (0.30, (0.0, 0.0)),
        "ends_halfstep": (0.30, (0.0, 0.0)),
        "ends_15": (0.15, (0.0, 0.0)),
        "ends_20": (0.20, (0.0, 0.0)),
        "ends_25": (0.25, (0.0, 0.0)),
    }.items():
        d = solve(
            *args,
            hours=168 if key.endswith("week") else 48,
            interval=900 if key.endswith("halfstep") else 1800,
            bearings=key.startswith(("mapped", "ends")),
            observed=key.startswith("ends"),
        )
        print(
            key,
            np.round(d["end_south_upper_north_lower"]),
            np.round(d["mean_last12h"]),
            d["unstable_cell_steps"],
            flush=True,
        )
        result[key] = d
    for drag in (0.001, 0.00022, 0.0001):
        for key, wind in (
            ("calm", (0.0, 0.0)),
            ("sw", sw),
            ("ne", wind_from(14, 45)),
            ("week", (0.0, 0.0)),
            ("halfstep", (0.0, 0.0)),
        ):
            result[f"{drag}_{key}"] = solve(
                0.30,
                wind,
                observed=True,
                bearings=True,
                drag=drag,
                hours=168 if key == "week" else 48,
                interval=900 if key == "halfstep" else 1800,
            )
    save("bosporus", result)


if __name__ == "__main__":
    main()
