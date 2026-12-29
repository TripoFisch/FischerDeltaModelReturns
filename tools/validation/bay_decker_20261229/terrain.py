"""Check directed reaches, mapped exposures, end flows and operating gates."""

import os
import sys
from pathlib import Path

import h5py
import numpy as np
import rasterio
from fdmr_plugins.dsm2 import network
from flow_truth import TRANSFORM, channels
from sensor import stage
from shapely.geometry import Point

from decker_io import HOME, ROOT, save, sha, solve_start

ARMS = (432, 433, 434, 494, 495)
PINS = {
    "old": (-121.738924, 38.084272),
    "register": (-121.7388746, 38.08428584),
    "displaced": (-121.73912, 38.08406),
}


def locations():
    """Survey each pin from scratch. The line length and modeled metres differ."""
    terrain = ROOT / "input/dem.zip"
    assert (
        sha(terrain)
        == "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
    )
    axes = channels()
    meta, line = axes[495]
    out = {}
    with rasterio.open("zip://" + str(terrain) + "!dem_delta_10m_20250312.tif") as dem:
        assert dem.crs.to_epsg() == 26910
        for label, ll in PINS.items():
            p = Point(TRANSFORM(*ll))
            z = float(next(dem.sample([p.coords[0]]))[0])
            nearest = min(axes, key=lambda j: axes[j][1].distance(p))
            f = line.project(p, normalized=True)
            out[label] = {
                "lon_lat": ll,
                "bed_navd88_m": z,
                "nearest": nearest,
                "axis_m": line.distance(p),
                "x_m": f * meta["end_m"],
                "to_mouth_m": (1 - f) * meta["end_m"],
                "on_left": line.offset_curve(1).distance(p) < line.distance(p),
            }
            assert abs(z) < 100
    for key in ("register", "old"):
        assert out[key]["nearest"] == 495 and out[key]["on_left"]
    return {"pins": out, "reaches": {k: axes[k][0] for k in ARMS}}


def inventory(pkg):
    net, _ = network.read(pkg, 100, 4)
    with h5py.File(pkg) as file:
        loc = file["hydro/input/gate"]
        nodes = {
            s["name"].decode(): int(s["to_node"])
            for s in loc
            if s["from_identifier"].lower() == b"decker_island"
        }
        gates = {
            r["gate_name"].decode(): {
                "node": nodes[r["gate_name"].decode()],
                "width_ft": r["width"],
                "sill_ft": r["elev"],
                "nominal": r["default_op"].decode(),
                "coefficient_in": r["cf_from_node"],
                "coefficient_out": r["cf_to_node"],
            }
            for r in file["hydro/input/gate_weir_device"]
            if r["gate_name"].decode() in nodes
        }
    assert set(nodes.values()) == {414, 416}
    p = net.pool_names.index("decker_island")
    table, entries, _ = net.pools[p]
    assert [net.node_ids[n] for n, *_ in entries] == [414, 416]
    return net, {
        "weirs": gates,
        "area_table_m_m2": list(zip(*table)),
        "h5_sha256": sha(pkg),
    }


def summary(x):
    return {"min": x.min(), "median": np.median(x), "max": x.max()}


def signs(q):
    above = q > 1e-6
    below = q < -1e-6
    nz = q[above | below]
    return dict(
        **summary(q),
        positive=above.sum(),
        negative=below.sum(),
        slack=len(q) - len(nz),
        reversals=(nz[1:] * nz[:-1] < 0).sum(),
    )


def measure(c):
    path = "nov19-frozen/20261119T1200Z-asof" if c == "nov19" else "frozen-20261204/run"
    net, controls = inventory(Path(os.environ["POOL"]) / path / "output/hist_fc_mss.h5")
    (w, _, g, issue, last, _, clock, *_), _, _obs, _ = solve_start(c)
    k = g.channel_ids.index(495)
    assert g.dt == 300
    reaches = {j: g.channel_ids.index(j) for j in ARMS}
    ports = [
        (j, g.node_ids[n])
        for j, (p, n) in enumerate(g.net.openings)
        if g.pool_names[p] == "decker_island"
    ]
    assert [n for j, n in ports] == [414, 416]
    p = g.pool_names.index("decker_island")
    assert not (g.qext_pool & (g.qext_at == p)).any()
    period = slice(issue + 1, last + 1)
    v = w.pool_volume[issue : last + 1, p].astype(float)
    q = w.opening_flow[period][:, [j for j, _ in ports]].astype(float)
    assert v.min() > 0
    diff = np.diff(v) - g.dt * q.sum(axis=1)
    z = stage(net, 495, w.volume[issue : last + 1, k])
    meta = locations()
    for name, r in meta["pins"].items():
        r["wet"] = int((z > r["bed_navd88_m"]).sum())
    for name in ("old", "register"):
        assert meta["pins"][name]["wet"] == len(z)
    end = {}
    for j, index in reaches.items():
        r = meta["reaches"][j]
        assert (r["up"], r["down"]) == (
            g.node_ids[g.net.up[index]],
            g.node_ids[g.net.down[index]],
        )
        end[j] = [signs(f) for f in w.flow[period, index].T.astype(float)]

    def contributors(node):
        ids = []
        series = []
        for j, (a, b) in enumerate(zip(g.net.up, g.net.down)):
            for n, factor, side in ((a, -1, 0), (b, 1, 1)):
                if g.node_ids[n] == node:
                    ids.append(str(g.channel_ids[j]))
                    series.append(w.flow[period, j, side] * factor)
        for j, n in ports:
            if n == node:
                ids.append("weir")
                series.append(-w.opening_flow[period, j])
        raw = np.array(series, float).T
        incoming = np.maximum(0, raw)
        shares = incoming / np.maximum(1e-9, incoming.sum(1))[:, None]
        return {
            "sources": ids,
            "incoming_m3": (incoming.sum(0) * g.dt).tolist(),
            "competitive": int(((shares >= 0.1).sum(1) >= 2).sum()),
            "no_channel_source": int((incoming.sum(1) <= 1e-9).sum()),
            "external_node_ports": int(
                (~g.qext_pool & (g.qext_at == g.node_ids.index(node))).sum()
            ),
        }

    np.savez_compressed(
        HOME / f"{c}-stage.npz", t=clock[issue : last + 1], stage=z, q=q, v=v
    )
    result = dict(
        **meta,
        **controls,
        samples=len(z),
        n_steps=len(q),
        origin=clock[issue],
        level_m=summary(z),
        above_one_m=int((z > 1).sum()),
        below_zero_m=int((z < 0).sum()),
        pool_m3=summary(v),
        openings_m3s=[signs(a) for a in q.T],
        opposite=int((q.prod(1) < 0).sum()),
        no_flow=int((np.abs(q).max(1) < 1e-6).sum()),
        abs_step_closure_m3=summary(abs(diff)),
        signed_m3=diff.sum(),
        ends_m3s=end,
        nodes={n: contributors(n) for n in (414, 416, 353)},
    )
    save(c + "-inventory.json", result)
    print(c, summary(z), result["opposite"], result["abs_step_closure_m3"], flush=True)


if __name__ == "__main__":
    for case in sys.argv[1:]:
        measure(case)
