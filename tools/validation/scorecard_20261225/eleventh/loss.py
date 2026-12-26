"""Trace deep chloride losses against the tenth replay."""

import sys
from unittest.mock import patch

import basins
import intrusion
import numpy as np
import rhine
import supply
import wedge
from support import save

from period11 import OLD, source


def exchange(grid, block, dt, info, flags):
    if flags & {"toe", "foot", "film", "floorgrid"}:
        import vertical as grid_ops

        capacity = grid.capacity
        region = slice(0, grid.trunk) if "channel" in flags else slice(None)
        areas = np.asarray(block.areas())
        fraction = (
            0.125
            if "toe" in flags
            else 0.25
            if "foot" in flags
            else 0.025
            if "film" in flags
            else 0.5
        )
        lo = np.maximum(
            areas[:, 2], np.minimum(areas.sum(1), fraction * capacity[:, 1])
        )
        hi = np.maximum(lo, areas[:, 1:].sum(1))
        grid_ops.transfer(block, np.column_stack((hi, lo)), dt, region=region)
    a = np.asarray(block.areas())
    s = np.asarray(block.salinities())
    z = np.asarray(block.levels())
    l, r = grid.l, grid.r
    vol = a * grid.length
    salt = vol * s
    area = np.minimum(a[l], a[r])
    top = z[:, 0] - 0.5 * (z[:, 1] + z[:, 2])
    h = z[:, 0] - z[:, 3]
    gprime = 0.00076 * 9.81 * np.maximum(0.0, s[:, 2] - s[:, 0])
    c2 = gprime * top * (h - top) / np.maximum(h, 0.1)
    speed = np.sqrt(np.maximum(0.0, 0.5 * (c2[l] + c2[r])))[:, None]
    q = np.abs(np.asarray(block.flows())[grid.f])
    # Native dispersion uses a 440 m length on each face. Test the
    # same mixing length for unresolved exchange near tidal slacks.
    length = (
        440
        if "equal" in flags
        else 330
        if "mid" in flags
        else 660
        if "long" in flags
        else 220
    )
    if flags & {"breadth", "section", "bounded", "throat", "halfwidth", "narrow"}:
        width = a.sum(1) / np.maximum(h, 0.1)
        b = np.minimum(width[l], width[r])[:, None]
        if "breadth" in flags:
            b = (width[l] + width[r])[:, None] / 2
        if "halfwidth" in flags or "narrow" in flags:
            b = b / 2
        if "bounded" in flags or "narrow" in flags:
            b = np.clip(b, 220, 440)
        if "throat" in flags:
            b = np.minimum(b, 440)
        length = b
    if "trunk" in flags:
        length = np.where((r == l + 1)[:, None], length, 220)
    if "lower" in flags:
        length = np.array([220, 220, length])
    if "top" in flags:
        length = np.array([length, length, 220])
    if "shear" in flags:
        u = np.array(block.velocities())[grid.f]
        w = area / np.maximum(area.sum(1, keepdims=True), 1.0e-9)
        var = np.sum(
            w * (u - np.sum(u * w, axis=1, keepdims=True)) ** 2, axis=1, keepdims=True
        )
        speed = np.sqrt(speed**2 + var)
    if "graded" in flags:
        length = np.array([440, 440, 330])
    if "lowerpair" in flags:
        length = np.array([220, 440, 440])
    if "upperonly" in flags:
        length = np.array([440, 220, 220])
    if flags & {"land", "ebb", "rising", "out"}:
        signed = np.asarray(block.flows())[grid.f]
        if "rising" in flags or "out" in flags:
            signed = signed.sum(1, keepdims=True)
        if "ebb" in flags or "out" in flags:
            signed = -signed
        length = np.where(signed > 0, length, 220)
    if flags & {"strat", "stable", "brake"}:
        # Transition from a partially mixed to a strongly layered flow.
        limit = 0.25 if "strat" in flags else 0.5 if "stable" in flags else 0.125
        length = 220 + (length - 220) * np.minimum(1.0, (speed / limit) ** 2)
    coef = length * np.maximum(area * speed - q, 0.0)
    if flags & {"reach", "front", "fork", "main", "side"}:
        # A reach-length sensitivity to the resolved longitudinal flux.
        n = getattr(grid, "channel", None)
        if n is None:
            import rhine

            grid.channel = n = len(rhine.geometry()[0])
        j = int(16866 / grid.length[0, 0])
        use = (
            (l < j)
            if "reach" in flags
            else (l >= j) & (r < n)
            if "front" in flags
            else (r >= n)
            if "side" in flags
            else (l == j)
            if "fork" in flags
            else (r < n)
        )
        add = 110 if "more" in flags else 55
        coef += np.where(
            use[:, None],
            add * np.minimum(q, area * np.abs(np.asarray(block.velocities())[grid.f])),
            0.0,
        )
    request = dt * coef / grid.width
    budget = np.zeros_like(vol)
    np.add.at(budget, l, request)
    np.add.at(budget, r, request)
    # Stay below half the available volume each substep, including
    # confluences and side reaches. Update the two ends simultaneously.
    count = max(1, int(np.ceil(2 * np.max(budget / np.maximum(vol, 1e-10)))))
    assert count < 200
    for _ in range(count):
        dm = request * (s[r] - s[l]) / count
        change = np.zeros_like(s)
        np.add.at(change, l, dm)
        np.add.at(change, r, -dm)
        s += change / np.maximum(vol, 1e-10)
    residual = abs((vol * s).sum() - salt.sum()) / max(salt.sum(), 1.0)
    assert residual < 1.0e-10 and np.min(s) >= 0
    info["mixing_error"] = max(info["mixing_error"], float(residual))
    for i in range(len(s)):
        block.set_cell(i, a[i].tolist(), s[i].tolist())


def contact(block, incident, dt, diag, cells, flags):
    """Use the wetted width at an interface to exchange equal salt masses."""
    a = np.asarray(block.areas())
    s = np.asarray(block.salinities())
    z = np.asarray(block.levels())
    h = np.maximum(0.1, z[:, :-1] - z[:, 1:])
    owner, face, count = incident
    u = np.asarray(block.velocities())[face]
    energy = (a[owner] * u**2).sum(1) / np.maximum(a[owner].sum(1), 1.0e-12)
    speed2 = np.bincount(owner, energy, minlength=len(a)) / count
    before = (a * s).sum(1)
    for i, j in ((0, 1), (1, 2)):
        d = (h[:, i] + h[:, j]) / 2
        ri = 0.00076 * 9.81 * np.maximum(0, s[:, j] - s[:, i]) * d / (speed2 + 0.01)
        k = 0.067 * 0.05 * np.sqrt(speed2) * h.sum(1) / (1 + 5 * ri) ** 2
        factor = 1 / h[:, i] + 1 / h[:, j]
        if not (i == 0 and "floor" in flags or i == 1 and "ceiling" in flags):
            width = np.asarray(
                [np.interp(z[m, j], v[0], v[1]) for m, v in enumerate(cells)]
            )
            connected = (a[:, i] > 1.0e-7) & (a[:, j] > 1.0e-7)
            change = width * (
                1 / np.maximum(a[:, i], 1.0e-7) + 1 / np.maximum(a[:, j], 1.0e-7)
            )
            factor = np.where(connected, change, 0.0)
        rate = dt * k / d * factor
        ds = (
            (s[:, j] - s[:, i])
            * (-np.expm1(-rate))
            / np.maximum(a[:, i] + a[:, j], 1.0e-9)
        )
        s[:, i] += ds * a[:, j]
        s[:, j] -= ds * a[:, i]
    diag["mixing_error"] = max(
        diag["mixing_error"],
        float(np.max(abs((a * s).sum(1) - before) / np.maximum(before, 1))),
    )
    assert diag["mixing_error"] < 1.0e-10
    for i in range(len(a)):
        block.set_cell(i, a[i].tolist(), s[i].tolist())


def harbor_entrances(cells, faces, flags, first):
    # A square equivalent basin treats the whole storage width as open.
    # Test necks scaled by the main channel width. The remaining cells
    # receive the displaced volume and retain the mapped bed and plan area.
    start = first
    for k in range(first, len(cells)):
        ends = all(a != k for a, b, *_ in faces)
        if not ends:
            continue
        channel = next(a for a, b, *_ in faces if b == start)
        z, w, _, dx = cells[start]
        n = k - start + 1
        assert n >= 2
        city = start > first
        if ("city" not in flags or city) and ("botlek" not in flags or not city):
            width = np.interp(0.0, *cells[channel][:2])
            if "halfneck" in flags:
                width *= 0.5
            if "broadneck" in flags:
                width = np.sqrt(width * w[0])
            for j in range(start, k + 1):
                span = width if j == start else (n * w[0] - width) / (n - 1)
                cells[j] = (
                    z,
                    [span] * 3,
                    [span, span - 2 * z[0], span + 2 * (5 - z[0])],
                    dx,
                )
            assert (
                abs(sum(c[1][0] * c[-1] for c in cells[start : k + 1]) - n * w[0] * dx)
                < 1e-6
            )
        start = k + 1
    assert start == len(cells)


def run(p, method):
    flags = set(method.split("-"))
    mix = (
        intrusion.Intrusion.apply
        if method in ("current", "base")
        else lambda *args: exchange(*args, flags)
    )
    connect = basins.connect

    def harbors(cells, faces, layout):
        first = len(cells)
        area = connect(cells, faces, layout)
        if flags & {"neck", "halfneck", "broadneck"}:
            harbor_entrances(cells, faces, flags, first)
        return area

    cells_used = []
    native = rhine.NATIVE

    def make(cells, *a, **kw):
        cells_used.extend(cells)
        block = native(cells, *a, **kw)
        if not flags & {"integral", "extend", "inlet", "outer"}:
            return block
        side = cells[next(k for k, j, *_ in a[0] if j == -3)]
        assert side[0][0] < -6.75

        class Side:
            maximum = 0.0

            def __getattr__(self, k):
                return getattr(block, k)

            def advance(self, dt, x, y, *args):
                for bc in (x, y):
                    typ, level, z, salt = bc[2]
                    self.maximum = max(self.maximum, salt[-1])
                    if max(salt) == min(salt):
                        continue
                    values = supply.PRIOR(
                        side, level, salt, self.maximum, "extend" in flags
                    )
                    if "inlet" in flags:
                        values = supply.Supply("bed")(
                            side, level, salt, self.maximum, False
                        )
                    if "outer" in flags:
                        values[:2] = salt[:2]
                    bc[2] = (typ, level, z, values)
                return block.advance(dt, x, y, *args)

        return Side()

    stir = wedge.turbulent_transfer

    def vertical(*a):
        if "contact" in flags:
            return contact(*a, cells_used, flags)
        return stir(*a)

    if flags & {"toe", "foot", "film", "floorgrid"}:

        def mix(grid, block, dt, info):
            if not hasattr(grid, "capacity"):
                import vertical as grid_ops

                grid.trunk = len(rhine.geometry()[0])
                grid.capacity = grid_ops.fixed_areas(cells_used, (3.5, 6.75))
            exchange(grid, block, dt, info, flags)

    with (
        patch.object(basins, "connect", harbors),
        patch.object(wedge, "turbulent_transfer", vertical),
        patch.object(rhine, "NATIVE", make),
        patch.object(intrusion.Intrusion, "apply", mix),
        patch.object(supply, "source", source),
    ):
        r = supply.run(p, "base" if method == "base" else "bed-drag-wide")
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [x for x in sys.argv[2:] if x != "trace"] or OLD["nl"]:
        r = run(p, method)
        print(method, p, [round(v["rmse"]) for v in r["scores"].values()], flush=True)
        save(f"nl_{method}_{p}", r)
