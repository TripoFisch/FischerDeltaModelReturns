"""Verify the saved changes, scalar proxies and the volume held for a single tide."""

import argparse
from pathlib import Path

import numpy as np
from archive_flow import base, fallback, fixtures, identity, package
from face import div
from graph import WetGraph
from native import require
from reach_storage import transient_plan
from route import check, ratios

from audit import save, sha, stat


def field_calculation(g, v, branches, value):
    """Each sign has a resolved, flux-weighted mean on that face."""
    mass = getattr(v, value)
    concentration = div(mass, v.q)
    changed = concentration * branches
    require(np.isfinite(changed).all(), "bad scalar")
    return changed


def chamber(g, stage):
    """Hold the displaced local surface parcel and return its own scalar."""
    dt = np.full(len(stage), 3600.0)
    dt[[0, -1]] *= 0.5
    use = np.flatnonzero(abs(stage).max(0) > 0)
    volume = np.cumsum(dt[:, None] * stage[:, use], axis=0)
    # The extra water layer has uniform thickness, giving equal vertex weights.
    resident = g.bay.quality[:, :, g.bay.mesh.tri[use]].mean(3)
    stored = np.zeros_like(resident)
    for i in range(len(stage)):
        if i:
            stored[i] = stored[i - 1]
        adding = stage[i, use] > 0
        draining = stage[i, use] < 0
        if adding.any():
            stored[i][:, adding] += resident[i][:, adding] * (dt[i] * stage[i, use][adding])
        if draining.any():
            require(i > 0 and np.all(volume[i - 1, draining] > 0), "unsupported delayed scalar")
            ratio = volume[i, draining] / volume[i - 1, draining]
            stored[i][:, draining] *= ratio
    require(np.max(abs(stored[-1])) < 1e-7 and volume.min() > -1e-8, "unrepaid scalar")
    derivative = np.diff(stored, axis=0, prepend=np.zeros_like(stored[:1])) / dt[:, None, None]
    return use, derivative, stored


def scalar(g, x, z, inlet, c, f, i, j, key, held):
    # The network supplies incoming water. The Bay supplies its outgoing water.
    incoming = (
        c[:, 0] * g.case.delta[i, g.case.ids, j]
        - div(getattr(inlet, key)[:, 1], inlet.q[:, 1]) * c[:, 1]
    )
    injection = np.bincount(g.inlet.owner, weights=incoming, minlength=g.count)
    delta = field_calculation(g, x, f, key)
    opposite = field_calculation(g, z, f[g.pair], key)
    delta[g.pair, 1] = opposite[:, 1]
    transported = delta.sum(1)
    source = injection - g.B @ transported
    use, derivative, _ = held
    source[use] -= derivative[i, j]
    ocean = float(transported[g.open].sum())
    storage = float(derivative[i, j].sum())
    closure = source.sum() - injection.sum() + ocean + storage
    # This is an impulse diagnostic. There is no scalar integration or mixing here.
    return {
        "inlet": float(injection.sum()),
        "ocean": ocean,
        "stored": storage,
        "net_tendency": float(source.sum()),
        "peak_tendency": float(abs(source).max()),
        "balance_error": float(closure),
        "coast": float(transported[g.pair].sum()),
    }


def profile_audit(g, x, z, h, c, t, events):
    primary = ratios(x, t, events)
    receiving = ratios(z, t[g.pair])
    # Check each exposed direction and scalar independently. A whole-profile
    # tide exchange swaps the original sign labels while retaining its shape.
    for grid, r in ((x, primary), (z, receiving), (h, 1.0 + div(c, h.q))):
        require(np.all(r != 0) and np.isfinite(r).all(), "unsupported turn")
        for value in (grid.salt, grid.temp):
            old = div(value, grid.q)
            new = div(value * r, grid.q * r)
            require(np.max(abs(new - old)) < 1.0e-7, "conditional tracer mismatch")
    dry = x.h.max(1) <= 0
    require(not np.any(t[dry] != 0), "dry flux")
    return int(dry.sum())


def run(source, folder, dest):
    g = WetGraph(source)
    signature = identity(g)
    payload = package(g, folder)
    with dest.open("xb") as w:
        w.write(payload)
    md = sha(payload)
    expected = base(g)
    raw = dest.read_bytes()
    checks = fixtures(raw, expected, md, g)
    tables = fallback(raw, md, expected, g.n_edge, g.bay.state)
    require(tables is not g.bay.state and not tables.flags.writeable, "unverified candidate")
    stage, permit, _, _evidence = transient_plan(g)
    held = chamber(g, stage)
    water = []
    data = {"salt": [], "temp": []}
    dries = 0
    for i, r in enumerate(tables):
        x, z, h, c, b = g.read(i)
        t = r.astype(float)
        dry = profile_audit(g, x, z, h, c, t, permit[i])
        dries += dry
        row = check(g, x, z, h, c, b - stage[i], t, permit[i])
        require(
            row["cell_max"] < 0.01
            and abs(row["missing_ocean_m3_s"]) < 0.01
            and abs(row["missing_seam_m3_s"]) < 0.01
            and row["relative_peak"] <= 1.01
            and row["critical"] == row["opposed"] == 0,
            "invalid hourly route",
        )
        signed = t.sum(1)
        q = abs(g.B @ signed + stage[i] - b)
        water.append(float(q.max()))
        for j, k in enumerate(data):
            data[k].append(scalar(g, x, z, h, c, t, i, j, k, held))
    require(identity(g) == signature, "changed original")
    moments = {}
    for j, (name, rows) in enumerate(data.items()):
        moments[name] = {k: stat(np.array([r[k] for r in rows])) for k in rows[0]}
        require(moments[name]["balance_error"]["max_abs"] < 1.0e-7, "unbalanced scalar")
        moments[name]["maximum_stored_proxy"] = float(abs(held[2][:, j].sum(1)).max())
        moments[name]["final_stored_proxy"] = float(abs(held[2][-1, j]).max())
    return {
        "source_digest": signature,
        "archive_digest": md,
        "archive_bytes": len(raw),
        "hourly_records": len(water),
        "cell_hours": g.count * len(water),
        "signed_edge_hours": g.n_edge * len(water),
        "directional_values": tables.size,
        "untouched_dry_edges": dries,
        "peak_water_residual_m3_s": max(water),
        "unchanged_source": True,
        "supported_turns": sum(len(k) for k in permit),
        "fallback_checks": checks,
        "basis": "Instantaneous perturbations. Salinity times discharge and Celsius times discharge.",
        "scalars": moments,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("source", "folder", "archive", "output"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    save(a.output, run(a.source, a.folder, a.archive))
