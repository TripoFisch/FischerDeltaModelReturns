"""Recover measurement centres from the government survey's original PDF paths."""

import json
from ctypes import byref, c_float, c_int, c_uint
from pathlib import Path

import numpy as np
import pypdfium2 as pdf
import pypdfium2.raw as ffi
from scipy.optimize import linear_sum_assignment

from alviso_documents import STORE, freeze, sha

SOURCE = STORE / "survey.pdf"
PAIR = STORE / "gate-pairs.npz"
BLUE = (64, 199, 244)
RED = (242, 96, 33)
INK = (35, 31, 32)


def write(name, item):
    target = Path(name + ".json")
    assert target.name == name + ".json" and not target.exists()
    target.write_text(json.dumps(item, indent=2, allow_nan=False) + "\n")


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def lock(name):
    m = Path(name + ".sha256")
    for row in m.read_text().splitlines():
        digest, f = row.split("  ", 1)
        assert Path(f).name == f and sha(Path(f)) == digest, f
    return sha(m)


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


def fit_ticks(points):
    lo = np.min(points[2], axis=0)
    hi = np.max(points[1], axis=0)
    assert np.allclose(lo, [84.408, 476.915], atol=0.001)
    assert np.allclose(hi, [393.315, 712.488], atol=0.001)
    x = np.array(
        [
            p[0, 0]
            for p in points
            if len(p) == 2
            and np.ptp(p[:, 0]) < 0.01
            and 2.4 < np.ptp(p[:, 1]) < 2.6
            and min(p[:, 1]) > 470
        ]
    )
    y = np.array(
        [
            p[0, 1]
            for p in points
            if len(p) == 2
            and np.ptp(p[:, 1]) < 0.01
            and 1.8 < np.ptp(p[:, 0]) < 2.0
            and min(p[:, 1]) > 470
        ]
    )
    assert x.shape == y.shape == (14,)
    x = np.sort(x).reshape(7, 2)
    y = np.sort(y).reshape(7, 2)
    np.testing.assert_allclose(x[:, 0], x[:, 1], rtol=0.0, atol=0.01)
    np.testing.assert_allclose(y[:, 0], y[:, 1], rtol=0.0, atol=0.01)
    scale = np.array([3.0, 80.0]) / (hi - lo)
    dx = max(abs((x[:, 0] - lo[0]) * scale[0] - np.arange(0, 3.5, 0.5)))
    dy = max(abs((y[:, 0] - lo[1]) * scale[1] - np.arange(10.0, 80.0, 10.0)))
    assert dx < 0.001 and dy < 0.02
    return (
        lo,
        hi,
        scale,
        {
            "box_points": [lo.tolist(), hi.tolist()],
            "tick_deviation_ft": dx,
            "tick_deviation_cfs": dy,
        },
    )


def calibrated(head):
    # SIR 2007-5005 Eqs 1, 4 & 5. Head in ft. Page 6 and Fig 6 resolve
    # the duplicated '<' sign in the second threshold on page 5.
    kl = np.where(head < 0.63, 49.7 * np.exp(-6.47 * head), 1.90 * head - 0.32)
    return 4.0 * np.pi * np.sqrt(2.0 * 32.2 * head / (1.0 + kl))


def digitize(page):
    elements = list(page.get_objects(filter=[ffi.FPDF_PAGEOBJ_PATH]))
    assert all(o.level == 0 for o in elements)
    contours = [path(k) for k in elements]
    lo, hi, scale, calibration = fit_ticks(contours)
    blue = []
    stroke = []
    red = []
    size = []
    for o, shape in zip(elements, contours, strict=True):
        if (
            len(shape) != 5
            or min(np.ptp(shape, axis=0)) < 8.7
            or not np.all((shape >= lo) & (shape <= hi))
        ):
            continue
        (fill, line), on, pen = colors(o)
        centre = 0.5 * (shape.min(0) + shape.max(0))
        radius = 0.5 * np.ptp(shape, axis=0)
        vertices = abs((shape[:4] - centre) / radius)
        np.testing.assert_allclose(shape[0], shape[-1], atol=0.01, rtol=0.0)
        if fill == BLUE and line == INK and bool(on) != pen:
            np.testing.assert_allclose(vertices.sum(1), 1.0, atol=0.02, rtol=0.0)
            if on:
                blue.append(centre)
                size.append(radius)
            else:
                stroke.append(centre)
        elif line == RED and not on and pen:
            np.testing.assert_allclose(vertices, 1.0, atol=0.02, rtol=0.0)
            red.append(centre)
        else:
            raise ValueError("unrecognized marker")
    np.testing.assert_allclose(blue, stroke, rtol=0.0, atol=0.01)
    assert len(blue) == len(red) >= 6
    m = (np.array(blue) - lo) * scale
    p = (np.array(red) - lo) * scale
    pair, c = linear_sum_assignment(abs(m[:, 0, None] - p[None, :, 0]))
    np.testing.assert_array_equal(pair, np.arange(len(blue)))
    disagreement = abs(p[c, 0] - m[:, 0])
    deviation = abs(calibrated(p[:, 0]) - p[:, 1])
    # Equal-head measurements can share the same ideal fitted square.
    err = abs(calibrated(m[:, 0]) - p[c, 1])
    sigma = np.max(size, axis=0) * scale
    keep = np.unique(m, axis=0, return_index=True)[1]
    stats = {
        "raw_symbols": len(m),
        "unique_centres": len(keep),
        "unambiguous_head_pairs": int((disagreement < 0.002).sum()),
        "duplicates": len(m) - len(keep),
        "maximum_x_disagreement_ft": float(max(disagreement)),
        "marker_radius": sigma.tolist(),
        "equation_error_at_square_x_cfs": float(max(deviation)),
        "equation_error_at_diamond_x_cfs": float(max(err)),
        "ticks": calibration,
    }
    assert max(disagreement) < 0.002 and max(deviation) < 0.25 and max(err) < 0.25
    keep = keep[np.argsort(m[keep, 0], kind="stable")]
    assert len(keep) >= 6 and len(np.unique(m[keep, 0])) >= 3
    stats.update(
        unique_heads=len(np.unique(m[keep, 0])),
        low=int((m[keep, 0] < 0.63).sum()),
        high=int((m[keep, 0] > 0.63).sum()),
        minmax_ft=[min(m[keep, 0]), max(m[keep, 0])],
    )
    return m[keep], p[c][keep], sigma, stats


def main():
    assert not PAIR.exists()
    h = lock("read")
    receipt = read("receipt-survey")
    assert (
        freeze() == receipt["identity"]
        and receipt["valid"]
        and sha(SOURCE) == receipt["sha256"]
    )
    with pdf.PdfDocument(SOURCE) as file:
        assert len(file) == 19
        page = file[12]
        assert tuple(page.get_size()) == (612.0, 792.0)
        measured, fitted, sigma, stats = digitize(page)
        page.close()
    np.savez_compressed(
        PAIR,
        head=measured[:, 0],
        observed=measured[:, 1],
        calculated=fitted[:, 1],
        uncertainty=sigma,
    )
    result = {
        "lock": h,
        "file": PAIR.name,
        "sha256": sha(PAIR),
        "pdf_sha256": sha(SOURCE),
        "pdf_page": 13,
        "number": "Figure 5",
        "x": "pond minus rack water level in ft",
        "y": "per-pipe flow in cubic ft/s",
        "legend": "filled cyan diamonds are observations, orange open squares are predictions",
        "evidence": stats,
    }
    write("markers", result)
    print(stats)


if __name__ == "__main__":
    main()
