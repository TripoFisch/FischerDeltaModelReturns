"""Diagnose the January intrusion with explicit side storage and a connected Oude Maas."""

import json
import sys
from pathlib import Path

import fdmr_py
import numpy as np
import rotterdam as previous
from lekhaven import exchange
from rotterdam import (
    BRB,
    DT,
    LEK,
    MOUTH,
    NL,
    UPSTREAM,
    gauge,
    geometry,
    interpolate,
    network,
    sample_p1_profile,
    stage,
)
from support import ROOT, save, stats, utc
from vertical import transfer

CORE = ["jan25", "pia", "oct", "late", "extra", "autumn", "sep24"]
OLD = Path(__file__).resolve().parents[1] / "fourth" / "evidence"
NATIVE = fdmr_py.Layered


def storage(cells, faces, j, kind):
    """Closed lateral reaches using pool areas and beds from the regional hydraulic inventory."""
    pools = json.loads((ROOT / "regions/rhine-meuse/tidal.json").read_bytes())["pools"]
    dx = cells[0][-1]
    anchors = {"botlek-harbours": int(16866 / dx), "city-harbours": int(25323 / dx)}
    extra = 0
    for p in pools:
        if p["id"] not in anchors:
            continue
        node = anchors[p["id"]]
        if kind == "single" and p["id"] == "botlek-harbours":
            continue
        branches = 3 if kind in ("spread", "fans") else 1
        for k in range(branches):
            area = p["area_m2"] / branches
            # Equivalent square harbours. Divide the run into cells of comparable
            # spacing and retain exactly the mapped plan area and water depth.
            width = np.sqrt(area)
            count = max(1, round(width / dx))
            length = width / count
            bed = p["bed"]
            a = node + (k - 1) * 3 if branches == 3 else node
            for i in range(count):
                b = len(cells)
                f = len(faces)
                cells.append(
                    (
                        [bed, 0.0, 5.0],
                        [width] * 3,
                        [width, width - 2 * bed, width + 2 * (5 - bed)],
                        length,
                    )
                )
                faces.append(
                    (
                        a,
                        b,
                        (dx + length) / 2 if i == 0 else length,
                        180.0,
                        f - 1 if i else -1,
                        f + 1 if i + 1 < count else -1,
                    )
                )
                extra += length * width
                a = b
    return extra


def forcing(p, t):
    src = (
        [gauge(p, MOUTH), gauge(p, UPSTREAM)]
        + [gauge(p, MOUTH, z) for z in (-250, -450, -900)]
        + [stage(p, "spijkenisse.oudemaas")]
    )
    a = np.array([interpolate(x, t, 6000) for x in src])
    gaps = np.isnan(a).sum(1)
    if max(gaps) > 0.1 * len(t):
        raise ValueError(("coverage", gaps))
    for row in a:
        original = row.copy()
        for i in np.flatnonzero(~np.isfinite(row)):
            for dt in (75, 149):
                valid = [
                    original[k]
                    for k in (i - dt, i + dt)
                    if 0 <= k < len(t) and np.isfinite(original[k])
                ]
                if valid:
                    row[i] = np.mean(valid)
                    break
    assert np.all(np.isfinite(a))
    br = interpolate(gauge(p, BRB, -250), t, 600)
    fresh = np.full(len(t), 0.16 * 554)
    for i in range(len(t)):
        v = br[max(0, i - 74) : i + 1]
        if np.isfinite(v).any():
            fresh[i] = np.nanmin(v)
    side = interpolate(gauge(p, "spijkenisse.oudemaas.brug", -250), t, 600)
    nside = int(np.isnan(side).sum())
    side = np.where(np.isfinite(side), side, fresh)
    return a, fresh, side, gaps, nside


def simulate(p, method):
    cells, faces, j = network(True)
    last = len(geometry()[0]) - 1
    faces[last] = (*faces[last][:-1], last + 1)
    if method not in (
        "prior",
        "pools",
        "spread",
        "bottom",
        "native",
        "fresh",
        "fans",
        "local",
        "single",
    ):
        raise ValueError(method)
    basin = method != "prior"
    area = storage(cells, faces, j, method) if basin else 0.0
    owners, indices = map(
        np.array, zip(*[(c, i) for i, f in enumerate(faces) for c in f[:2] if c >= 0])
    )
    incident = owners, indices, np.bincount(owners)
    t = gauge(p, MOUTH)[0][0] + np.arange(1441) * DT
    levels, fresh, side, gaps, nside = forcing(p, t)

    def bc(i):
        a, b, u, m, d, g = levels[:, i]
        return [
            ("level", a, [-4.0, -7.0], [u / 554, m / 554, d / 554]),
            ("level", b, [-3.5, -6.75], [fresh[i] / 554] * 3),
            ("level", g, [-3.5, -6.75], [side[i] / 554] * 3),
        ]

    block = NATIVE(
        cells,
        faces,
        3,
        layers=3,
        manning=0.028,
        interfacial=1.4e-4,
        entrainment=1.5e-5,
        exchange=7.2e-6,
        instability_exchange=0.001,
        dispersion=220.0,
    )
    block.set_transport_scheme("PortSplitMinmod")
    block.set_ri_damping(9.5, 3.0)
    block.set_geometry_form_drag(True)
    block.set_still(0.0, [-3.5, -8.5], [0.25, 4.0, 14.0])
    if method in ("fresh", "fans", "local", "single"):
        # Initial basin water should have the river background, not a 14 PSU
        # deep slot extending into every impounded volume. For the full-channel
        # trial start all cells at the measured river background.
        branch_end = len(network(True)[0])
        for q, areas in enumerate(block.areas()):
            if q >= branch_end or method == "fresh":
                block.set_cell(q, areas, [fresh[0] / 554] * 3)
    # The old salt-only pocket is replaced by dynamic volumes, never counted twice.
    dock = np.array([0.25, 14.0])
    volumes = [1.25e6 * 6.5, 0.6e6 * 5] if not basin else [0.0, 0.0]

    def total():
        return np.asarray(block.totals())[:2] + [sum(volumes), dock @ volumes]

    before = total()
    budget = np.zeros((3, 4))
    spin = 288
    flow = np.zeros(3)
    values = []
    heads = []
    diagnostics = []
    for k in range(1, len(t)):
        _, _, ports = block.advance(DT, bc(k - 1), bc(k), (0.0, 0.0), (0.0, 0.0))
        budget += np.asarray(ports)[:, :4]
        if method != "native":
            transfer(
                block,
                None,
                DT,
                diffusion=True,
                incident=incident,
                bed_only=method == "bottom",
            )
        a = block.areas()[j]
        s = list(block.salinities()[j])
        if not basin:
            for i, l, tau, w in (
                (0, 0, 12600, 0.5),
                (1, 0, 12600, 0.5),
                (2, 1, 18000, 1.0),
            ):
                v = a[i] * cells[j][-1]
                if v > 0:
                    s[i], dock[l] = exchange(s[i], dock[l], v, volumes[l], w * DT, tau)
            block.set_cell(j, a, s)
        if k > spin:
            flow += np.asarray(ports)[:, 0] - np.asarray(ports)[:, 1]
            z = block.levels()
            heads.append([z[int(l / cells[0][-1])][0] for l in (10000, 18400)])
            values.append(
                [
                    554
                    * sample_p1_profile(
                        z[j], s, h, section_z=cells[j][0], section_w=cells[j][1]
                    )
                    for h in (-2.5, -5.0, -7.0)
                ]
            )
            diagnostics.append([z[j][1], z[j][2], *s])
    flux = budget.sum(0)
    rel = abs(total() - before - flux[::2] + flux[1::2]) / np.maximum(
        before + flux[::2], 1
    )
    assert max(rel) < 1e-9
    t = t[spin + 1 :]
    m = np.asarray(values)
    obs = np.column_stack(
        [interpolate(gauge(p, LEK, z), t, 600) for z in (-250, -500, -700)]
    )
    out = {
        s: stats(obs[:, i], m[:, i]) for i, s in enumerate(("upper", "middle", "lower"))
    }
    out["gradient"] = stats(obs[:, 2] - obs[:, 0], m[:, 2] - m[:, 0])
    assert min(x["n"] for x in out.values()) >= 0.9 * len(t)
    stage_scores = {}
    if p in NL:
        for i, site in enumerate(("maassluis", "vlaardingen")):
            stage_scores[site] = stats(
                interpolate(stage(p, site), t, 600), np.asarray(heads)[:, i]
            )
    di = np.asarray(diagnostics)
    return {
        "scores": out,
        "stages": stage_scores,
        "side_area": area,
        "missing": gaps,
        "side_missing": nside,
        "relative_error": rel,
        "start": utc(t[0]),
        "end": utc(t[-1]),
        "mean_flux": flow / (DT * len(t)),
        "mean_interfaces": di[:, :2].mean(0),
        "top_layer_fraction": float((di[:, 0] < -2.5).mean()),
        "bottom_layer_fraction": float((di[:, 1] > -7).mean()),
        "daily_maxima": np.max(m.reshape(-1, 144, 3), axis=1),
        "observed_maxima": np.nanmax(obs.reshape(-1, 144, 3), axis=1),
    }


def main(method, periods):
    result = {}
    for p in periods:
        if method == "control":
            r = previous.run(p, "control")
        else:
            r = simulate(p, method)
        print(method, p, [round(x["rmse"]) for x in r["scores"].values()], flush=True)
        result[p] = r
        save("nl_" + method, result)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or CORE)
