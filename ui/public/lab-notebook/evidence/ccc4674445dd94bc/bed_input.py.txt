"""Reconstruct archived shear, bed stress and surface exposure without new inputs."""

from types import SimpleNamespace

import h5py
import numpy as np
from acquire import FIRST, PROPERTIES, SUPPORT, ensure, name, read
from audit import save, utc
from directional import reduce_layers
from fdmr_plugins.fvcom.layout import read_layout
from march_inputs import parser, prepare
from penetration import winds
from receipt_grid import step
from scipy.sparse import csr_matrix, diags
from surface import read_flux
from transport_check import digest


def face_weights(p):
    mesh = p.env.data.fine
    triangles = mesh.tri
    pts = mesh.xy[triangles]
    a, b = pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0]
    share = abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 6.0
    matrix = csr_matrix(
        (np.repeat(share, 3), (triangles.ravel(), np.repeat(np.arange(len(triangles)), 3))),
        shape=(len(mesh.xy), len(triangles)),
    )
    mapped = p.g.G @ matrix
    weights = np.asarray(mapped.sum(axis=1)).ravel()
    ensure(np.allclose(weights, p.g.area, rtol=1e-8, atol=1e-5), "different control area")
    result = diags(1.0 / weights) @ mapped
    ensure(
        np.allclose(result @ np.ones(len(triangles)), 1.0, rtol=1e-12, atol=1e-12), "weight check"
    )
    return result


def metadata(folder):
    # prepare() and read_flux() check this exact issued archive first.
    path = folder / name(FIRST)
    layout = read_layout(path, names=("tauc",))
    with h5py.File(path) as source:
        x = source["tauc"]
        ensure(
            x.attrs["location"] == b"face"
            and x.attrs["units"] == b"m^2 s^-2"
            and x.attrs["long_name"] == b"bed stress magnitude from currents"
            and x.attrs["note2"] == b"dimensions are stress/rho",
            "unverified bed stress",
        )
        ensure(x.shape == (1, 102264), "bed coverage")
        missing = ("kh", "km", "avh", "viscofh", "kz", "viscofm", "q2", "q2l")
        ensure(not any(k in source for k in missing), "unreviewed mixing variables")
        initial = x[0]
    return layout, initial, missing


def load(p):
    net, sun, source = read_flux(p)
    area = face_weights(p)
    wind = winds(p)
    folder = p.a.raw
    layout, control, missing = metadata(folder)
    lo, hi = layout.span(("tauc",))
    summaries = {}
    current = []
    stress = {}
    sigma = p.env.data.sigma
    width = sigma.reshape(4, -1).sum(1)
    for i, k in enumerate(SUPPORT[:13]):
        frame = step(p.a, p.env.data, k)
        ensure(frame.time == p.times[i], "water timing")
        # Velocity differences are rotation invariant when squared on a
        # single source face. Do not cancel shear in adjacent channels.
        vel = [
            reduce_layers(sigma[:, None] * field, 4) / width[:, None]
            for field in (frame.u, frame.v)
        ]
        current.append(np.diff(np.stack(vel), axis=1))
        raw, start = read(folder, k)
        available = start <= lo and start + len(raw) >= hi
        ensure(available == (k in PROPERTIES), "unexpected stress support")
        if not available:
            continue
        values = layout.decode("tauc", raw, start)[0]
        if i == 0:
            ensure(np.array_equal(values, control), "wrong raw field")
        ensure(np.isfinite(values).all() and values.min() >= 0.0, "unknown bed stress")
        stress[i] = area @ values
        summaries[str(i)] = {
            "utc": utc(frame.time),
            "lead_hour": int(k),
            "raw_sha256": digest(values),
            "weighted_sha256": digest(stress[i]),
            "minimum": float(values.min()),
            "maximum": float(values.max()),
            "weighted_mean": float(np.average(stress[i], weights=p.g.area)),
        }
    ensure(set(stress) == {0, 4, 8, 12}, "incomplete bed input")
    delta = []
    for i in range(12):
        for f in (0.25, 0.75):
            midpoint = (1.0 - f) * current[i] + f * current[i + 1]
            delta.append(np.stack([area @ x for x in (midpoint**2).sum(0)]))
    shear = np.stack(delta)
    ensure(shear.shape == (24, 3, len(p.g.area)) and np.min(shear) >= 0.0, "shape of shear")
    info = {
        "source": source["source"],
        "field": "tauc",
        "units": "m^2 s^-2",
        "range": [lo, hi],
        "missing": list(missing),
        "records": summaries,
        "mean_square_velocity_sha256": digest(shear),
        "wind_sha256": digest(wind),
        "stress_intervals": [4 * (j // 8) for j in range(24)],
    }
    return SimpleNamespace(net=net, sun=sun, wind=wind, shear=shear, stress=stress, info=info)


if __name__ == "__main__":
    options = parser().parse_args()
    save(options.out, load(prepare(options)).info)
