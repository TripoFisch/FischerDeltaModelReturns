"""Match West parcel storage using complete survey cells beyond high-water buffers."""

import json, numpy as np
from scipy.ndimage import label, distance_transform_edt
from tide_gate import profile
from sherman import SCR, HERE, save
from region_review import csv_rows


def blocks(x, k):
    a, b = x.shape
    return (
        x[: a // k * k, : b // k * k]
        .reshape(a // k, k, b // k, k)
        .transpose(0, 2, 1, 3)
        .reshape(a // k, b // k, k * k)
    )


def screen(sizes=(20, 40), out="dutch-grid", shift=0, folder=SCR):
    z, t, rc, bins, centers, marks, both, poly = profile()
    mask = bins["west"]
    q = json.loads((HERE / "dutch-mouth.json").read_text())
    a, b = q["portal_m"]
    fine = json.loads((HERE / "dutch-lidar-connected.json").read_text())
    items = [
        s for s in fine["steps"] if s["adjacency"] == 4 and 0.5 <= s["stage_m"] <= 2.6
    ]
    stats = []
    trace = []
    for dx in sizes:
        k = int(dx // 2)
        sl = np.where(mask)
        x0, y0 = min(sl[1]), min(sl[0])
        x0 += int(shift * k)
        y0 += int(shift * k)
        row = slice(y0, max(sl[0]) + 1)
        col = slice(x0, max(sl[1]) + 1)
        wet = blocks(mask[row, col], k)
        zz = blocks(z[row, col], k)
        ok = wet.all(2)
        ny, nx = ok.shape
        xx, yy = t * tuple(
            np.meshgrid(x0 + (np.arange(nx) + 0.5) * k, y0 + (np.arange(ny) + 0.5) * k)
        )
        offsets = [(0, -1), (0, 1), (1, 0), (-1, 0)]
        # Require an uncovered perimeter, actual low point on the boundary,
        # and contact with the same water as the independent portal.
        bounds = np.pad(ok, 1)
        fine_labels, _ = label(z <= -0.35)
        c, r = (~t) * (a, b)
        base = fine_labels[int(r), int(c)]
        assert base > 0
        flooded = blocks(fine_labels[row, col] == base, k).reshape(ny, nx, k, k)
        ports = []
        for side, (dr, dc) in enumerate(offsets):
            outer = ok & ~bounds[1 + dr : ny + 1 + dr, 1 + dc : nx + 1 + dc]
            edge = (
                flooded[:, :, :, 0],
                flooded[:, :, :, -1],
                flooded[:, :, -1, :],
                flooded[:, :, 0],
            )[side]
            for i, j in zip(*np.where(outer & edge.any(2))):
                dist = np.hypot(xx[i, j] + dc * dx / 2 - a, yy[i, j] - dr * dx / 2 - b)
                ports.append(
                    (float(dist), int(i), int(j), side, int(edge[i, j].sum()) * 2)
                )
        for quant in (0.5, 0.25):
            bed = np.quantile(zz, quant, axis=2)
            bed[~ok] = np.nan
            option = [p for p in ports if bed[p[1:3]] < 0.5]
            if not option:
                print("No low port", dx, quant)
                continue
            dist, i, j, side, width = min(option)
            name = str(dx) + "q" + str(int(100 * quant))
            norms = []
            for m in items:
                h = m["stage_m"]
                cells, n = label(bed <= h)
                chosen = cells[i, j]
                ww = (cells == chosen) & (chosen > 0)
                volume = float((h - bed[ww]).sum() * dx * dx)
                area = int(ww.sum()) * dx * dx
                ref = m["west"]
                fvol = ref["volume_above_surface_m3"]
                fa = ref["area_m2"]
                norms.append([abs(volume - fvol), fvol, abs(area - fa), fa])
                trace.append(
                    dict(
                        grid=name,
                        stage=h,
                        area_m2=area,
                        target_m2=fa,
                        m3=volume,
                        target_m3=fvol,
                        unlinked_m2=int(((bed <= h) & ~ww).sum()) * dx**2,
                        regions=n,
                    )
                )
            l, r, u, v = np.sum(norms, axis=0)
            report = dict(
                grid=name,
                eligible=int(ok.sum()),
                partial=int((wet.any(2) & ~ok).sum()),
                cells=int(ww.sum()),
                port_distance=dist,
                width=width,
                bed=bed[i, j],
                side=side,
                storage_fraction=l / r,
                area_fraction=u / v,
                relative_score=(l / r + u / v) / 2,
            )
            stats.append(report)
            bed[~ww] = np.nan
            np.savez(
                folder / ("parcel-" + name + ".npz"),
                bed=bed[::-1],
                dx=dx,
                x=xx[0, 0] - dx / 2,
                y=yy[-1, 0] - dx / 2,
                port=(ny - 1 - i) * nx + j,
                side=side,
            )
    csv_rows(out, stats)
    csv_rows(out + "-curves", trace)
    for r in sorted(stats, key=lambda r: r["relative_score"]):
        print(r)


if __name__ == "__main__":
    screen()
