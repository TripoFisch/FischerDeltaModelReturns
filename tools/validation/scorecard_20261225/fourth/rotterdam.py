"""Branch-aware, three-layer exchange on the Nieuwe Maas. Keep instrument data for scoring only."""

import json
import sys

import fdmr_py
import numpy as np
from bay_data import load
from collect import NL, rws
from fdmr_plugins.layered import sample_p1_profile
from lekhaven import DT, LEK, MOUTH, UPSTREAM, exchange
from lekhaven import gauge as historical
from maas import geometry
from stage import interpolate
from supplement import BLIND, CHECK
from support import ROOT, save, stats, utc
from vertical import fixed_areas, transfer

EXTRA = {**CHECK, "aug": "2022-08-12", "sep": "2022-09-04", "extra": "2025-07-05"}
BRB = "rotterdam.brienenoordbrug"


def gauge(p, site, depth=None):
    if p not in EXTRA and p not in BLIND and not (p == "oct" and site == BRB):
        return historical(p, site, depth)
    kind = "chloride" if depth else "water_level"
    return [
        (r.t, r.value)
        for r in rws.parse(load(p + site + kind), 1 if depth else 0.01, depth)
    ]


def stage(p, key):
    if p in EXTRA or p in BLIND:
        return gauge(p, key)
    return [(v.t, v.value) for v in rws.parse(load(p + key), 0.01)]


def network(branch):
    cells, j = geometry()
    dx = cells[0][-1]
    n = len(cells)
    faces = (
        [(-1, 0, dx / 2, 90.0, -1, 1)]
        + [(i, i + 1, dx, 90.0, i, i + 2 if i + 2 < n else -1) for i in range(n - 1)]
        + [(n - 1, -2, dx / 2, 90.0, n - 1, -1)]
    )
    if branch:
        # The western branch joins at the first two reaches' downstream end, 16.87 km from the mouth.
        point = int(16866 / dx)
        ch = next(
            r
            for r in json.loads((ROOT / "regions/rhine-meuse/tidal.json").read_bytes())[
                "channels"
            ]
            if r["id"] == "oude-maas-west"
        )
        nb = round(ch["length_m"] / dx)
        width = ch["length_m"] / nb
        f = len(faces)
        for i in range(nb):
            sec = min(ch["sections"], key=lambda s: abs(s["at_m"] - width * (i + 0.5)))
            cells.append((sec["z"], sec["w"], sec["p"], width))
            faces.append(
                (
                    n + i - 1 if i else point,
                    n + i,
                    width if i else (width + dx) / 2,
                    160.0,
                    f + i - 1 if i else -1,
                    f + i + 1,
                )
            )
        faces.append((n + nb - 1, -3, width / 2, 160.0, f + nb - 1, -1))
    return cells, faces, j


def run(p, name):
    branch = name not in ("control", "linked", "area", "quiet", "exchange")
    cells, faces, j = network(branch)
    owner, face = map(
        np.array, zip(*[(i, k) for k, f in enumerate(faces) for i in f[:2] if i >= 0])
    )
    incident = (
        (owner, face, np.bincount(owner))
        if name in ("junction", "dispersion")
        else None
    )
    if name != "control":
        i = len(geometry()[0]) - 1
        faces[i] = (*faces[i][:-1], i + 1)
    block = fdmr_py.Layered(
        cells,
        faces,
        3 if branch else 2,
        layers=3,
        manning=0.028,
        interfacial=1.4e-4,
        entrainment=1.5e-5,
        exchange=7.2e-6,
        instability_exchange=0.001,
        dispersion=220 if name == "dispersion" else 22,
    )
    block.set_transport_scheme("PortSplitMinmod")
    block.set_ri_damping(9.5, 3.0)
    block.set_geometry_form_drag(True)
    if name == "quiet":
        block.set_ri_braked_exchange(True)
    block.set_still(0.0, [-3.5, -8.5], [0.25, 4.0, 14.0])
    levels = gauge(p, MOUTH)
    t = levels[0][0] + np.arange(1441) * DT
    upstream = stage(p, UPSTREAM) if p == "dry" else gauge(p, UPSTREAM)
    q = [levels, upstream] + [gauge(p, MOUTH, z) for z in (-250, -450, -900)]
    if branch:
        q += [stage(p, "spijkenisse.oudemaas")]
    data = np.array([interpolate(x, t, 6000) for x in q])
    missing = np.isnan(data).sum(1)
    if max(missing) > 0.1 * len(t):
        return {"unavailable": "boundary gap", "missing": missing, "targets": len(t)}
    # For brief remaining outages, use one tidal period either side at the same phase.
    for row in data:
        original = row.copy()
        for i in np.flatnonzero(~np.isfinite(row)):
            other = [
                original[h]
                for h in (i - 75, i + 75)
                if 0 <= h < len(t) and np.isfinite(original[h])
            ]
            if not other:
                other = [
                    original[h]
                    for h in (i - 149, i + 149)
                    if 0 <= h < len(t) and np.isfinite(original[h])
                ]
            if not other:
                return {
                    "unavailable": "no tidal neighbour",
                    "missing": missing,
                    "targets": len(t),
                }
            row[i] = np.mean(other)
    assert np.all(np.isfinite(data))
    river = np.full(len(t), 0.16)
    if name in ("inlets", "column", "turbulent", "balance", "junction", "dispersion"):
        series = gauge(p, BRB, -250)
        if series:
            near = interpolate(series, t, 600)
            # Upper Brienenoordbrug is 10 river km upstream. Use the preceding tidal
            # minimum as a freshwater proxy, never propagate an incoming salt pulse twice.
            for i in range(len(t)):
                v = near[max(0, i - 74) : i + 1]
                if np.isfinite(v).any():
                    river[i] = np.nanmin(v) / 554
    target = fixed_areas(cells, (3.5, 8.5)) if name in ("column", "balance") else None
    if branch:
        side = interpolate(gauge(p, "spijkenisse.oudemaas.brug", -250), t, 600)
        dates = np.isfinite(side)

    def bc(k):
        a, b, *s = data[:, k]
        out = [
            ("level", a, [-4.0, -7.0], (np.array(s[:3]) / 554.0).tolist()),
            ("level", b, [-3.5, -6.75], [river[k]] * 3),
        ]
        if branch:
            # No depth profile is available in the 2022 side channel. Test the measured shallow sample
            # mixed over depth, or river background alone. Never use Lekhaven to fill an inlet.
            x = side[k] / 554 if dates[k] and name != "fresh" else river[k]
            out.append(("level", s[3], [-3.5, -6.75], [x] * 3))
        return out

    dock = np.array([0.25, 14.0])
    volumes = [1.25e6 * 6.5, 0.6e6 * 5]

    def total():
        return np.array(block.totals())[:2] + [sum(volumes), dock @ volumes]

    before = total()
    budget = np.zeros((len(bc(0)), 4))
    ebb = np.zeros(len(bc(0)))
    maximum = 0
    spin = 288
    flags = steps = 0
    heights = []
    profiles = []
    for k in range(1, len(t)):
        n, bad, ports = block.advance(DT, bc(k - 1), bc(k), (0.0, 0.0), (0.0, 0.0))
        budget += np.array(ports)[:, :4]
        flags += bad
        steps += n
        if k > spin:
            ebb += np.array(ports)[:, 0] - np.array(ports)[:, 1]
        if target is not None or name == "turbulent" or incident is not None:
            transfer(
                block,
                target,
                DT,
                diffusion=target is None or name == "balance",
                incident=incident,
            )
        a = block.areas()[j]
        s = list(block.salinities()[j])
        for i, l, tau, wt in [
            (0, 0, 12600, 0.5),
            (1, 0, 12600, 0.5),
            (2, 1, 18000, 1.0),
        ]:
            v = a[i] * cells[j][-1]
            if v <= 0:
                continue
            x = s[i]
            y = dock[l]
            s[i], dock[l] = exchange(x, y, v, volumes[l], wt * DT, tau)
            maximum = max(maximum, abs(v * (s[i] - x) + volumes[l] * (dock[l] - y)))
        block.set_cell(j, a, s)
        if k > spin:
            z = block.levels()
            heights.append(
                [
                    z[i][0]
                    for i in [int(10000 / cells[0][-1]), int(18400 / cells[0][-1])]
                ]
            )
            kwargs = (
                {}
                if name in ("control", "linked")
                else {"section_z": cells[j][0], "section_w": cells[j][1]}
            )
            profiles.append(
                [
                    554 * sample_p1_profile(z[j], s, depth, **kwargs)
                    for depth in (-2.5, -5.0, -7.0)
                ]
            )
    after = total()
    flux = budget.sum(0)
    residual = after - before - flux[::2] + flux[1::2]
    rel = abs(residual) / np.maximum(before + flux[::2], 1)
    if not np.all(rel < 1.0e-9):
        raise ValueError(("mass balance", rel))
    t = t[spin + 1 :]
    m = np.array(profiles)
    o = np.array([interpolate(gauge(p, LEK, z), t, 600) for z in (-250, -500, -700)]).T
    r = {s: stats(o[:, i], m[:, i]) for i, s in enumerate(("upper", "middle", "lower"))}
    r["gradient"] = stats(o[:, 2] - o[:, 0], m[:, 2] - m[:, 0])
    quality = {}
    if p in NL:
        for i, site in enumerate(["maassluis", "vlaardingen"]):
            quality[site] = stats(
                interpolate(stage(p, site), t, 600), np.array(heights)[:, i]
            )
    if branch and (~dates).any() and dates[spin + 1 :].sum() > 0:
        live = dates[spin + 1 :]
        quality["while_side_observed"] = {
            s: stats(o[live, i], m[live, i])
            for i, s in enumerate(("upper", "middle", "lower"))
        }
        quality["while_side_observed"]["gradient"] = stats(
            o[live, 2] - o[live, 0], m[live, 2] - m[live, 0]
        )
    return {
        "scores": r,
        "quality": quality,
        "missing": missing,
        "start": utc(t[0]),
        "end": utc(t[-1]),
        "mean_inward_flow": ebb / (len(t) * DT),
        "relative_error": rel,
        "side_missing": int((~dates).sum()) if branch else None,
        "max_dock_residual": maximum,
        "flags": flags,
        "substeps": steps,
    }


if __name__ == "__main__":
    for name in sys.argv[1:]:
        out = {}
        periods = dict(NL)
        if name in ("control", "junction", "dispersion"):
            periods.update(EXTRA)
        elif name in ("column", "balance", "inlets", "turbulent"):
            periods.update({k: v for k, v in EXTRA.items() if k not in CHECK})
        for p in periods:
            z = out[p] = run(p, name)
            print(
                name,
                p,
                [(k, round(x["rmse"])) for k, x in z.get("scores", {}).items()],
                z.get("mean_inward_flow"),
                flush=True,
            )
        save("maas_" + name, out)
