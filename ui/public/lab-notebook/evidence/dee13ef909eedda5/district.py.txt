"""Landward volume and throughflow from the same connected sections."""

from __future__ import annotations

import numpy as np
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from prism_mesh import GEO, GRID, STORE, checksum, dump
from prism_modes import REF, VARIANTS, Basin, harmonic, registry, training

SOUTH = {
    "Dumbarton": 37.506,
    "San Mateo": 37.58,
    "Hunters Point": 37.716,
    "Oakland": 37.79,
}
NORTH = {"Richmond": 37.93, "San Pablo": 37.965}
STRAIT = {
    "Pinole": -122.35,
    "Davis Point": -122.25,
    "Carquinez": -122.22,
    "Suisun": -122.126,
    "Port Chicago": -122.038,
}
M3 = 0.3048**3


def component(allowed, adjacency, seed):
    assert allowed[seed]
    j = np.flatnonzero(allowed)
    _, label = connected_components(adjacency[j][:, j], directed=False)
    inside = np.zeros_like(allowed)
    inside[j] = label == label[np.searchsorted(j, seed)]
    return inside


def sections(basin, centers, step):
    """Landward components, cut flow positive inwards and east flow positive out."""
    x, y = centers.T
    lon, lat = GEO.transform(x, y)
    a, b = basin.a, basin.b
    end = int(a[basin.east][0])
    sx, sy = GRID.transform(-122.10, 37.46)
    south = int(np.argmin(np.hypot(x - sx, y - sy)))
    A = (basin.B @ basin.B.T).tocsr()
    choose = {k: component(lat < v, A, south) for k, v in SOUTH.items()}
    choose["Entrance"] = np.ones(basin.n, dtype=bool)
    choose.update({k: component(lat > v, A, end) for k, v in NORTH.items()})
    omissions = {}
    for k, v in STRAIT.items():
        allowed = (lat > 37.98) & (lon > v)
        if not allowed[end]:
            omissions[k] = "eastern endpoint already west of cut"
            continue
        choose[k] = component(allowed, A, end)
    rows = {}
    weights = []
    for site, land in choose.items():
        q = -(land.astype(float) @ basin.B)
        east = np.where(basin.east, -q, 0.0)
        flow = q + east
        lead = np.flatnonzero(flow)
        if site == "Entrance":
            assert np.array_equal(flow, basin.west)
        else:
            assert not flow[basin.west].any()
        assert not flow[basin.east].any()
        first = np.where(a[lead] < 0, b[lead], a[lead])
        second = b[lead]
        p = (centers[first] + centers[second]) * 0.5
        d = cKDTree(p)
        # This neighborhood count describes separated face groups, not topology.
        near = d.sparse_distance_matrix(d, step * 1.6, output_type="coo_matrix")
        count = connected_components(near, directed=False, return_labels=False)
        ol, ot = GEO.transform(p[:, 0], p[:, 1])
        rows[site] = {
            "landward_km2": float(basin.c[land].sum() / 1e6),
            "section_m2": float(basin.area[lead].sum()),
            "faces": len(lead),
            "separated_groups": int(count),
            "span_lonlat": [
                float(ol.min()),
                float(ot.min()),
                float(ol.max()),
                float(ot.max()),
            ],
            "eastern_faces": int(np.count_nonzero(east)),
            "crosses_south_return": bool(
                site in STRAIT and np.any((lat[first] > 37.98) != (lat[second] > 37.98))
            ),
        }
        weights.append((flow, east, land * basin.c))
    return rows, tuple(map(np.stack, zip(*weights))), omissions


def mixed(q, e, s, dt):
    """Integrate each sign excursion between neighboring linear roots.

    Flux has a piecewise-linear antiderivative. Use signed storage changes
    over the same reversal times. Ignore first and last truncated excursions.
    """
    t = np.flatnonzero((q[:-1] > 0) != (q[1:] > 0))
    assert len(t) > 50
    r = q[t] / (q[t] - q[t + 1])

    def amount(y):
        base = np.r_[0, np.cumsum((y[:-1] + y[1:]) * 0.5 * dt)]
        partial = dt * r * (y[t] + 0.5 * r * (y[t + 1] - y[t]))
        return np.diff(base[t] + partial)

    incoming = amount(q)
    out = amount(e)
    change = np.diff(s[t] + r * (s[t + 1] - s[t]))
    error = incoming - out - change
    report = {}
    for label, sign in [("flood", 1), ("ebb", -1)]:
        ix = incoming * sign > 0
        report[label] = {
            "count": int(ix.sum()),
            "mean_m3": float(sign * incoming[ix].mean()),
            "duration_h": float((np.diff(t + r) * dt / 3600)[ix].mean()),
            "interior_change_m3": float(sign * change[ix].mean()),
            "eastern_m3": float(sign * out[ix].mean()),
            "mean_abs_numerical_gap_m3": float(abs(error[ix]).mean()),
        }
    report["mean_absolute_m3"] = float(np.mean(abs(incoming)))
    report["mean_billion_ft3"] = float(report["mean_absolute_m3"] / M3 / 1e9)
    report["relative_numerical_gap"] = float(
        np.mean(abs(error)) / report["mean_absolute_m3"]
    )
    return report


def solve(name):
    t, law, _, coefs, _ = training("2022")
    basis, opt = VARIANTS[name]
    meta = registry()[basis]
    path = STORE / f"{basis}.npz"
    assert checksum(path) == meta["sha256"]
    mesh = np.load(path)
    basin = Basin(mesh, **opt)
    gauge = meta["stations"][REF]
    rows, (cut, exit_, sea), omitted = sections(basin, mesh["centers"], meta["spacing"])
    result = []
    for term, hz, amp in zip(law["names"], law["frq"], coefs, strict=True):
        w = 2 * np.pi * hz / 3600
        sol = basin.solve(w)
        scale = amp / sol.level[gauge["patch"]]
        v = cut @ sol.flow * scale
        east = exit_ @ sol.flow * scale
        stored = sea @ sol.level * scale
        difference = v - east - 1j * w * stored
        ratio = abs(difference) / np.maximum(1, abs(v) + abs(east) + w * abs(stored))
        assert np.max(ratio) < 1e-7, ratio
        result.append([v, east, stored])
        for i, row in enumerate(rows.values()):
            row["max_harmonic_gap"] = float(
                max(row.get("max_harmonic_gap", 0.0), ratio[i])
            )
            if term == "M2":
                row["M2"] = {
                    "in_m3_s": [float(v[i].real), float(v[i].imag)],
                    "east_m3_s": [float(east[i].real), float(east[i].imag)],
                    "stored_m3": [float(stored[i].real), float(stored[i].imag)],
                    "prism_m3": float(2 * abs(v[i]) / w),
                    "stored_peak_to_peak_m3": float(2 * abs(stored[i])),
                }
    data = np.stack(result)
    np.savez_compressed(
        STORE / f"district-{name}.npz",
        modes=data,
        sites=np.array(list(rows)),
        names=law["names"].astype(str),
    )
    # Use a single astronomical synthesis. Fifteen-minute samples are a
    # subsequence of the independently integrated 7.5-minute sensitivity.
    minutes = np.arange(t[0], t[-1] + 3600, 450)
    combined = []
    for block in np.array_split(minutes, 24):
        z = harmonic(block, law, gauge["lat"])
        combined.append(np.tensordot(z, data, axes=([1], [0])).real)
    table = np.vstack(combined)
    for j, site in enumerate(rows.values()):
        v = table[:, :, j].T
        coarse = mixed(*v[:, ::2], 900)
        fine = mixed(*v, 450)
        site["mixed"] = coarse
        site["half_step"] = fine
        site["mean_step_change_fraction"] = abs(
            coarse["mean_absolute_m3"] / fine["mean_absolute_m3"] - 1.0
        )
    return {"sections": rows, "omitted": omitted}


def test_integration():
    # A symmetric carrier, with a quarter of the inward flux lost upstream.
    omega = 2 * np.pi / 43200
    t = np.arange(0, 100 * 43200, 900)
    q = np.cos(omega * t)
    a = mixed(q, 0.25 * q, 0.75 * np.sin(omega * t) / omega, 900)
    for key in ("flood", "ebb"):
        np.testing.assert_allclose(a[key]["mean_m3"], 2 / omega, rtol=0.002)
        np.testing.assert_allclose(
            a[key]["interior_change_m3"], 1.5 / omega, rtol=0.002
        )


if __name__ == "__main__":
    result = {}
    for variant in ("parts", "heavy", "limited", "fine"):
        result[variant] = solve(variant)
        print(
            variant,
            [
                (k, round(s["mixed"]["mean_billion_ft3"], 2))
                for k, s in result[variant]["sections"].items()
            ],
            flush=True,
        )
    dump("district", result)
