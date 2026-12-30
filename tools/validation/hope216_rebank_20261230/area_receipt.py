"""Project each charged fine rectangle once in the New Hope observation plane."""

from pyproj.enums import TransformDirection
import numpy as np
from rebank_inputs import HERE, read, sha, emit
from cell_owner import geometry, assess, snapshots, show, gate
from pixel_overlaps import synthetic, grid_weights
from compare import back
from margin import BOX_ALL


def footprint(g):
    ny, nx = g["surface"].shape
    lat = 38.27 - np.arange(ny + 1)[:, None] * 0.0001
    lon = -121.51 + np.arange(nx + 1)[None, :] * 0.0001
    x, y = back.transform(
        *np.broadcast_arrays(lon, lat), direction=TransformDirection.INVERSE
    )
    wettable = np.isfinite(g["surface"])
    west, bottom, right, top = BOX_ALL
    height, width = g["use"].shape
    assert right - west == 30 * width and top - bottom == 30 * height
    assert (np.abs((g["u"] - west - 15.0) % 30.0) < 0.001).all()
    assert (np.abs((top - g["v"] - 15.0) % 30.0) < 0.001).all()
    matrix, area = grid_weights(x, y, wettable, west, top, 30.0, (height, width))
    residual = np.abs(np.asarray(matrix.sum(axis=0)).ravel() * 900.0 - area)
    coverage = np.asarray(matrix.sum(axis=1)).ravel()
    info = dict(
        nonzero=matrix.nnz,
        rows=matrix.shape[0],
        sources=matrix.shape[1],
        source_m2=[float(t) for t in np.percentile(area, [0, 50, 100])],
        max_error_m2=float(residual.max()),
        max_cell=float(coverage.max()),
        partly_observed=int(((coverage > 1.0e-12) & (coverage < 1.0 - 1.0e-12)).sum()),
        supported=int((coverage > 1.0e-12).sum()),
    )
    return wettable, matrix, area, info


def fraction(g, projection, h):
    mask, weights, area, _ = projection
    adm = g["surface"][mask] < h
    raw = weights @ adm.astype(float)
    assert raw.min() >= 0 and raw.max() < 1.0 + 1.0e-10
    raw = np.clip(raw, 0.0, 1.0)
    source = float(area[adm].sum())
    observed = float(raw.sum()) * 900.0
    residual = abs(source - observed)
    assert residual < 0.0001 * 900.0
    field = raw.reshape(g["use"].shape)
    outside = float(field[~g["use"]].sum()) * 900.0
    return field[g["use"]], dict(
        projected_m2=source,
        observed_m2=observed,
        omitted_m2=outside,
        area_error_m2=residual,
    )


def projected(g, projection):
    for step, views, info in snapshots(g):
        visible, summary = fraction(g, projection, step["h"])
        assert not step["remaining_m3"] == 0 or not visible.any()
        delta = np.abs(visible - views["once"])
        summary.update(
            absolute_fraction_change=float(delta.sum()),
            binary_changes=int(((visible > 0.5) != (views["once"] > 0.5)).sum()),
            planar_difference_m2=summary["projected_m2"] - info["planar_m2"],
        )
        views["area"] = visible
        info["intersection"] = summary
        yield step, views, info


def run():
    controls = synthetic()
    g = geometry()
    projection = footprint(g)
    evidence = assess(g, projected(g, projection))
    previous = read(HERE / "owner.json")
    for rate, views in evidence["scores"].items():
        for day, r in views.items():
            assert all(
                previous["scores"][rate][day][k] == r[k]
                for k in ("once", "center", "symmetric", "single_symmetric")
            )
    evidence.update(
        overlap=projection[3],
        checks=controls,
        earlier=sha(HERE / "owner.json"),
        gates={
            k: gate(evidence, "area", k)
            for k in ("center", "symmetric", "once", "single_symmetric")
        },
    )
    return evidence


if __name__ == "__main__":
    result = run()
    show(result)
    print(result["overlap"])
    for k in ("area_error_m2", "planar_difference_m2", "omitted_m2", "binary_changes"):
        print(k, max(abs(z["intersection"][k]) for z in result["ledger"]))
    emit(result, "projection")
