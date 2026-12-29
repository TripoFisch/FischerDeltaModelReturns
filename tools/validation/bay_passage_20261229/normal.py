"""Exercise the unchanged Bay current correction under three reopened passages."""

from types import SimpleNamespace

import numpy as np
from fdmr_plugins.fvcom.correct import match_crossings
from fdmr_plugins.fvcom.flux import edge_flux, edge_normals

from mouth_grid import MESHES, ROUTES, array, freeze, keep, read, save


def model(meta, name):
    z = array("interface_" + name, meta["private"])
    return SimpleNamespace(**z)


def near_index(z, pt):
    x, y = pt
    return np.argmin((z.x - x) ** 2 + (z.y - y) ** 2)


def v_at(z, contact, velocity):
    f = contact["mesh"]
    normals = np.array(f["normal"])
    weights = np.array(f["weights"])
    b = velocity[:, z.tri[f["cell"]]] @ normals
    return b @ weights


def cross_section(z, contact, velocity, q):
    # Orient positive in the direction demanded by the hydraulic input.
    f = contact["mesh"]
    sign = -np.sign(q)
    nodal = velocity[:, f["nodes"]] @ np.asarray(f["normal"])
    signed = nodal * sign[:, None]
    zero = np.abs(q) < 1.0e-9
    reverse = (signed < 0.0).all(1).astype(float)
    different = signed.min(1) < 0
    mixed = different & (signed.max(1) > 0.0)
    reverse[mixed] = -signed[mixed].min(1) / np.ptp(signed[mixed], axis=1)
    # Integrate the opposing and aligned parts exactly for linear u and h,
    # as a diagnostic distinct from the solver's midpoint depth rule.
    ix = (signed[:, 0] > signed[:, 1]).astype(int)
    depth = z.depth[np.array(f["nodes"])]
    assert np.all(depth > 0)
    h0, h1 = depth[ix], depth[1 - ix]
    mag = -signed.min(1)
    oppose = 0.5 * f["width"] * reverse * mag * (h0 + (h1 - h0) * reverse / 3.0)
    delta = f["width"] * (signed[:, 1] - signed[:, 0]) * (depth[1] - depth[0]) / 12.0
    expected = abs(q) / f["section"]
    launch = sign * v_at(z, contact, velocity)
    passing = ~zero
    if not passing.any():
        return {"support": 0}
    return {
        "support": int(passing.sum()),
        "worst_reverse_length_fraction": float(reverse.max()),
        "wrong_launch_sign": int((launch[passing] <= 0).sum()),
        "maximum_opposing_m3s": float(oppose.max()),
        "linear_product_difference_m3s": float(np.max(abs(delta))),
        "max_expected_speed": float(np.max(expected)),
        "max_abs_end_normal": float(np.max(abs(signed))),
        "worst_midpoint_error": float(abs(signed.mean(1) - expected).max()),
        "launch_multiplier": np.quantile(
            launch[passing] / expected[passing], [0, 0.5, 1]
        ).tolist(),
    }


def vectorized(z, metadata, count):
    identity = np.array(z.cc)
    n0 = metadata["baseline"]
    ts = np.arange(25, dtype=np.int64) * 3600 + z.t[0]
    picks = np.searchsorted(z.t, ts)
    assert np.array_equal(z.t[picks], ts)
    series = z.q[picks].copy()
    assert np.isfinite(series).all()
    pulse = np.zeros((6, len(identity)))
    for i, k in enumerate(ROUTES):
        path = metadata["routes"][k]
        a, b = (f["mesh"]["section"] for f in path["ends"])
        j = n0 + 2 * i
        v = 0.25 * min(a, b)
        assert v > 0
        pulse[2 * i : 2 * i + 2, j : j + 2] = [[-v, v], [v, -v]]
    if count == "previous":
        return ts, series[:, :n0], identity[:n0], z.join[:-6]
    if count == "isolated":
        # The pulses are independent stationary forcings of the linear operator.
        return ts[:6], pulse, identity, z.join
    if count == "replay":
        return ts, series, identity, z.join
    if count == "fallback":
        series[:, :n0] = 0.0
        return ts, series, identity, z.join
    raise ValueError(count)


def exercise(z, metadata, mode):
    ts, flow, centers, edges = vectorized(z, metadata, mode)
    empty = {
        label: np.zeros(len(z.x), dtype=np.float32) for label in ("u", "v", "level")
    }
    fields = {epoch: empty.copy() for epoch in ts}
    try:
        result = match_crossings(
            z, edges.tolist(), z.sea.tolist(), centers, fields, ts, ts, flow
        )
    except ValueError as e:
        return {"success": False, "error": str(e)}, None
    assert np.array_equal(result["active"], np.arange(len(centers)))
    assert np.array_equal(result["seg"], z.owner[: len(edges)])
    assert np.array_equal(result["target"], flow)
    corrected = result["data"]
    vel = np.stack(
        [np.column_stack((corrected[t]["u"], corrected[t]["v"])) for t in ts]
    )
    assert vel.dtype == np.float32
    check = vel.astype(float)
    en = edge_normals(z, edges.tolist())
    after = np.stack(
        [
            np.bincount(
                result["seg"], -edge_flux(z, en, x[:, 0], x[:, 1], empty["level"])
            )
            for x in check
        ]
    )
    residual = abs(after - flow)
    old = residual[:, : metadata["baseline"]]
    tol = 0.0001 + 1.0e-5 * abs(flow)
    crest = np.hypot(vel[:, :, 0], vel[:, :, 1])
    hour, node = np.unravel_index(np.argmax(crest), crest.shape)
    on_shore = bool(node in edges or node in z.sea)
    dist = np.hypot(z.x[node] - z.cc[:, 0], z.y[node] - z.cc[:, 1])
    c = int(np.argmin(dist))
    summary = {
        "success": True,
        "steps": len(ts),
        "active": len(centers),
        "max_absolute_error": float(residual.max()),
        "max_legacy_error": float(old.max()),
        "tolerance_failures": int((residual > tol).sum()),
        "max_speed": float(crest.max()),
        "at": {
            "node": int(node),
            "hour": int(hour),
            "on_join_or_sea": on_shore,
            "nearest": c,
            "distance_m": float(dist[c]),
        },
        "normal": {},
    }
    if mode != "previous":
        for k in ROUTES:
            for j, site in enumerate(metadata["routes"][k]["ends"]):
                tag = k + "_" + str(j)
                summary["normal"][tag] = cross_section(
                    z, site, check, flow[:, site["index"]]
                )
    return summary, {"velocity": vel, "target": flow, "achieved": after, "time": ts}


def main():
    identity = freeze("normal")
    src = read("interfaces")
    result = {"identity": identity, "meshes": {}}
    for name in MESHES:
        meta = src["meshes"][name]
        grid = model(meta, name)
        stats = result["meshes"][name] = {}
        old = None
        for mode in ("previous", "isolated", "replay", "fallback"):
            if mode == "fallback" and stats["replay"]["success"]:
                continue
            chart, arrays = exercise(grid, meta, mode)
            stats[mode] = chart
            if arrays is None:
                print(name, mode, "failed", chart["error"], flush=True)
                continue
            if mode == "previous":
                old = arrays["achieved"]
            if mode == "replay" and old is not None:
                chart["legacy_change_m3s"] = float(
                    abs(old - arrays["achieved"][:, : meta["baseline"]]).max()
                )
            chart["private"] = keep("current_" + name + "_" + mode, **arrays)
            signs = [
                v["wrong_launch_sign"] for v in chart["normal"].values() if v["support"]
            ]
            limits = [
                v["worst_reverse_length_fraction"]
                for v in chart["normal"].values()
                if v["support"]
            ]
            print(
                name,
                mode,
                round(chart["max_speed"], 3),
                round(chart["max_absolute_error"], 7),
                chart["tolerance_failures"],
                sum(signs),
                round(max(limits, default=0.0), 4),
                flush=True,
            )
    save("normal", result)


if __name__ == "__main__":
    main()
