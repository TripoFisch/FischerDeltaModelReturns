"""Independent displacements, velocity continuity and observation-support checks."""
import argparse
import json
from pathlib import Path
import numpy as np
import fdmr_py

from closure import Patch, dot, require
from sources import Cycle, digest
from support import inspect_support
from trial import mesh_parcels, max_abs, NAMES, water_metrics


def verified_input(root, shadow):
    """Require the archived receipt, immutable transport, code and geometry."""
    require(digest(shadow / "receipt.json") == digest(Path(__file__).with_name("receipt.json")),
            "unrecognized forecast")
    lock = json.loads((shadow / "receipt.json").read_bytes())
    for name, value in lock["files"].items():
        require(digest(shadow / name) == value, "changed input")
    for name, value in lock["code"].items():
        require(digest(Path(__file__).with_name(name)) == value, "changed trial code")
    reach = Cycle(root / "versions/ours").reaches["bay"]
    require(reach.key[1] == lock["cycle"] and reach.geometry_sha256 == lock["geometry"],
            "wrong mesh")
    with np.load(shadow / "mesh.npz") as z:
        store = dict(z)
    p = Patch(reach.mesh, store["cells"])
    for actual, field in ((p.xy, "xy"), (p.bed, "bed"), (p.tri, "triangles"), (p.nodes, "nodes")):
        np.testing.assert_array_equal(actual, store[field])
    series = []
    for file in sorted(shadow.glob("*.fdf")):
        require(file.name in lock["files"], "unexpected day")
        parts = fdmr_py.read_field_file(str(file))[-1]
        fields = {k: np.array(raw).reshape(-1, len(p.nodes)) for k, _, raw in parts}
        require(not (fields[NAMES[2]].any() or fields[NAMES[3]].any()), "temporal closure changed")
        series.append(np.stack([fields["u"], fields["v"], p.bed + fields["level"],
                                fields[NAMES[0]]+fields[NAMES[1]]], axis=2))
    fields = np.concatenate(series)
    require(np.isfinite(fields).all() and fields[:, :, 2].min() >= .1, "missing or dry frame")
    require(len(fields) == len(store["times"]) == lock["hours"], "bad times")
    require((np.diff(store["times"]) == 3600).all(), "expected hourly frames")
    return lock, reach, p, store, fields


def particle_velocity(shadow, p, times, fields):
    """All centroids, no random walk, 1/128 s. Test the first actual step."""
    t0 = int(times[0])
    tracer = mesh_parcels(p, t0)
    tracer.load_day(str(sorted(shadow.glob("*.fdf"))[0]))
    for x, y in p.center:
        require(tracer.add_parcel(float(x), float(y), t0, 0, 0), "missed particle")
    dt = 1./128
    tracer.step_to(t0+dt)
    result = np.array(tracer.states())
    require((result[:, 2] == -1).all(), "unexpected parcel exit")
    speed = (result[:, :2] - p.center) / dt
    delta = p.recover(fields[0, :, 3])[1]
    central = fields[0, p.tri].mean(axis=1)
    expected = central[:, :2] + delta / central[:, 2, None]
    err = np.linalg.norm(speed - expected, axis=1)
    return dict(centroids=len(err), time_step_s=dt, max_vector_error_m_s=float(err.max()),
                rms_vector_error_m_s=float(np.sqrt((err**2).mean())),
                control_only_rms_vector_error_m_s=float(np.sqrt(dot(speed-central[:, :2],
                                                                  speed-central[:, :2]).mean())))


class Limits:
    """Use E3-style checks within the patch and on the corrected outer faces."""
    def __init__(self, p):
        self.p = p
        # The closure basis is the gradient rotated clockwise. Restore grad.
        self.grad = np.stack((-p.coeff[:, :, 1], p.coeff[:, :, 0]), axis=-1)
        cells = dict(((a, b), k) for k, tri in enumerate(p.tri)
                     for a, b in zip(tri, np.roll(tri, -1)))
        self.out = np.array([cells[a, b] for a, b in p.boundary])
        self.edge = p.xy[p.boundary[:, 1]] - p.xy[p.boundary[:, 0]]
        self.outer = self.edge / np.linalg.norm(self.edge, axis=1, keepdims=True)
        self.inner = np.column_stack((-p.face[:, 1], p.face[:, 0])) / p.faces[:, None]

    def assess(self, values):
        p = self.p
        face, q = p.recover(values[:, 3])
        nodal = values[p.tri, :3]
        corners = nodal[:, :, :2]
        depth = nodal[:, :, 2]
        hmin = depth.min(axis=1)
        hmax = depth.max(axis=1)
        test = np.concatenate([nodal, .5*(nodal+np.roll(nodal, -1, axis=1)),
                               nodal.mean(axis=1, keepdims=True)], axis=1)
        actual = test[:, :, :2] + q[:, None, :] / test[:, :, 2:]
        reference = np.sqrt(dot(corners, corners).max())
        speed = np.sqrt(dot(actual, actual).max())
        # For a constant q, grad(u+q/H) = grad(u) - q outer grad(H)/H^2.
        # The matrix norm is convex in 1/H^2, hence its maximum is at an end.
        diff = np.einsum("nka,nkb->nab", nodal, self.grad)
        local = diff[:, :2]
        base_grad = np.sqrt((local**2).sum(axis=(1, 2)).max())
        correction = q[:, :, None]*diff[:, 2:3, :]
        grad = max(np.sqrt(((local-correction/h[:, None, None]**2)**2).sum(axis=(1, 2)).max())
                   for h in (hmin, hmax))
        # P1 carrier is continuous along every edge. For the transport
        # difference, the tangential speed jump peaks at the shallower end.
        hm = np.minimum(values[p.a, 2], values[p.b, 2])
        inside = max_abs(dot(q[p.i] - q[p.j], self.inner)/hm)
        outside = max_abs(dot(q[self.out], self.outer) / values[p.boundary, 2].min(axis=1))
        boundary = max_abs(q[self.out, 0]*self.edge[:, 1] - q[self.out, 1]*self.edge[:, 0])
        budget = water_metrics(p, face)
        require(reference > 0 and base_grad > 0, "degenerate reference field")
        return dict(speed_ratio=float(speed/reference), gradient_ratio=float(grad/base_grad),
                    jump_ratio=float(max(inside, outside)/reference), speed_m_s=float(speed),
                    reference_m_s=float(reference), gradient_s_inv=float(grad),
                    inner_jump_m_s=inside, outer_jump_m_s=outside, outer_flux_m3s=boundary,
                    **budget)


LIMITS = {"speed_ratio": 2., "gradient_ratio": 2., "jump_ratio": 1.,
          "outer_flux_m3s": .01, "residual_m3s": .01, "relative_leak": 1.e-8}


def check_series(p, fields, times):
    limits = Limits(p)
    series = []
    for i in range(4*len(fields)-3):
        left, quarter = divmod(i, 4)
        w = quarter*.25
        sample = fields[left] if not quarter else (1-w)*fields[left]+w*fields[left+1]
        outcome = limits.assess(sample)
        series.append((int(times[left]+quarter*900), outcome))
    failures = {key: [t for t, row in series if row[key] > limit] for key, limit in LIMITS.items()}
    return dict(tested=len(series), failed=len(set(sum(failures.values(), []))),
                counts={k: len(v) for k, v in failures.items()},
                maxima={key: max(row[key] for _, row in series) for key in series[0][1]},
                failure_times_utc_s=failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("cycle", "shadow", "radar", "out"):
        parser.add_argument(k, type=Path)
    a = parser.parse_args()
    lock, reach, p, data, fields = verified_input(a.cycle, a.shadow)
    times = data["times"]
    stats = check_series(p, fields, times)
    fail = stats.pop("failure_times_utc_s")
    report = dict(receipt=digest(a.shadow / "receipt.json"), smoothness=stats,
                  tracer=particle_velocity(a.shadow, p, times, fields),
                  coverage=inspect_support(reach, p, a.radar, times, lock), failure_times_utc_s=fail)
    with a.out.open("x", encoding="utf8") as f:
        json.dump(report, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")
    print(stats, report["tracer"])


if __name__ == "__main__":
    main()
