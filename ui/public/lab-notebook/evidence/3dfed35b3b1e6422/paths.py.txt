"""Locate measured 20 m paths excluded by the permanently mobile water mask."""

from contextlib import chdir

import numpy as np
from matplotlib.colors import BoundaryNorm

from original import (
    BASE,
    GRIDS,
    PERIODS,
    THRESHOLD,
    H,
    coords,
    frozen,
    mesh,
    old_profile,
    physical,
    read,
    terrain,
)

plt = terrain.plt
STEP = terrain.STEP
STAGES = (-3.0, -2.0, -1.5, -1.0, -0.5, 0.0, 1.5)


def surveyed_bed():
    with chdir(BASE):
        z, receipt = terrain.bed()
        assert all(x["nominal_year"] == 2019 for x in receipt.values())
    return z


def label_owners(dx, assign):
    keep, _deep, target = assign
    grid = physical(dx).grid
    ix = np.full(grid.wet.shape, -1, dtype=np.int32)
    ix[grid.wet] = np.arange(len(grid.storage))
    y, x = np.unravel_index(target[keep], keep.shape)
    labels = np.full(keep.shape, -1, dtype=np.int32)
    labels[keep] = ix[y // (dx // STEP), x // (dx // STEP)]
    assert (labels[keep] >= 0).all()
    return labels


def controls(z, labels, deep, fields):
    g = fields.grid
    n = len(g.storage)
    core = old_profile(g.dx)
    assert np.array_equal(np.bincount(labels[deep], minlength=n) * STEP**2, core)
    ids = labels >= 0
    assert np.array_equal(
        np.bincount(labels[ids & (z < 0)], minlength=n) * STEP**2, g.storage
    )
    peaks = {}
    for h, expected in zip(mesh.LEV, fields.curve, strict=True):
        vol = np.bincount(
            labels[ids], weights=np.maximum(h - z[ids], 0.0) * STEP**2, minlength=n
        )
        diff = abs(vol - expected)
        assert diff.sum() < 1.0 and diff.max() < 0.1
        peaks[str(h)] = float(diff.max())
    return {
        "area_m2": g.storage.sum(),
        "volume_m3": fields.curve[30].sum(),
        "levels": len(peaks),
        "max_per_cell_m3": max(peaks.values()),
    }


def perimeter(labels, owner):
    y, x = np.nonzero(labels == owner)
    own, other = [], []
    for u, v in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        a, b = y + u, x + v
        m = (a >= 0) & (a < len(labels)) & (b >= 0) & (b < labels.shape[1])
        here = y[m] * labels.shape[1] + x[m]
        there = a[m] * labels.shape[1] + b[m]
        use = (labels.ravel()[there] >= 0) & (labels.ravel()[there] != owner)
        own.extend(here[use])
        other.extend(there[use])
    return np.asarray(own), np.asarray(other)


def profile(z, deep, wet, fields, labels, owner):
    g = fields.grid
    y, x = np.nonzero(labels == owner)
    center = coords(g)[owner]
    radius = np.hypot(
        terrain.X0 + (x + 0.5) * STEP - center[0],
        terrain.Y0 + (y + 0.5) * STEP - center[1],
    )
    a, b = perimeter(labels, owner)
    bed = np.maximum(z.ravel()[a], z.ravel()[b])
    both = deep.ravel()[a] & deep.ravel()[b]
    active = (g.a == owner) | (g.b == owner)
    area = g.area[active].sum()
    width = np.sum(g.area[active] / g.depth[active])
    assert (
        abs(area + STEP * np.sum(bed[both])) < 0.01
        and abs(width - STEP * sum(both)) < 0.01
    )
    connected = deep[y, x]
    support = {}
    for h, w in wet.items():
        m = w.ravel()[a] & w.ravel()[b]
        signed = h - bed[m]
        assert np.all(signed > 0)
        face_area = STEP * signed.sum()
        support[str(h)] = {
            "wetted_plan_m2": int(w[y, x].sum()) * STEP**2,
            "wet_border_m": int(m.sum()) * STEP,
            "area_m2": face_area,
            "core_contact_m2": STEP * np.sum(h - bed[m & both]),
            "area_over_active_reference": face_area / area,
            "neighboring_owners": len(np.unique(labels.ravel()[b[m]])),
        }
    return {
        "owner": int(owner),
        "active_width_m": width,
        "active_area_m2": area,
        "mobile_m2": int(connected.sum()) * STEP**2,
        "mobile_m3": -(STEP**2) * np.sum(z[y[connected], x[connected]]),
        "mean_water_m2": g.storage[owner],
        "mean_volume_m3": fields.curve[30, owner],
        "farthest_m": float(radius.max()),
        "support": support,
    }


def thumbnail(ax, z, deep, labels, hot, job):
    owner = hot["pair"][np.argmax(hot["storage_m2"])]
    y, x = np.nonzero(labels == owner)
    sy = slice(max(0, min(y) - 35), min(len(z), max(y) + 36))
    sx = slice(max(0, min(x) - 35), min(z.shape[1], max(x) + 36))
    bounds = [(terrain.X0 + v * STEP) / 1000 for v in (sx.start, sx.stop)] + [
        (terrain.Y0 + v * STEP) / 1000 for v in (sy.start, sy.stop)
    ]
    levels = [-16, -10, -6, -4, -3, -2, -1, -0.5, 0, 0.5, 1, 1.5, 2, 3]
    cmap = plt.get_cmap("terrain")
    norm = BoundaryNorm(levels, cmap.N)
    h = ax.imshow(
        z[sy, sx],
        origin="lower",
        extent=bounds,
        norm=norm,
        cmap=cmap,
        interpolation="nearest",
    )
    m0 = labels[sy, sx] == owner
    md = deep[sy, sx]
    xx = (terrain.X0 + STEP * (np.arange(sx.start, sx.stop) + 0.5)) / 1000
    yy = (terrain.Y0 + STEP * (np.arange(sy.start, sy.stop) + 0.5)) / 1000
    ax.contour(xx, yy, md, levels=[0.5], colors="#2b1533", linewidths=0.65)
    ax.contour(xx, yy, m0, levels=[0.5], colors="#ff0067", linewidths=1.7)
    p, q = np.array(hot["face_RD_m"]) / 1000.0
    ax.plot(
        p, q, marker="*", markersize=12, markerfacecolor="#fff9e5", markeredgecolor="k"
    )
    ax.set_title(job, loc="left", fontsize=11)
    ax.set_xlabel("RD New easting (km)", fontsize=9)
    ax.set_ylabel("Northing (km)", fontsize=9)
    ax.set_facecolor("#f0efe9")
    ax.tick_params(labelsize=8)
    return h


def panorama(z, jets):
    fig = plt.figure(figsize=(14, 7.2), layout="constrained")
    space = fig.add_gridspec(2, 2, width_ratios=(1.55, 1))
    ax = fig.add_subplot(space[:, 0])
    values = np.ma.masked_where(~np.isfinite(z), z)
    limits = (30, 80, 375, 412.5)
    ax.imshow(
        values,
        extent=limits,
        origin="lower",
        cmap="Blues_r",
        vmin=-18,
        vmax=0.5,
        interpolation="nearest",
    )
    ax.set_title("A    Eastern Scheldt, 2019 measured bed", loc="left", fontsize=12)
    ax.set_xlabel("RD New easting (km)")
    ax.set_ylabel("Northing (km)")
    cells = physical(100).grid
    pts = coords(cells)[cells.portals] / 1000
    ax.scatter(pts[:, 0], pts[:, 1], s=9, c="#d87916", label="Three barrier openings")
    for n, (xy, title) in enumerate(jets):
        x, y = np.array(xy) / 1000
        ax.plot(
            x,
            y,
            marker="*",
            markersize=12,
            markerfacecolor="#fff9e5",
            markeredgecolor="k",
        )
        ax.annotate(
            title,
            (x, y),
            xytext=(23, 5 if n else -25),
            textcoords="offset points",
            fontsize=10,
            bbox={"fc": "#fffbef", "ec": "none", "pad": 1.5},
            arrowprops={"arrowstyle": "-", "color": "#401640"},
        )
    for k, key in enumerate(H.TARGETS):
        x, y = np.asarray(terrain.positions()[key]) / 1000
        ax.scatter(x, y, c="#267535", s=25, edgecolors="white")
        ax.annotate(
            ("Binnen", "Stavenisse", "Marollegat")[k],
            (x, y),
            xytext=(4, -15 if k != 1 else 7),
            textcoords="offset points",
            fontsize=8,
            bbox={"fc": "white", "alpha": 0.8, "ec": "none"},
        )
    ax.set_facecolor("#f0efe9")
    ax.legend(fontsize=9, loc="lower left")
    return fig, space


def inspect():
    lock = frozen("owner")
    z = surveyed_bed()
    assign = mesh.owners(z, THRESHOLD)
    _, deep, _ = assign
    wet = {h: terrain.component_wet(z, h) for h in STAGES}
    assert np.array_equal(wet[-3.0], deep)
    reports = {}
    details = {}
    for dx in GRIDS:
        fields = physical(dx)
        ids = label_owners(dx, assign)
        rpt = {"audit": controls(z, ids, deep, fields)}
        for period in PERIODS:
            name = f"ref-{period}-{dx}.json"
            original = read(name)
            assert original["supported"] and original["identity"] == frozen("trace")
            hot = original["probes"]["scored"]["extreme"]
            data = [profile(z, deep, wet, fields, ids, o) for o in hot["pair"]]
            main = data[np.argmax(hot["storage_m2"])]
            ratio = main["support"]["0.0"]["area_over_active_reference"]
            rpt[period] = {
                "hot": hot,
                "owners": data,
                "main": main["owner"],
                "mean_aperture_ratio": ratio,
            }
            details[(dx, period)] = (hot, ids)
            print(
                dx,
                period,
                main["owner"],
                main["mean_water_m2"],
                main["active_width_m"],
                round(ratio, 3),
                main["support"]["0.0"],
                flush=True,
            )
        reports[dx] = rpt
    eligible = all(
        reports[dx]["continuous"]["mean_aperture_ratio"] >= 5.0 for dx in GRIDS
    )
    H.save("owners", {"lock": lock, "material": eligible, "grids": reports})
    jobs = [
        ((100, "continuous"), "B", "100 m, ordinary tide"),
        ((200, "pia"), "C", "200 m, Storm Pia"),
    ]
    jets = [(details[key][0]["face_RD_m"], letter) for key, letter, _ in jobs]
    fig, grid = panorama(z, jets)
    right = []
    for j, (key, letter, label) in enumerate(jobs):
        hot, ids = details[key]
        ax = fig.add_subplot(grid[j, 1])
        h = thumbnail(ax, z, deep, ids, hot, f"{letter}    Local bed, {label}")
        right.append(ax)
    bar = fig.colorbar(h, ax=right, orientation="vertical", shrink=0.9, pad=0.02)
    bar.set_label("Local bed relative to NAP (m)")
    fig.suptitle(
        "A single model face can carry water for a much larger flat", fontsize=16
    )
    fig.supxlabel(
        "Stars mark peak faces    •    Pink outlines the assigned storage    •    Black outlines the connected core below −3 m NAP",
        fontsize=10,
    )
    fig.savefig("owners.png", dpi=126)
    plt.close(fig)


if __name__ == "__main__":
    inspect()
