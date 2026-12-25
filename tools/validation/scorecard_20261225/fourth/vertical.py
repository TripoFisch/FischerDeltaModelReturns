"""Conservative vertical transport diagnostics on a three-layer, untraced block."""

import numpy as np


def fixed_areas(cells, depths):
    # Area below the two fixed interfaces, with a thinner water column over sills.
    result = []
    for z, w, _, _ in cells:
        col = []
        for d in depths:
            cut = max(-d, z[0] * d / (depths[1] * 1.4))
            xs = np.r_[np.asarray(z)[np.asarray(z) < cut], cut]
            col.append(np.trapezoid(np.interp(xs, z, w), xs))
        result.append(col)
    return np.asarray(result)


def overlap(a, s, target):
    # Column integrated salt as a piecewise linear function of area above bed.
    # A layer crossing an interface carries its own salt into the receiving layer.
    total = a.sum(1)
    top = np.minimum(target[:, 0], total)
    low = np.minimum(target[:, 1], top)

    def below(v):
        return (
            np.minimum(v, a[:, 2]) * s[:, 2]
            + np.minimum(np.maximum(v - a[:, 2], 0), a[:, 1]) * s[:, 1]
            + np.maximum(v - a[:, 2] - a[:, 1], 0) * s[:, 0]
        )

    m1, m2 = below(top), below(low)
    b = np.column_stack((total - top, top - low, low))
    salt = np.column_stack(((a * s).sum(1) - m1, m1 - m2, m2))
    return b, np.divide(salt, b, out=np.zeros_like(salt), where=b > 0).clip(min=0)


def transfer(
    block,
    target,
    dt,
    *,
    diffusion=False,
    region=slice(None),
    incident=None,
    convect=False,
    critical=False,
    strain=False,
    bed_only=False,
):
    a = np.array(block.areas())
    s = np.array(block.salinities())
    mass = (a * s).sum(1)
    if target is not None:
        a[region], s[region] = overlap(a[region], s[region], target[region])
    if diffusion:
        # Tidal mixing length closure. Suppress exchange under a stable gradient.
        v = np.asarray(block.velocities())[: len(a)]
        speed = np.abs((v * a).sum(1) / a.sum(1))
        if incident is not None:
            # The solver stores velocities on faces. Include both directions of
            # every incident reach, including the off-axis branch, for bed stress.
            owner, face, count = incident
            u = np.asarray(block.velocities())[face]
            normal = (a[owner] * u).sum(1) / a[owner].sum(1)
            if strain:
                # Along Carquinez, positive points landward. Test additional
                # mixing only on flood. The native exchange acts on both tides.
                normal = np.maximum(0, normal)
            speed = np.sqrt(np.bincount(owner, normal**2, minlength=len(a)) / count)
        z = np.array(block.levels())
        h = np.maximum(0.1, z[:, :-1] - z[:, 1:])
        for i, j in [(1, 2)] if bed_only else [(0, 1), (1, 2)]:
            dist = (h[:, i] + h[:, j]) / 2
            ri = (
                0.00076
                * 9.81
                * np.maximum(s[:, j] - s[:, i], 0)
                * dist
                / (speed**2 + 0.01)
            )
            kz = 0.067 * 0.05 * speed * h.sum(1) / (1 + 5 * ri) ** 2
            if critical:
                # Suppress extra shear mixing above the critical gradient
                # Richardson number. Evaluate shear on the incident faces.
                du2 = (
                    np.bincount(owner, (u[:, i] - u[:, j]) ** 2, minlength=len(a))
                    / count
                )
                buoy = 0.00076 * 9.81 * np.maximum(s[:, j] - s[:, i], 0) * dist
                kz *= np.clip(1 - 4 * buoy / np.maximum(du2, 1.0e-12), 0, 1)
            rate = dt * kz / dist * (1 / h[:, i] + 1 / h[:, j])
            amount = (
                (s[:, i] - s[:, j])
                * (-np.expm1(-rate))
                / np.maximum(a[:, i] + a[:, j], 1e-9)
            )
            s[:, i] -= amount * a[:, j]
            s[:, j] += amount * a[:, i]
    if convect:
        # Exact mass-weighted convective adjustment (three-layer pool adjacent
        # violators). Any remaining inversion after a merge pools all three.
        for i, j in [(0, 1), (1, 2)]:
            inv = (s[:, i] > s[:, j]) & (a[:, i] * a[:, j] > 0)
            avg = (s[inv, i] * a[inv, i] + s[inv, j] * a[inv, j]) / (
                a[inv, i] + a[inv, j]
            )
            s[inv, i] = s[inv, j] = avg
        inv = (s[:, 0] > s[:, 1]) & (a.min(1) > 0)
        s[inv, :] = (mass[inv] / a[inv].sum(1))[:, None]
    assert np.allclose(mass, (a * s).sum(1), atol=1.0e-7, rtol=1.0e-12)
    for i, (area, sal) in enumerate(zip(a, s)):
        if i in range(*region.indices(len(a))):
            block.set_cell(i, area.tolist(), sal.tolist())
