"""Keep the fifth replay intact. Restore the vertical Oude Maas boundary and test mixing closures."""

import json
import sys
from itertools import pairwise
from unittest.mock import patch

import numpy as np
import rhine
from external import inputs
from flushing import stirring
from support import ROOT, save


def branch(p, t, shallow):
    # Match inlet sensor elevations to the three inflowing layers. Without
    # a middle record interpolate across depths. With no deep record use
    # the last available depth in that profile, never the grading station.
    def measure(z):
        series = rhine.gauge(p, "spijkenisse.oudemaas.brug", z)
        return rhine.interpolate(series, t, 600) if series else np.full(len(t), np.nan)

    mid, deep = measure(-450), measure(-900)
    count = [int(np.isfinite(q).sum()) for q in (mid, deep)]
    deep = np.where(np.isfinite(deep), deep, np.where(np.isfinite(mid), mid, shallow))
    mid = np.where(np.isfinite(mid), mid, shallow + (deep - shallow) * 2 / 6.5)
    return np.column_stack((shallow, mid, deep)) / 554, count


def lengthen(network, branch=True):
    # Extend the old computational cut to the actual water-level station.
    # The salinity bridge is still about 400 m farther along the channel.
    cells, faces, j = network(branch)
    ch = next(
        c
        for c in json.loads((ROOT / "regions/rhine-meuse/tidal.json").read_bytes())[
            "channels"
        ]
        if c["id"] == "oude-maas-spijkenisse"
    )
    path = (np.array(ch["coords"]) - [4.333954, 51.861661]) * [
        111195 * np.cos(np.radians(51.86)),
        111195,
    ]
    seg = np.diff(path, axis=0)
    distance = np.linalg.norm(seg, axis=1)
    f = np.clip(-(path[:-1] * seg).sum(1) / distance**2, 0, 1)
    k = np.argmin(np.linalg.norm(path[:-1] + f[:, None] * seg, axis=1))
    length = float(sum(distance[:k]) + f[k] * distance[k])
    assert 500 < length < 900
    sec = min(ch["sections"], key=lambda x: abs(x["at_m"] - length / 2))
    idx = len(cells)
    width = cells[-1][-1]
    cells.append((sec["z"], sec["w"], sec["p"], length))
    end = len(faces) - 1
    assert faces[end][:2] == (idx - 1, -3)
    faces[end] = (idx - 1, idx, (length + width) / 2, 160.0, end - 1, end + 1)
    faces.append((idx, -3, length / 2, 160.0, end, -1))
    return cells, faces, j


def layer_means(section, stage, profile):
    """Integrate width times linear salinity exactly between fixed-depth observations."""
    z, b = map(np.asarray, section[:2])
    cuts = (stage, -3.5, -6.75, z[0])
    assert cuts[0] > cuts[1] > cuts[2] > cuts[3]
    out = []
    for upper, lower in pairwise(cuts):
        points = np.unique(np.r_[lower, upper, z, -9.0, -4.5, -2.5])
        points = points[(points >= lower) & (points <= upper)]
        # Two-point Gauss rule for the product of linear width and salinity.
        half = 0.5 * np.diff(points)
        mid = points[:-1] + half
        q = np.stack((mid - half / np.sqrt(3), mid + half / np.sqrt(3)))
        weights = np.interp(q, z, b) * half
        s = np.interp(q, [-9.0, -4.5, -2.5], profile[::-1])
        out.append(float((s * weights).sum() / weights.sum()))
    return out


def turbulent_transfer(block, incident, dt, diag):
    """Use kinetic energy from all three layers without changing the momentum solver."""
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
        rate = dt * k / d * (1 / h[:, i] + 1 / h[:, j])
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


def run(period, method):
    prior = rhine.forcing
    network = rhine.network

    def layout(branch):
        if method in ("mapped", "limited", "kinetic", "kinetic_bed", "area"):
            return lengthen(network, branch)
        return network(branch)

    native = rhine.NATIVE
    transfer = rhine.transfer
    diag = {"mixing_error": 0.0}

    def forcing(p, t):
        out = prior(p, t)
        model.deep = out[0][4] / 554
        model.data, diag["side_counts"] = branch(p, t, out[2])
        return out

    class Inflow:
        def __init__(self, *args, **kwargs):
            self.b = native(*args, **kwargs)
            self.bed = args[0][0][0][0]
            self.sea = args[0][0]
            self.side = args[0][next(f[0] for f in args[1] if f[1] == -3)]
            self.k = 0

        def __getattr__(self, n):
            return getattr(self.b, n)

        def advance(self, dt, x, y, *args):
            for idx, s in enumerate((x, y)):
                if method != "column":
                    s[2] = (
                        "level",
                        s[2][1],
                        [-3.5, -6.75],
                        model.data[self.k + idx].tolist(),
                    )
                if method == "area":
                    for index, section in ((0, self.sea), (2, self.side)):
                        s[index] = (
                            "level",
                            s[index][1],
                            [-3.5, -6.75],
                            layer_means(section, s[index][1], s[index][3]),
                        )
                if method in (
                    "midpoints",
                    "bed_profile",
                    "limited",
                    "taper",
                    "kinetic_bed",
                ):
                    # Fixed NAP sensor midplanes. The bed sensitivity continues
                    # the lower measured slope to the deep-layer centre, capped
                    # by the preceding observed ocean range.
                    top, mid, low = s[0][-1]
                    if method in ("bed_profile", "limited", "taper", "kinetic_bed"):
                        centre = 0.5 * (self.bed - 6.75)
                        # Outside the sampled range a slope cannot continue
                        # indefinitely. Taper it linearly to zero over one
                        # measurement spacing, then hold constant.
                        dz = max(0, -9 - centre) / 4.5
                        increment = (
                            dz
                            if method == "bed_profile"
                            else 0.5 * (1 - max(0, 1 - dz) ** 2)
                        )
                        projected = low + (low - mid) * increment
                        low = np.clip(
                            projected, 0, np.max(model.deep[: self.k + idx + 1])
                        )
                    s[0] = ("level", s[0][1], [-3.5, -6.75], [top, mid, low])
            self.k += 1
            return self.b.advance(dt, x, y, *args)

    def model(block, target, dt, **kwargs):
        if method in ("kinetic", "kinetic_bed"):
            turbulent_transfer(block, kwargs["incident"], dt, diag)
        elif method in ("column", "protected"):
            stirring(
                block,
                dt,
                slice(0, len(block.areas())),
                kwargs["incident"],
                "column",
                diag,
            )
        else:
            transfer(block, target, dt, **kwargs)

    assert method in (
        "layered",
        "column",
        "protected",
        "midpoints",
        "bed_profile",
        "mapped",
        "limited",
        "taper",
        "kinetic",
        "kinetic_bed",
        "area",
    )
    with (
        inputs(),
        patch.object(rhine, "network", layout),
        patch.object(rhine, "NATIVE", Inflow),
        patch.object(rhine, "forcing", forcing),
        patch.object(rhine, "transfer", model),
    ):
        out = rhine.simulate(period, "local")
    out["diagnostics"] = diag
    return out


if __name__ == "__main__":
    for p in sys.argv[2:]:
        r = run(p, sys.argv[1])
        print(
            p,
            [round(x["rmse"]) for x in r["scores"].values()],
            "contrast",
            round(r["scores"]["gradient"]["modeled"]),
            flush=True,
        )
        save(f"nl_{sys.argv[1]}_{p}", r)
