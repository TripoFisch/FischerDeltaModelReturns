"""Lock a private, hydraulically closed San Pablo transport perturbation."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time

import fdmr_py
import numpy as np

from closure import Patch, connected, dot
from sources import carrier, corridor, digest, reconstruct, require

NAMES = ("transport_psi_hi", "transport_psi_lo", "transport_bubble_hi", "transport_bubble_lo")


def civil(t):
    return datetime.fromtimestamp(int(t), timezone.utc).date().isoformat()


def mesh_parcels(patch, t0):
    return fdmr_py.MeshParcels(patch.xy[:, 0].tolist(), patch.xy[:, 1].tolist(),
                               patch.bed.tolist(), patch.tri.ravel().tolist(),
                               [], [], [], float(t0), 7, 0.)


def max_abs(a):
    return float(np.abs(a).max())


def streams(patch, psi, fields, times, out):
    """Write a closed submesh, round-trip FDF2 and load the exact Rust tracer."""
    tracer = mesh_parcels(patch, times[0])
    high = psi.astype(np.float32)
    low = (psi - high.astype(float)).astype(np.float32)
    zeros = np.zeros_like(high)
    held = []
    for date in sorted(set(map(civil, times))):
        where = np.flatnonzero(np.array(list(map(civil, times))) == date)
        carr = {k: fields[k][where][:, patch.nodes] for k in ("u", "v", "level")}
        require(np.min(carr["level"] + patch.bed) >= .1, "unsupported partial wetting")
        units = {"u": "m/s", "v": "m/s", "level": "m"}
        columns = [(k, units[k], False, data.ravel().tolist()) for k, data in carr.items()]
        for name, values in zip(NAMES, (high, low, zeros, zeros), strict=True):
            columns.append((name, "m3/s", False, values[where].ravel().tolist()))
        dest = out / (date + ".fdf")
        fdmr_py.write_field_file(str(dest), "bay", 2, len(patch.nodes), 1, len(where),
                                 int(times[where[0]]), 3600, columns)
        require(dest.read_bytes()[:8] == b"FDF1\x02\0\0\0", "transport must be major 2")
        tracer.load_day(str(dest))
        data = fdmr_py.read_field_file(str(dest))[-1]
        restored = {k: np.array(raw).reshape(len(where), -1) for k, _, raw in data}
        for k in carr:
            np.testing.assert_array_equal(restored[k], carr[k])
        for k in NAMES[2:]:
            require(not restored[k].any(), "unexpected temporal bubble")
        held.append(restored[NAMES[0]] + restored[NAMES[1]])
    encoded = np.concatenate(held)
    np.testing.assert_allclose(encoded, psi, atol=1e-11, rtol=1e-13)
    return encoded


def scalar_metrics(p, volume, f, salt):
    loss, excursion, steps = p.salt_test(volume, f, salt)
    require(loss <= 1e-9 and excursion <= 1e-10, "salt amount or range change")
    return dict(relative_salt_leak=loss, salinity_excursion_psu=excursion, substeps=steps)


def water_metrics(p, f):
    scale = max(1., max_abs(f))
    return dict(residual_m3s=max_abs(p.B @ f), relative_leak=max_abs(p.B @ f) / scale)


def nodal_metrics(p, day, uv, depth, q, volume):
    """Assess actual quantized nodal output. Reject overflow without clipping."""
    change = p.to_nodes(q, volume)
    raw, peak = p.field_residual(change, depth)
    result = dict(nodal_m3s=raw, nodal_relative=raw / max(peak, 1.))
    interior = p.inside
    recollected = np.zeros_like(change)
    for k, name in enumerate(("u", "v")):
        col = day.layout.column(name)
        values = (uv[interior, k] + change[interior, k]).astype(np.float32)
        try:
            converted = col.decode(col.encode(values))
        except ValueError as e:
            if "encoding range" not in str(e):
                raise
            return dict(result, fits=False)
        recollected[interior, k] = converted - uv[interior, k]
    residual, peak = p.field_residual(recollected, depth)
    return dict(result, fits=True, decoded_m3s=residual, decoded_relative=residual / max(peak, 1.))


def energy(loss, volume, deep):
    return {label: float(np.sqrt(np.average(dot(loss[group], loss[group]), weights=volume[group])))
            for label, group in (("deep", deep), ("shoal", ~deep))}


def diagnose(reach, patch, branches, direction, times, fields):
    psi = np.zeros((len(times), len(patch.nodes)))
    report = []
    projection = []
    for hour, epoch in enumerate(times):
        uv = np.column_stack([fields[k][hour, patch.nodes] for k in ("u", "v")]).astype(float)
        depth = patch.bed + fields["level"][hour, patch.nodes]
        mean_depth = depth[patch.tri].mean(axis=1)
        volume = patch.area * mean_depth
        salt = fields["salinity"][hour, patch.nodes]
        # Centroid quadrature. Conserved quantity is tracer concentration times
        # water volume (PSU m3), not a direct gravimetric estimate of salt mass.
        s0 = (salt[patch.tri]*depth[patch.tri]).mean(axis=1) / mean_depth
        center = uv[patch.tri].mean(axis=1)
        target = (branches[hour] - dot(center, direction))[:, None] * direction
        transport = mean_depth[:, None] * target
        raw = patch.direct(transport)
        p = patch.pressure(raw, depth)
        psi[hour] = patch.p1(transport, mean_depth)
        f, local = patch.recover(psi[hour])
        direct = water_metrics(patch, raw)
        row = dict(epoch=int(epoch), direct=direct, volume_m3=float(volume.sum()),
                   target_m_s=energy(target, volume, patch.rest > 4.))
        day = reach.days["flow", civil(epoch)]
        for k, face, q in (("pressure", p, patch.reconstruct(p)), ("stream", f, local)):
            item = water_metrics(patch, face)
            require(item["relative_leak"] <= 1.e-8, "water budget")
            item.update(scalar_metrics(patch, volume, face, s0))
            item.update(nodal_metrics(patch, day, uv, depth, q, volume))
            delta = q / mean_depth[:, None]
            item.update(mismatch_m_s=energy(target-delta, volume, patch.rest > 4.),
                        peak_change_m_s=max_abs(np.linalg.norm(delta, axis=1)))
            row[k] = item
        report.append(row)
        projection.append(p)
    return psi, np.array(projection), report


def summary(rows):
    result = {}
    for arm in ("direct", "pressure", "stream"):
        a = [row[arm] for row in rows]
        fields = ("residual_m3s", "relative_leak", "relative_salt_leak", "salinity_excursion_psu",
                  "substeps", "nodal_m3s", "nodal_relative", "decoded_m3s", "decoded_relative",
                  "peak_change_m_s")
        status = {"max_" + k: max(r[k] for r in a if k in r) for k in fields if any(k in r for r in a)}
        status["closure_failures"] = sum(r["relative_leak"] > 1.e-8 for r in a)
        if arm != "direct":
            status["v1_overflows"] = sum(not r["fits"] for r in a)
            status["v1_budget_failures_where_encoded"] = sum(r.get("decoded_relative", 0.) > 1.e-8 for r in a)
            for zone in ("deep", "shoal"):
                status[zone+"_mean_mismatch_m_s"] = float(np.mean([r["mismatch_m_s"][zone] for r in a]))
        result[arm] = status
    result["control"] = {zone+"_mean_mismatch_m_s": float(
        np.mean([r["target_m_s"][zone] for r in rows])) for zone in ("deep", "shoal")}
    return result


def run(root, validation, packet, out):
    times, speeds, source = reconstruct(validation, packet)
    r, mask, fields = carrier(root, times)
    zone, sections, unit, distance = corridor(r, validation)
    chosen = connected(r.mesh, zone & mask[r.mesh.triangles].all(axis=1), distance)
    patch = Patch(r.mesh, chosen)
    branches = speeds[:, sections[chosen], (patch.rest <= 1.6).astype(int)]
    psi, pressure, rows = diagnose(r, patch, branches, unit[chosen], times, fields)
    out.mkdir(mode=0o700, parents=False, exist_ok=False)
    encoded = streams(patch, psi, fields, times, out)
    encoded_residual = []
    for i, stream in enumerate(encoded):
        q, _ = patch.recover(stream)
        item = water_metrics(patch, q)
        require(item["relative_leak"] <= 1e-8, "encoded water budget")
        encoded_residual.append(item["residual_m3s"])
        if i:
            for weight in (.25, .5, .75):
                between = (1-weight)*encoded[i-1] + weight*stream
                q, _ = patch.recover(between)
                item = water_metrics(patch, q)
                require(item["relative_leak"] <= 1e-8, "interpolated water budget")
                encoded_residual.append(item["residual_m3s"])
    np.savez(out/"mesh.npz", triangles=patch.tri, nodes=patch.nodes, cells=patch.cells,
             xy=patch.xy, bed=patch.bed, boundary=patch.boundary, left=patch.i, right=patch.j,
             pressure=pressure, times=times, target=branches, axis=unit[chosen])
    (out/"hours.json").write_text(json.dumps(rows, allow_nan=False), encoding="utf8")
    files = {f.name: digest(f) for f in sorted(out.iterdir())}
    stamp = int(np.ceil(time.time()))
    data = dict(scope="private-local-perturbation", cycle=r.key[1], geometry=r.geometry_sha256,
                branch=source, saved_at=stamp, first=int(times[0]), last=int(times[-1]), hours=len(times),
                eligible_after_save=int((times > stamp).sum()), cells=len(chosen), nodes=len(patch.nodes),
                interior_nodes=len(patch.inside), faces=len(patch.i), boundary_faces=len(patch.boundary),
                deep_cells=int((patch.rest > 4.).sum()), shoal_cells=int((patch.rest <= 4.).sum()),
                excluded_nodes_entire_grid=int((~mask).sum()), fdf2_frames=len(encoded),
                closure_times=len(encoded_residual), encoded_max_residual_m3s=max(encoded_residual),
                diagnostic=summary(rows), files=files,
                code={n: digest(Path(__file__).with_name(n)) for n in ("trial.py", "sources.py", "closure.py")})
    with (out/"receipt.json").open("x", encoding="utf8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    print(json.dumps({k: v for k,v in data.items() if k not in ("code", "files")}, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("validation", type=Path)
    parser.add_argument("packet", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    run(args.source, args.validation, args.packet, args.out)
