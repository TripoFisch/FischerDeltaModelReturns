"""Diagnose the incoming chloride front using only upstream, branch and sea data."""

import itertools
import sys
from unittest.mock import patch

import numpy as np
import rhine
import wedge
from external import inputs
from scipy.signal import find_peaks
from support import save
from traces import pack


def arrivals(mouth, pair, dt=600):
    """Find a maximum within each complete low-water to low-water interval."""
    tide = find_peaks(-np.asarray(mouth), distance=int(8 * 3600 / dt), prominence=0.4)[
        0
    ]
    result = []
    for a, b in itertools.pairwise(tide):
        if not 9 * 3600 <= (b - a) * dt <= 16 * 3600:
            continue
        x, y = pair[:, a:b]
        if not np.isfinite(x + y).all():
            continue
        result.append(
            [
                int(a),
                int(b),
                int(np.argmax(x) + a),
                int(np.argmax(y) + a),
                float(np.max(x)),
                float(np.max(y)),
            ]
        )
    return result


def profile(section, eta, salt, limit, taper):
    """Integrate area and chloride separately over the moving water column."""
    z, w = map(np.asarray, section[:2])
    levels = (eta, -3.5, -6.75, z[0])
    out = []
    for hi, lo in itertools.pairwise(levels):
        knots = np.unique(np.r_[hi, lo, z, -2.5, -4.5, -9.0, -13.5])
        knots = knots[(knots >= lo) & (knots <= hi)]
        half = 0.5 * np.diff(knots)
        mid = knots[1:] - half
        q = np.stack((mid - half / np.sqrt(3), mid + half / np.sqrt(3)))
        vol = half * np.interp(q, z, w)
        s = np.interp(q, [-9, -4.5, -2.5], salt[::-1])
        if taper:
            t = np.clip((-9 - q) / 4.5, 0, 1)
            s += np.clip(
                (salt[2] - salt[1]) * (t - 0.5 * t * t), 0, max(0.0, limit - salt[2])
            )
        out.append(float((s * vol).sum() / vol.sum()))
    return out


def run(p, method):
    from contextlib import ExitStack

    from lekhaven_basin import layout

    shape, _, base = method.partition("_")
    basin = shape in ("dock", "long")
    if basin:
        method = base
    original = rhine.NATIVE
    forcing = rhine.forcing
    network = rhine.network
    prior = rhine.stats
    transfer = rhine.transfer
    channel = []
    pairs = []
    info = {}
    remap = method in (
        "hybrid",
        "terrain",
        "floor",
        "hybrid_taper",
        "reach",
        "reach_taper",
    )
    if remap:
        rule = method
        method = "turbulent" if rule.endswith("taper") else "mix"
    dispersal, _, name = method.partition("_")
    diffuse = dispersal in ("fixed", "wake", "rms", "tide", "buoy", "wave")
    if diffuse:
        method = name
    closure, _, how = method.partition("_")
    change = closure in ("memory", "counter")
    if change:
        method = how
    advanced = method not in ("local", "mesh", "storage")

    def force(k, t):
        source = forcing(k, t)
        info["stage"] = source[0][0][-1152:]
        info["range"] = np.maximum.accumulate(source[0][4] / 554)
        if advanced:
            info["side"], info["counts"] = wedge.branch(k, t, source[2])
        return source

    def sample(y, m):
        if len(pairs) < 3:
            pairs.append(np.array([y, m]))
        return prior(y, m)

    def exchange(block, target, dt, **kw):
        if method in ("shear", "mix", "turbulent", "kinetic"):
            if change:
                from flush import mixing_faces, speed2

                e = speed2(block, kw["incident"], closure, dt, info)
                faces, idx = mixing_faces(block, e)
                wedge.turbulent_transfer(faces, idx, dt, info)
            else:
                wedge.turbulent_transfer(block, kw["incident"], dt, info)
            if method != "kinetic":
                transfer(block, None, dt, convect=True)
        else:
            transfer(block, target, dt, **kw)

        if diffuse:
            info["spread"].apply(block, dt, info)
        if remap:
            a = np.array(block.areas())
            total = a.sum(1)
            if rule == "terrain":
                target = total[:, None] * np.array([2 / 3, 1 / 3])
            elif rule == "floor":
                target = info["capacity"]
            elif rule.startswith("reach"):
                # Equalise only the excess compression relative to the
                # moving cell capacity over a cell transit time.
                u = np.abs(np.array(block.velocities())[1 : len(a) + 1])
                fraction = -np.expm1(-dt * u.mean(1) / 750.0)
                above = np.column_stack((a[:, 1] + a[:, 2], a[:, 2]))
                target = above + (info["capacity"] - above) * fraction[:, None]
            else:
                # A minimum of half one equal-depth layer prevents a thin
                # moving interface from jumping through both upper sensors.
                loss = np.maximum(a - total[:, None] / 6.0, 0.0)
                masses = (
                    loss * 0.5 * total[:, None] / loss.sum(1, keepdims=True)
                    + total[:, None] / 6.0
                )
                target = np.column_stack((masses[:, 1:].sum(1), masses[:, 2]))
            transfer(block, target, dt, convect=True)

    class Model:
        def __init__(self, cells, faces, *args, **kw):
            self.i = 0
            if diffuse:
                from dispersion import Spread

                info["spread"] = Spread(cells, faces, dispersal)
                if dispersal == "fixed":
                    kw["dispersion"] = 0.0
            if remap:
                import vertical

                info["capacity"] = vertical.fixed_areas(cells, (3.5, 6.75))
            self.ocean = cells[0]
            self.side = cells[next(f[0] for f in faces if f[1] == -3)]
            if method == "shear":
                kw["entrainment"] = 0.0
            self.b = original(cells, faces, *args, **kw)
            self.pick = [int(d / cells[0][-1]) for d in (10000, 16866, 21500, 24900)]

        def __getattr__(self, k):
            return getattr(self.b, k)

        def advance(self, dt, x, y, *a):
            if advanced:
                for d, bc in enumerate((x, y)):
                    k = self.i + d
                    side = info["side"][k]
                    bc[2] = ("level", bc[2][1], [-3.5, -6.75], side.tolist())
                    eta, values = bc[0][1], bc[0][-1]
                    if method in ("integral", "mix", "shear"):
                        values = profile(
                            self.ocean, eta, values, info["range"][k], True
                        )
                    elif method in ("taper", "kinetic", "turbulent"):
                        top, mid, low = values
                        dz = max(0, -9 - 0.5 * (self.ocean[0][0] - 6.75)) / 4.5
                        low = np.clip(
                            low + (low - mid) * 0.5 * (1 - max(0, 1 - dz) ** 2),
                            0,
                            info["range"][k],
                        )
                        values = [top, mid, low]
                    bc[0] = ("level", eta, [-3.5, -6.75], values)
            b = self.b.advance(dt, x, y, *a)
            self.i += 1
            if self.i > 288:
                s = self.b.salinities()
                channel.append([s[j][2] * 554 for j in self.pick])
            return b

    allowed = (
        "local",
        "integral",
        "mix",
        "shear",
        "turbulent",
        "kinetic",
        "taper",
        "mesh",
    )
    assert method in allowed
    info["mixing_error"] = 0.0
    with ExitStack() as stack:
        stack.enter_context(inputs())
        if method == "mesh":
            import maas

            stack.enter_context(patch.object(maas, "DX", maas.DX / 2))
        if advanced:
            stack.enter_context(
                patch.object(
                    rhine, "network", lambda flag: wedge.lengthen(network, flag)
                )
            )
        if basin:
            net, bays = layout(rhine.network, rhine.storage, shape)
            stack.enter_context(patch.object(rhine, "network", net))
            stack.enter_context(patch.object(rhine, "storage", bays))
        for name, f in [
            ("NATIVE", Model),
            ("stats", sample),
            ("forcing", force),
            ("transfer", exchange),
        ]:
            stack.enter_context(patch.object(rhine, name, f))
        out = rhine.simulate(p, "local")
    out["mixing_error"] = info["mixing_error"]
    if basin:
        out["harbour"] = shape
    obs = pairs[2]
    out["tides"] = arrivals(info["stage"], obs)
    out["channel_mean"] = np.mean(channel, axis=0)
    if p in ("aug25", "extra"):
        out["trace"] = {
            k: pack(*a) for k, a in zip(("upper", "middle", "lower"), pairs)
        }
    return out


def timing(row):
    return [abs(a - b) * 10 for _, _, a, b, *_ in row["tides"]]


if __name__ == "__main__":
    for p in sys.argv[2:]:
        method = sys.argv[1]
        out = run(p, method)
        print(
            method,
            p,
            [round(k["rmse"]) for k in out["scores"].values()],
            round(np.mean(timing(out))),
            flush=True,
        )
        save(f"nl_{method}_{p}", out)
