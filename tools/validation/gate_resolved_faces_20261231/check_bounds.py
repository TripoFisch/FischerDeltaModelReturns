"""Test fixed-direction median alternatives on projected axes and actual apertures."""

import itertools
from types import SimpleNamespace

import numpy as np
from acquire import ensure
from audit import save, stat
from bounds import boundary, shape, traces
from clipped import evaluate, external, outside, overlap
from dual import flux, integrator, recover, topology
from receipt_grid import origin, parser, verify
from resolved import basis, faces
from speed import Local, convention
from support_grid import build
from transit import aperture, diagnostics, frames, quadrature, stack


def variants(t, tr, height, u, b):
    for wall in (False, True):
        for mode in ("linear", "element"):
            base = recover(t, height, u, mode, b.bank if wall else None)
            suffix = "_closed" if wall else "_open"
            yield mode + suffix, base, {}
            if mode == "element":
                continue
            for name in ["mean", "limiter", "cycle"]:
                q, record = shape(t, base, tr, name)
                yield name + suffix, q, record


def projected(r, c, z):
    u, w = r.velocity.T
    result = np.column_stack((c * u - z * w, z * u + c * w))
    ensure(
        np.max(abs(np.linalg.norm(result, axis=1) - np.linalg.norm(r.velocity, axis=1))) < 1e-10,
        "speed rotation",
    )
    return SimpleNamespace(**{**vars(r), "velocity": result})


def exposure(q, t, b, shore):
    pieces = outside(t, b, q)
    out = {}
    for key in ("sea", "upstream", "bank"):
        mask = getattr(shore, key)
        traces = np.concatenate((q.r[mask], q.left[t.next[mask]]))
        relevant = mask[b.sector] & ~b.on_edge
        wet = pieces[relevant]
        out[key] = {
            "net": float(traces.sum()),
            "gross": float(abs(traces).sum()),
            "exposed_net": float(wet.sum()),
            "exposed_gross": float(
                np.sum(
                    abs(b.first[relevant] * q.r[b.sector[relevant]])
                    + abs(b.last[relevant] * q.left[t.next[b.sector[relevant]]])
                )
            ),
        }
    return out


class Trial:
    def __init__(self):
        self.audit = []
        self.err = []
        self.volumes = []
        self.half = Local()
        self.full = Local()
        self.separate = Local()
        self.gate = Local()
        self.active = []
        self.fine_opposed = []
        self.boundary = []
        self.control = None

    def add(self, q, o, t, b, tr, s, matrix, idx, area, obs, side, hour, info, shore):
        if info:
            self.audit.append(info)
        divergence = o.B @ side + np.bincount(b.parent, outside(t, b, q), minlength=len(o.area))
        self.volumes.append(divergence)
        error = float(abs(divergence[idx] - matrix @ (q.target / t.sector)).max())
        ensure(error < 1e-6, "cut-cell inconsistency")
        self.err.append(error)
        full = np.flatnonzero((o.degree == 2) & s.covered)
        reference = obs[full]
        opposed = (
            (reference * side[full] < 0)
            & (abs(reference) > 0.1 * area[full])
            & (abs(side[full]) > 0.1 * area[full])
        )
        direction = (q.r[tr.i] * tr.mean < 0) & tr.agreed & (abs(q.r[tr.i]) > 0.10 * tr.area)
        self.active.append(full[opposed])
        self.fine_opposed.append(tr.i[direction])
        self.separate.add(side[full] - reference, reference, area[full], full, hour)
        if hour % 2:
            return
        self.boundary.append(exposure(q, t, b, shore))
        self.half.add(q.r[tr.i] - tr.own, tr.own, tr.area, tr.i, hour // 2, tr.other)
        self.full.add(side[full] - reference, reference, area[full], full, hour // 2)
        self.gate.add(
            side[o.gate] - obs[o.gate], obs[o.gate], area[o.gate], np.flatnonzero(o.gate), hour // 2
        )

    def report(self, t, data, o, area, valid, storage):
        boundary = {
            k: {
                metric: stat(np.array([r[k][metric] for r in self.boundary]))
                for metric in self.boundary[0][k]
            }
            for k in self.boundary[0]
        }
        checks = {}
        if self.audit:
            for key in self.audit[0]:
                vals = np.array([a[key] for a in self.audit])
                checks[key] = float(np.max(vals) if key.startswith("max") else np.sum(vals))
        result, mismatch = evaluate(data, o, area, np.ones_like(valid), self.volumes, storage)
        wet = mismatch[:, ~valid]
        result["partial"] = {
            "depth_rms_m_h": float(
                3600 * np.sqrt(np.sum(wet * wet / area[~valid]) / len(wet) / np.sum(area[~valid]))
            )
        }
        stars = np.unique(np.concatenate(self.fine_opposed))
        return {
            "verification_m3_s": max(self.err),
            "guard": checks,
            "half": self.half.result(),
            "full": self.full.result(),
            "full_midpoints_included": self.separate.result(),
            "gate": self.gate.result(),
            "reversed_half_edges_events": sum(map(len, self.fine_opposed)),
            "reversed_half_edges": len(stars),
            "reversed_half_edges_cyclic": int(t.cyclic[t.node[stars]].sum()),
            "reversed_coarse_edges": np.unique(np.concatenate(self.active)).tolist(),
            "boundary_m3_s": boundary,
            "clipped": result,
        }


def test(a, data):
    o, s, v, valid = build(data.mesh, data.fine)
    t = topology(data.fine)
    shore = boundary(a, t)
    support, c, z = convention(a, t)
    op = integrator(s, t, o)
    proj = basis(data)
    b = external(t, o)
    selected, matrix, area0 = overlap(t, o, ~valid, sector=True)
    area = np.asarray(v.matrix.sum(axis=1)).ravel()
    ensure(np.max(abs(area0 - area[selected]) / o.area[selected]) < 1e-7, "clipped area")
    cases = frames(a, data)
    storage = np.stack([v.matrix @ (y.z - x.z) / 3600 for x, y in itertools.pairwise(cases)])
    apertures = []
    history = []
    reports = {}
    for position, original in enumerate(quadrature(cases)):
        r = projected(original, c, z)
        h = data.fine.bed + r.z
        cross = aperture(data, s, o, r)
        apertures.append(cross)
        tr = traces(t, h, r.velocity)
        base = faces(data, o, s, proj, r, r, 0.0)
        rows = {k: base[k] for k in ("direct", "fine_nodes")}
        for name, q, info in variants(t, tr, h, r.velocity, shore):
            rows[name] = flux(op, q)
            if name not in reports:
                reports[name] = Trial()
            reports[name].add(
                q,
                o,
                t,
                b,
                tr,
                s,
                matrix,
                selected,
                cross,
                rows["direct"],
                rows[name],
                position,
                info,
                shore,
            )
        history.append(rows)
    reference = diagnostics(stack(history), np.stack(apertures), o, valid, data, storage)
    outcomes = {k: p.report(t, data, o, area, valid, storage) for k, p in reports.items()}
    widths = 2 * np.linalg.norm(t.outward, axis=1)
    lengths = {
        k: {
            "count": int(mask.sum()),
            "length_m": float(widths[mask].sum()),
            "exposed_m": float(b.length[mask[b.sector] & ~b.on_edge].sum()),
        }
        for k, mask in vars(shore).items()
    }
    return {
        "results": outcomes,
        "geometry": lengths,
        "axis": support["epsg"],
        "comparison": reference,
    }


if __name__ == "__main__":
    a = parser().parse_args()
    data = origin(a)
    verify(a, data)
    save(a.out, test(a, data))
