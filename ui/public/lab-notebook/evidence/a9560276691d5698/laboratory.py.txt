"""Recover original chart paths with redundant marker, angle and energy checks.
Keep individual readings private. Summarize disagreements with independent plots.
"""

import json
from ctypes import byref, c_float, c_int, c_uint
from pathlib import Path

import numpy as np
import pypdfium2 as pdf
import pypdfium2.raw as ffi

from lab_source import STORE, freeze, sha


def path(o):
    matrix = o.get_matrix()
    points = []
    for j in range(ffi.FPDFPath_CountSegments(o)):
        line = ffi.FPDFPath_GetPathSegment(o, j)
        x, y = c_float(), c_float()
        assert ffi.FPDFPathSegment_GetPoint(line, byref(x), byref(y))
        points.append(matrix.on_point(x.value, y.value))
    pts = np.array(points)
    return pts


def colors(o):
    col = []
    for f in (ffi.FPDFPageObj_GetFillColor, ffi.FPDFPageObj_GetStrokeColor):
        c = [c_uint() for _ in range(4)]
        assert f(o, *map(byref, c))
        col.append(tuple(i.value for i in c[:3]))
    a, b = c_int(), c_int()
    assert ffi.FPDFPath_GetDrawMode(o, byref(a), byref(b))
    return tuple(col), int(a.value), bool(b.value)


FRAMES = {
    3: (13, (173.22, 277.44), (467.46, 461.40), (300.0, 0.12)),
    4: (14, (168.12, 518.22), (473.64, 709.38), (300.0, 0.12)),
    5: (14, (161.28, 194.64), (475.50, 390.72), (300.0, 100.0)),
    6: (15, (170.40, 466.74), (472.56, 655.50), (0.12, 300.0)),
    11: (19, (144.72, 493.98), (487.56, 708.18), (100.0, 5.0)),
    12: (20, (158.70, 460.20), (505.62, 677.1), (100.0, 10.0)),
}
COLORS = {(255, 0, 0): 0, (0, 128, 0): 2, (0, 0, 255): 4}
G = 32.18503937007874  # ft/s^2, same as the Sturgeon gravity constant
AREA = 100.0
D2 = 4 * AREA / np.pi
FLOOR = 0.004  # two 0.0005 ft point readings, at 1:4, conservative full-increment bound
OPENING = {0: 0.012, 2: 0.008, 4: 0.005}


def lock(name):
    p = Path(name)
    for line in p.read_text().splitlines():
        h, k = line.split("  ", 1)
        assert sha(Path(k)) == h, k
    return sha(p)


def save(name, row):
    with Path(name).open("x") as out:
        out.write(json.dumps(row, indent=2, allow_nan=False) + "\n")


def axes(fig):
    _, left, right, ranges = FRAMES[fig]
    scale = np.array(ranges) / (np.array(right) - left)
    return np.array(left), scale


def objects(book, n):
    p = book[n - 1]
    result = []
    for obj in p.get_objects(filter=[ffi.FPDF_PAGEOBJ_PATH]):
        (fill, stroke), f, s = colors(obj)
        result.append((fill if f else None, stroke if s else None, path(obj)))
    p.close()
    return result


def crossplots(items):
    left, scale = axes(6)
    check = []
    for fill, stroke, xy in items:
        if stroke == fill == (255, 0, 0):
            check.append(((xy.max(0) + xy.min(0)) / 2 - left) * scale)
    assert len(check) == 5 and min(check[4]) > -0.1 and max(check[4]) < 1
    return np.array(check[:4])[:, ::-1]


def series(items, n):
    # Each of the four readings appears both as a vertex of the line and a symbol.
    # One object can thus recover a point partially covered by the following trace.
    for j, (fill, rgb, xy) in enumerate(items):
        if rgb not in COLORS or fill or len(xy) != 6:
            continue
        fig = (
            3
            if n == 13
            else 4
            if n == 14 and xy[0, 1] > 500
            else 5
            if n == 14
            else 11
            if n == 19
            else 12
        )
        left, scale = axes(fig)
        assert np.allclose(xy[1:5:2], xy[2:6:2])
        main = xy[[0, 1, 3, 5], :]
        markers = []
        fills = []
        for m in range(4):
            ink, stroke, coords = items[j + 1 + m]
            assert stroke == rgb and ink in ((255, 255, 255), rgb)
            assert len(coords) == {0: 13, 2: 5, 4: 4}[COLORS[rgb]]
            markers.append(np.stack((coords.min(0), coords.max(0))))
            fills.append(ink)
        markers = np.array(markers)
        assert len(set(fills)) == 1
        filled = fills[0] == rgb
        depth = {3: 0, 4: 1, 5: int(filled), 11: int(not filled), 12: int(not filled)}[
            fig
        ]
        assert filled or fig >= 5
        centers = markers.mean(1)
        sizes = (markers[:, 1, :] - markers[:, 0, :]) / 2
        relative = np.abs(main - centers) / sizes
        assert np.max(relative) < 1
        yield (
            (fig, COLORS[rgb], depth),
            (
                (main - left) * scale,
                np.max(sizes, axis=0) * scale,
                float(np.max(relative)),
            ),
        )


def decode():
    f = STORE / "cs29.pdf"
    r = json.loads(Path("receipt-cs29.json").read_text())
    assert sha(f) == r["sha256"] and freeze() == r["identity"]
    book = pdf.PdfDocument(f)
    traces = {}
    for n in (13, 14, 19, 20):
        for key, panel in series(objects(book, n), n):
            assert key not in traces
            traces[key] = panel
    assert len(traces) == 24
    fig6 = crossplots(objects(book, 15))
    book.close()
    out = {}
    for i in (0, 2, 4):
        for d in (0, 1):
            qh, rad, frac = traces[3 + d, i, d]
            qang, angle_rad, _ = traces[5, i, d]
            ak, k_rad, _ = traces[11, i, d]
            aw, w_rad, _ = traces[12, i, d]
            q, h = qh.T
            a, k, w = qang[:, 1], ak[:, 1], aw[:, 1]
            assert min(q) > 0 and min(np.diff(q)) > 0 and min(h) > 0
            dq = max(abs(q - qang[:, 0]))
            da = max(max(abs(a - ak[:, 0])), max(abs(a - aw[:, 0])))
            assert dq < rad[0] and da < angle_rad[1], (i, d, dq, da, rad, angle_rad)
            v = (q / AREA) ** 2 / (2 * G)
            lo, hi = [
                (h + sign * (rad[1] + FLOOR))
                * 2
                * G
                / ((q - sign * rad[0]) / AREA) ** 2
                for sign in (-1, 1)
            ]
            miss = (k + k_rad[1] < lo) | (k - k_rad[1] > hi)
            loading = w * q**2 / (G * D2 * AREA)
            audit = {
                "flow_marker_half_width_cfs": rad[0],
                "head_marker_half_width_ft": rad[1],
                "max_marker_center_fraction": frac,
                "angle_flow_check_max_cfs": dq,
                "weight_loss_angle_check_max_deg": da,
                "flow_check_ok": bool(dq < rad[0]),
                "angle_check_ok": bool(da < angle_rad[1]),
                "ratio_marker_half_width": k_rad[1],
                "loss_ratio_error_max": max(abs(h / v - k)),
                "loss_ratio_inconsistent_indices": np.where(miss)[0].tolist(),
                "max_fractional_weight_spread": np.ptp(loading) / np.mean(loading),
                "equal_arm_weight_head_median_ft": np.median(loading),
                "reported_min_opening_head_ft": OPENING[i],
                "weight_ratio_marker_half_width": w_rad[1],
            }
            if (i, d) == (0, 1):
                diff = np.max(abs(qh - fig6), axis=0)
                audit["redundant_high_no_inserts_error_cfs_ft"] = diff.tolist()
                assert np.all(diff < rad)
            out[i, d] = {
                "flow": q,
                "system_head": h,
                "kinetic": v,
                "angle": a,
                "ratio": k,
                "weight": w,
                "weight_ft": loading,
                "checks": audit,
            }
    return out


def main():
    identity = lock("vectors.sha256")
    traces = decode()
    arrays = {
        f"{k}_{i}_{d}": v
        for (i, d), z in traces.items()
        for k, v in z.items()
        if k != "checks"
    }
    dest = STORE / "laboratory.npz"
    assert not dest.exists()
    np.savez_compressed(dest, **arrays)
    checks = {f"inserts_{i}_head_{d}": z["checks"] for (i, d), z in traces.items()}
    save(
        "vectors.json",
        {
            "identity": identity,
            "frames": FRAMES,
            "private": sha(dest),
            "pairs": sum(len(z["flow"]) for z in traces.values()),
            "gauge_allowance_ft": FLOOR,
            "independent": checks,
        },
    )
    print(
        "six series",
        len(traces),
        "ratio conflicts",
        sum(len(z["loss_ratio_inconsistent_indices"]) for z in checks.values()),
    )


if __name__ == "__main__":
    main()
