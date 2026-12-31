"""Inputs for the private San Pablo native-cell redistribution experiment."""
import hashlib
import json
from pathlib import Path
import sys

import fdmr_py
import numpy as np
from scipy.interpolate import LinearNDInterpolator

from fdmr_runner.native import Cycle


def digest(path):
    with Path(path).open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def reconstruct(directory, receipt):
    """Recover the omitted internal branch speeds from the locked 03 UTC run."""
    sys.path.insert(0, str(directory / "san_pablo_native_20261231"))
    from verify_forward import checked
    from sweep import geometry
    packet, stamp = checked(receipt, receipt.with_suffix(".receipt.json"))
    require(packet["issue"] == 1798686000, "wrong private launch")
    forcing = packet["forcing"]
    wave = forcing["gate_relative_m"]
    seconds = packet["step"]
    initial_hours = forcing["hours_before"]
    samples = 4
    steps = (initial_hours + packet["hours"]) * samples
    sea = np.interp(np.arange(steps + 1) / samples, np.arange(len(wave)), wave)
    n, segments = geometry(directory / "bay_strait_20261229", "sections")
    require(len(segments) == 21, "unexpected reach count")
    groups = np.array([[1, 8], *[[9+2*j, 10+2*j] for j in range(6)]])
    for deep, shoal in groups:
        require(segments[deep][:3] == segments[shoal][:3], "wrong section pairing")
    init = ([float(sea[0])] * n,
            [([float(sea[0])] * len(s[4]), [0.] * len(s[4])) for s in segments], [])
    river = [(k, [q] * steps) for k, q in zip((7, 8), forcing["river_m3s"], strict=True)]
    solver = fdmr_py.SaintVenant(n, segments, [], [], [], init, seconds / samples, steps,
                                .6, 1e-7, [(0, sea[1:].tolist())], river, [], [], [])
    solver.set_solver_options(threads=1)
    control = packet["native"]["sections"]
    branches, check = [], []
    for step in range(1, steps + 1):
        solver.step([], [])
        if step <= initial_hours * samples or step % samples:
            continue
        velocities = []
        for i in range(len(segments)):
            _, flow, area = solver.channel(i)[:3]
            require(min(area) > 0, "dry solver section")
            velocities.append(np.asarray(flow) / np.asarray(area))
        branches.append(np.array([[velocities[i][len(velocities[i])//2]
                                   for i in pair] for pair in groups]))
        check.append([velocities[3][-1], velocities[0][-1]])
    reference = np.column_stack((control["east_strait_signed_m_s"], control["central_signed_m_s"]))
    np.testing.assert_allclose(check, reference, rtol=0., atol=1e-11)
    times = packet["first"] + np.arange(len(branches)) * seconds
    return times, np.asarray(branches), dict(issue=packet["issue"], cutoff=packet["cutoff"],
                                            parent_saved=stamp["saved_at"], digest=digest(receipt),
                                            control_max_m_s=float(np.max(np.abs(check - reference))))


def corridor(reach, directory):
    """Assign each triangle to the closest point on the measured route."""
    packet = json.loads((directory / "bay_strait_20261229/sections.json").read_bytes())
    profile = packet["profiles"]["1"]
    stations = profile["sections"]
    centers = np.asarray([x["along"] for x in stations]) / profile["length"]
    widths = np.asarray([x["connected"]["width"] for x in stations])
    require(len(widths) == 7 and widths.min() > 0, "section widths")
    g, mesh = reach.geometry, reach.mesh
    to_native = LinearNDInterpolator(np.column_stack((g["lon"], g["lat"])), mesh.xy)
    line = to_native(packet["coordinates"][1])
    require(np.isfinite(line).all(), "route outside native mesh projection")
    cells = mesh.xy[mesh.triangles].mean(axis=1)
    vec = np.diff(line, axis=0)
    length = np.linalg.norm(vec, axis=1)
    axis = vec / length[:, None]
    delta = cells[:, None, :] - line[None, :-1, :]
    along = np.einsum("nki,ki->nk", delta, axis).clip(0, length)
    dist = np.linalg.norm(delta - along[:, :, None] * axis, axis=2)
    nearest = np.argmin(dist, axis=1)
    row = np.arange(len(nearest))
    chain = (np.r_[0., np.cumsum(length)][nearest] + along[row, nearest]) / length.sum()
    zone = ((chain > 0) & (chain < 1) &
            (dist[row, nearest] <= .5 * np.interp(chain, centers, widths)))
    return zone, np.argmin(abs(chain[:, None] - centers), axis=1), axis[nearest], dist[row, nearest]


def carrier(root, times):
    """Select exact shared samples and water support using issued forecasts only."""
    c = Cycle(root / "versions/ours")
    require(c.index["region"] == "sf-bay-delta" and c.index["now"] == "2026-12-31T01:15Z",
            "wrong control issue")
    r = c.reaches["bay"]
    by_name = {}
    mask = np.ones(len(r.mesh.xy), bool)
    stamps = set(times.tolist())
    for (group, _), day in r.days.items():
        if group not in ("flow", "quality"):
            continue
        raw = day.path.read_bytes()
        f = day.layout
        for i, t in enumerate(f.times):
            if t not in stamps:
                continue
            frame = f.frame(raw, i)
            for name in (("u", "v", "level") if group == "flow" else ("salinity",)):
                values = frame[name][0]
                mask &= np.isfinite(values)
                if name == "level":
                    mask &= r.mesh.depth_m + values >= .1
                by_name.setdefault(name, {})[t] = values
    require(all(set(rows) == stamps for rows in by_name.values()), "missing forecast support")
    return r, mask, {name: np.stack([rows[t] for t in times]) for name, rows in by_name.items()}
