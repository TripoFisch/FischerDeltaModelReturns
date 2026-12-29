"""Strict checks of the finite-element pressure equation and native steady limit."""

import json
import tomllib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from fdmr_plugins.fvcom import correct, mesh
from prism_balance import F38, M2, G
from prism_mesh import checksum

from native_grid import REGION, WORK, save
from native_wave import NativeWave


def channel(n, width=1800.0, length=22000.0, depth=8.0):
    across = 5
    a = np.arange(n + 1)
    b = np.arange(across + 1)
    x, y = np.meshgrid(a * length / n, b * width / across, indexing="ij")
    node = np.arange(x.size).reshape(x.shape)
    corners = [
        v.ravel() for v in (node[:-1, :-1], node[1:, :-1], node[1:, 1:], node[:-1, 1:])
    ]
    l, r, t, s = corners
    tri = np.vstack([np.c_[l, r, t], np.c_[t, s, l]])
    edges = {
        k: np.column_stack([node[i, :-1], node[i, 1:]]).tolist()
        for k, i in (("open", 0), ("delta", -1))
    }
    cfg = SimpleNamespace(
        x=x.ravel(), y=y.ravel(), tri=tri, depth=np.full(x.size, depth)
    )
    return cfg, edges


def identity(c, edges):
    wave = NativeWave(c, edges, potential=True)
    solution = wave.solve(0.0, level=0.0, source=1.0)
    original = np.stack(correct.unit_outflow(c, edges["delta"], edges["open"]), axis=1)
    error = float(np.max(abs(original - solution.nodal)) / np.max(abs(original)))
    assert error < 1.0e-5, error
    close = abs(solution.reaction.sum() + 1.0)
    assert close < 1.0e-6
    return {
        "peak_velocity_relative_error": error,
        "net_residual_m3s": float(close),
        "budget": solution.budget,
    }


def check_waves():
    tests = {}
    for label, speed, closed in (("standing", 0.5, True), ("outgoing", 0.0, False)):
        rows = {}
        for n in (40, 80):
            c, edges = channel(n)
            wave = NativeWave(c, edges, rotation=0.0, speed=speed, closed=closed)
            result = wave.solve(M2)
            h = c.depth[0]
            L = max(c.x)
            k = np.sqrt((M2**2 - 1j * M2 * wave.rate[0]) / (G * h))
            exact = (
                np.cos(k * (L - c.x)) / np.cos(k * L)
                if closed
                else np.exp(-1j * k * c.x)
            )
            diff = np.abs(result.eta - exact)
            rows[str(n)] = {
                "max": float(max(diff)),
                "rms": float(np.sqrt(np.mean(diff**2))),
                "balance": result.budget,
            }
        assert rows["80"]["rms"] <= rows["40"]["rms"] and rows["80"]["max"] < 0.01, rows
        tests[label] = rows
    return tests


def synthetic():
    c, edges = channel(16)
    results = {"waves": check_waves(), "uniform": identity(c, edges)}
    c.depth[[13, 15, 16]] = -1.0
    results["two_wet"] = identity(c, edges)
    a = NativeWave(c, edges)
    partial = (c.depth[a.tri] > 0.0).sum(1) == 2
    assert partial.sum() > 0 and np.all(a.f[partial] == 0.0) and a.suppressed.sum() > 0
    test = a.solve(M2)
    results["partial"] = {
        "two_wet": int(partial.sum()),
        "excluded": int(a.suppressed.sum()),
        "wave": test.budget,
    }
    c.depth[(c.x >= 8000) & (c.x <= 11000)] = -2.0
    try:
        NativeWave(c, edges)
    except AssertionError:
        results["unlinked_join_rejected"] = True
    else:
        raise AssertionError("disconnected injection survived")
    return results


def native(name="active"):
    cfg = tomllib.loads((REGION / "bay.toml").read_text())["mesh"]
    baseline = json.loads(Path("mesh-audit.json").read_bytes())["cases"][name]
    path = WORK / (name + ".npz")
    assert baseline["usable"] and checksum(path) == baseline["cache_sha256"]
    c = mesh.Coarse.load(path)
    edges = mesh.classify(c, cfg["open_sea"], cfg["handoffs"])
    return c, edges, baseline


def probe(sol, site):
    weights = np.array(site["weights"])
    indices = site["node_ids"]
    return weights @ sol.eta[indices], weights @ sol.nodal[indices]


def check_native():
    c, edges, meta = native()
    result = {"native": identity(c, edges)}
    for name, rate in (("drag", 0.0), ("rotation", F38), ("reversed", -F38)):
        mod = NativeWave(c, edges, rotation=rate, closed=True)
        fit = mod.solve(0.0, level=0.0, source=1.0)
        assert abs(fit.reaction.sum() + 1) < 1.0e-6
        points = {}
        for code, item in meta["sites"].items():
            if not item["accepted"]:
                points[code] = {"unsupported": "not at an eligible triangle"}
                continue
            if not mod.live[
                np.array(item["node_ids"])[np.array(item["weights"]) > 1.0e-8]
            ].all():
                points[code] = {"unsupported": "no continuous water connection"}
                continue
            z, v = probe(fit, item)
            points[code] = {
                "reference_head_m_per_1000": float(z.real * 1000),
                "projected_xy_ms_per_1000": (v.real * 1000).tolist(),
            }
        result[name] = {
            "supported_nodes": int(mod.live.sum()),
            "unsupported_nodes": len(c.x) - int(mod.live.sum()),
            "suppressed_triangles": int(mod.suppressed.sum()),
            "hydraulic_vertices": int(len(mod.free) + len(mod.fixed)),
            "area_m2": float(mod.area.sum()),
            "area_without_ocean_path_m2": float(mod.cap[~mod.live].sum()),
            "positive_prism_m3": float(mod.volume.sum()),
            "sites": points,
            "budget": fit.budget,
            "max_level_m_per_1000": float(fit.eta.real.max() * 1000),
            "peak_speed_ms_per_1000": float(abs(fit.nodal).max() * 1000),
        }
        print(name, result[name]["budget"]["errors"])
    return result


if __name__ == "__main__":
    summary = synthetic()
    save("analytic", summary)
    print(
        "analytic",
        summary["waves"]["standing"]["80"]["rms"],
        summary["waves"]["outgoing"]["80"]["rms"],
    )
    save("steady", check_native())
