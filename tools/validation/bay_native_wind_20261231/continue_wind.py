"""Write private continuation-only wind files and check the Rust parcel path."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import time

import fdmr_py
import numpy as np

from fdmr_plugins.fvcom.fields import write_wind
from fdmr_runner.native import Cycle

from gfs import HOUR, ORIGIN, STEP, digest, require
from weather import WindGrid, original, tails

ARMS = ("direct", "bridge")


def mean_magnitude(vectors):
    return float(np.sqrt(np.mean(np.sum(vectors**2, axis=-1))))


def export_tail(directory, name, times, tail):
    directory.mkdir(mode=0o700, parents=True)
    records = {int(t): {"wind_u": row[:, 0], "wind_v": row[:, 1]}
               for t, row in zip(times, tail, strict=True)}
    days = write_wind(records, name, directory, int(times[0]), int(times[-1])+HOUR)
    cursor = 0
    decoded = []
    parts = []
    for date in days:
        file = directory / (date+".wind.fdf")
        reach, dims, nodes, layers, size, t, dt, data = fdmr_py.read_field_file(str(file))
        require((reach, dims, nodes, layers, dt) == (name+":wind", 2, tail.shape[1], 1, HOUR),
                "invalid dimensions")
        require([(key, unit) for key, unit, _ in data] ==
                [("wind_u", "m/s"), ("wind_v", "m/s")], "invalid wind labels")
        np.testing.assert_array_equal(t+np.arange(size)*dt, times[cursor:cursor+size])
        decoded.append(np.stack([np.array(x).reshape(size, nodes) for _, _, x in data], axis=-1))
        cursor += size
        parts.append((file, t, t+(size-1)*dt))
    values = np.concatenate(decoded)
    require(cursor == len(times) and np.isfinite(values).all(), "incomplete support")
    diff = float(np.linalg.norm(values-tail, axis=2).max())
    require(diff <= .001, "serialization error")
    return values, diff, parts


def motion(reach, begin, end, wind_files, vector):
    """Measure the difference between paired floating releases, 0 and 1 percent windage."""
    mesh = reach.mesh
    tracer = fdmr_py.MeshParcels(mesh.xy[:, 0].tolist(), mesh.xy[:, 1].tolist(),
                                mesh.depth_m.tolist(), mesh.triangles.ravel().tolist(),
                                [], [], [], float(begin), 7, 0.)
    for (kind, _), frame in sorted(reach.days.items()):
        t = frame.layout.times
        if kind == "flow" and t[-1] >= begin and t[0] <= end:
            tracer.load_day(str(frame.path))
    for path, t1, t2 in wind_files:
        if t2 >= begin and t1 <= end:
            tracer.load_wind(str(path))
    # Isolate windage using identical live water and no diffusion, waves,
    # extra surface profile or area exits. Choose centroids well below low tide.
    keep = np.flatnonzero(mesh.depth_m[mesh.triangles].min(axis=1) > 4.)
    require(len(keep) > 0, "no supported centroids")
    tri = mesh.triangles[keep[::max(1, len(keep)//100)]]
    xy = mesh.xy[tri].mean(axis=1)
    for x, y in xy:
        for w in (0., .01):
            require(tracer.add_floating(float(x), float(y), float(begin), w, w, False),
                    "lost start")
    dt = 1./64.
    tracer.step_to(begin+dt)
    state = np.array(tracer.states())
    require((state[:, 2] == -1).all(), "unexpected exit")
    realized = (state[1::2, :2]-state[::2, :2])/dt
    predicted = .01*vector[tri].mean(axis=1)
    error = float(np.linalg.norm(realized-predicted, axis=1).max())
    require(error <= .001, "native direct wind sampling error")
    return dict(time=int(begin), locations=len(xy), max_error_m_s=error,
                rms_direct_m_s=mean_magnitude(realized))


def endpoints(left, right):
    """Use all coincident vertices, including the first and last on the join."""
    edges = left.matching_edges("coast", right, "bay")
    require(len(edges) == len(left.boundary["coast"]) == len(right.boundary["bay"]), "open join")
    lookup = {}
    for (k, side), (j, other) in edges:
        q = right.triangles[j, [other, (other+1) % 3]]
        for a in left.triangles[k, [side, (side+1) % 3]]:
            match = q[(right.xy[q] == left.xy[a]).all(axis=1)]
            require(len(match) == 1 and lookup.setdefault(a, match[0]) == match[0], "edge mismatch")
    return np.array(list(lookup.items())).T


def run(cycle, weather, out):
    c = Cycle(cycle/"versions/ours")
    require(c.index["now"] == "2026-12-31T01:15Z" and c.index["region"] == "sf-bay-delta",
            "unexpected original")
    archive = WindGrid(weather, first=ORIGIN)
    times = ORIGIN + np.arange(337)*HOUR
    out.mkdir(mode=0o700, exist_ok=False)
    reached = {}
    all_fields = {}
    offsets = []
    for name in ("bay", "coast"):
        reach = c.reaches[name]
        boundary, native, held = original(reach, times)
        offsets.append(boundary)
        require((held is None) == (name == "bay"), "carrier support changed")
        pred = archive.points(reach.geometry["lon"], reach.geometry["lat"], times)
        future = times[boundary+1:]
        old = [(d.path, d.layout.times[0], d.layout.times[-1]) for (group, _), d in
               sorted(reach.days.items()) if group == "wind"]
        original_sample = np.zeros_like(native[-1]) if held is None else native[-1]
        samples = (1, len(future)//2, len(future)-2)
        control = [motion(reach, future[k], future[k+1], old, original_sample) for k in samples]
        details = dict(geometry=reach.geometry_sha256, nodes=native.shape[1],
                       supplied_until=int(times[boundary]), native_hours_after_origin=boundary,
                       hours_to_cover=len(future), tail_knots=int(((future-ORIGIN) % (STEP*HOUR) == 0).sum()),
                       original_held_max_difference_m_s=held, original_control=control,
                       last_native_mean_m_s=native[-1].mean(axis=0).tolist())
        all_fields[name] = {}
        for arm, tail in tails(boundary, native, pred).items():
            values, error, files = export_tail(out/name/arm, name, future, tail)
            all_fields[name][arm] = np.concatenate([native, values])
            exact = all_fields[name][arm]
            np.testing.assert_array_equal(exact[:boundary+1], native)
            details[arm] = dict(verified_hours=len(values), max_roundtrip_m_s=error,
                first_hour_rms_change_m_s=mean_magnitude(values[0]-native[-1]),
                rms_difference_from_control_m_s=mean_magnitude(values-original_sample),
                tracer=[motion(reach, future[k], future[k+1], files, values[k]) for k in samples])
        reached[name] = details
    a, b = endpoints(c.reaches["bay"].mesh, c.reaches["coast"].mesh)
    seam = {}
    for key in ARMS:
        diff = all_fields["bay"][key][:, a] - all_fields["coast"][key][:, b]
        seam[key] = dict(vertices=len(a), rms_native_m_s=mean_magnitude(diff[:min(offsets)+1]),
                         rms_mixed_m_s=mean_magnitude(diff[min(offsets)+1:max(offsets)+1]),
                         rms_both_extended_m_s=mean_magnitude(diff[max(offsets)+1:]),
                         largest_after_handoff_m_s=float(
                             np.linalg.norm(diff[max(offsets)+1:], axis=2).max()))
    files = {q.relative_to(out).as_posix(): digest(q.read_bytes())
             for q in sorted(out.rglob("*.fdf"))}
    ledger = archive.ledger
    sources = dict(forecast_issue=archive.issue, first_wind_knot=int(archive.knots[0]),
                   last_wind_knot=int(archive.knots[-1]), source_knots=len(archive.knots),
                   acquired=ledger["saved_at"], field_digest=ledger["fields"],
                   archive_digest=digest((weather/"wind.json").read_bytes()),
                   bytes=sum(r[k]["size"] for r in ledger["sources"] for k in ("index", "pair")))
    code = {k: digest(Path(__file__).with_name(k).read_bytes())
            for k in ("gfs.py", "weather.py", "continue_wind.py")}
    report = dict(scope="Private experiment only", origin=ORIGIN, saved_at=int(np.ceil(time.time())),
                  carrier_issue=c.index["now"], weather=sources, reaches=reached, join=seam,
                  code=code, files=files)
    require(report["saved_at"] < ORIGIN, "late issue")
    with (out/"continuation.json").open("x", encoding="utf8") as target:
        json.dump(report, target, indent=2, allow_nan=False, sort_keys=True)
        target.write("\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("code", "files")}, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for item in ("cycle", "weather", "out"):
        parser.add_argument(item, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    run(args.cycle, args.weather, args.out)
