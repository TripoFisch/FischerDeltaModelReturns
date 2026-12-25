"""Run all clocks unchanged. Test the travel of the bottom salinity maximum."""

import sys
from unittest.mock import patch

import external
import front
import numpy as np
import rhine
import rotterdam
import wedge
from support import save
from traces import pack

from periods import NEW, OLD, source


def run(p, method):
    if method == "base":
        with source("nl", p), external.inputs():
            return rotterdam.run(p, "control")
    forcing = rhine.forcing

    def boundary(k, t):
        result = forcing(k, t)
        if "side" in flags:
            diag["salts"], diag["coverage"] = wedge.branch(k, t, result[2])
        return result

    stats = rhine.stats
    make = rhine.NATIVE
    storage = rhine.storage
    sample = {}

    def capture(y, m):
        if len(sample) < 3:
            sample[("upper", "middle", "lower")[len(sample)]] = pack(y, m)
        return stats(y, m)

    flags = method.split("-")
    profile = flags[-1]

    def build(cells, faces, *args, **kw):
        if "smooth" in flags:
            kw["manning"] = 0.025
        if "open" in flags:
            kw["manning"] = 0.022
        if "depth" in flags:
            # Equivalent Manning roughness for a quadratic bed drag coefficient of 0.0025.
            depth = np.median([-c[0][0] for c in cells[: len(rhine.geometry()[0])]])
            kw["manning"] = np.sqrt(0.0025 / 9.81) * depth ** (1 / 6)
        diag["junction"] = next(
            i for i in range(len(cells)) if sum(i in e[:2] for e in faces) > 2
        )
        diag["branch"] = (
            next(i for i in range(len(cells)) if any(e[:2] == (i, -2) for e in faces))
            + 1
        )
        b = make(cells, faces, *args, **kw)
        if set(flags) & {"inlet", "means", "deep", "side"}:

            class Mouth:
                maximum = 0.0
                step = 0

                def __getattr__(self, k):
                    return getattr(b, k)

                def advance(self, dt, x, y, *args):
                    for q, conditions in enumerate((x, y)):
                        if "side" in flags:
                            form, h, depths, _ = conditions[2]
                            conditions[2] = (
                                form,
                                h,
                                depths,
                                diag["salts"][self.step + q].tolist(),
                            )
                        if not set(flags) & {"means", "inlet", "deep"}:
                            continue
                        _, eta, _levels, v = conditions[0]
                        self.maximum = max(self.maximum, v[2])
                        values = front.profile(
                            cells[0], eta, v, self.maximum, "means" not in flags
                        )
                        if "deep" in flags:
                            values[:2] = v[:2]
                        conditions[0] = ("level", eta, [-3.5, -6.75], values)
                    self.step += 1
                    return b.advance(dt, x, y, *args)

            return Mouth()
        if "bed" in flags:

            class Bed:
                def __getattr__(self, k):
                    return getattr(b, k)

                def set_geometry_form_drag(self, on):
                    b.set_geometry_form_drag(False)

            return Bed()
        return b

    transfer = rhine.transfer
    network = rhine.network

    def channel(flag):
        return wedge.lengthen(network, flag) if "branch" in flags else network(flag)

    def mixing(block, target, dt, **kw):
        if "flood" in flags or "stability" in flags:
            return transfer(
                block,
                target,
                dt,
                **dict(kw, strain="flood" in flags, critical="stability" in flags),
            )
        if "cap" in flags or "sill" in flags or "stratified" in flags:
            from ebb import closure

            kind = (
                "work" if "cap" in flags else "shield" if "sill" in flags else "column"
            )
            # Use the full top-to-bottom stabilizing density jump across the top interface.
            return closure(block, dt, slice(0, None), kw["incident"], kind, diag, None)
        if set(flags) & {
            "buoyancy",
            "stress",
            "inflow",
            "relax",
            "approach",
            "upstream",
            "docks",
            "trunk",
            "junctions",
        }:
            # Separate barotropic motion and energy in vertical shear. Test
            # how much shear work is actually available for extra stirring.
            from flush import mixing_faces

            owner, faces, count = kw["incident"]
            a = np.array(block.areas())
            u = np.array(block.velocities())[faces]
            weights = a[owner] / np.maximum(1.0e-12, a[owner].sum(1, keepdims=True))
            normal = (u * weights).sum(1)

            def avg(v):
                return np.bincount(owner, v, minlength=len(count)) / count

            variance = avg((weights * (u - normal[:, None]) ** 2).sum(1))
            z = np.array(block.levels())
            depth = z[:, 0] - z[:, -1]
            if "buoyancy" in flags:
                salt = np.array(block.salinities())
                speed2 = (
                    9.81 * 0.00076 * np.maximum(salt[:, 2] - salt[:, 0], 0) * depth / 4
                )
                variance = np.maximum(variance - speed2, 0.0)
            elif "docks" in flags or "trunk" in flags:
                side = np.arange(len(a)) >= diag["branch"]
                variance *= side if "docks" in flags else ~side
            elif "approach" in flags or "upstream" in flags:
                seaward = np.arange(len(a)) <= diag["junction"]
                variance *= seaward if "approach" in flags else ~seaward
            elif "junctions" in flags:
                variance *= count >= 3
            elif "stress" in flags:
                variance *= 0.5
            elif "inflow" in flags:
                variance *= avg(normal) > 0
            elif "relax" in flags:
                e = avg(normal**2) + variance
                previous = diag.get("energy", e)
                diag["energy"] = e + (previous - e) * np.exp(
                    -dt * 0.05 * np.sqrt(e) / np.maximum(0.1, depth)
                )
                variance = diag["energy"] - avg(normal**2)
            view, index = mixing_faces(
                block, np.maximum(0.0, avg(normal**2) + variance)
            )
            wedge.turbulent_transfer(view, index, dt, diag)
            return transfer(block, target, dt, convect=True)
        if "lower" in flags:
            return transfer(block, target, dt, **dict(kw, bed_only=True))
        if "layer" in flags or "shear" in flags[:-1]:
            from flush import mixing_faces, speed2

            if "layer" in flags:
                wedge.turbulent_transfer(block, kw["incident"], dt, diag)
            else:
                e = speed2(block, kw["incident"], "counter", dt, {})
                view, index = mixing_faces(block, e)
                wedge.turbulent_transfer(view, index, dt, diag)
            return transfer(block, target, dt, convect=True)
        return transfer(block, target, dt, **kw)

    diag = {"mixing_error": 0.0}

    def pools(cells, faces, j, method):
        from basins import connect

        if flags[0] in ("botlek", "city", "compact", "close", "even", "wide", "outer"):
            return connect(cells, faces, flags[0])
        return storage(cells, faces, j, "spread" if "split" in flags else method)

    import dispersion

    from intrusion import Intrusion

    spread = dispersion.Spread

    def factory(cells, faces, kind):
        for choice in ("unequal", "variance", "bottom", "slip", "energy"):
            if choice in flags:
                return Intrusion(cells, faces, choice)
        return spread(cells, faces, kind)

    with (
        source("nl", p),
        patch.object(dispersion, "Spread", factory),
        patch.object(rhine, "forcing", boundary),
        patch.object(rhine, "stats", capture),
        patch.object(rhine, "network", channel),
        patch.object(rhine, "transfer", mixing),
        patch.object(rhine, "NATIVE", build),
        patch.object(rhine, "storage", pools),
    ):
        out = front.run(p, "wave_" + profile)
    out["mixing_error"] = max(out["mixing_error"], diag["mixing_error"])
    if "side" in flags:
        out["side_depth_counts"] = diag["coverage"]
    out["trial"] = method
    out.pop("trace", None)
    if method == "local" or p in NEW["nl"] or "trace" in sys.argv:
        out["trace"] = sample
    return out


if __name__ == "__main__":
    mode = sys.argv[1]
    periods = [s for s in sys.argv[2:] if s != "trace"] or OLD["nl"]
    for p in periods:
        r = run(p, mode)
        print(
            mode,
            p,
            [round(x["rmse"]) for x in r["scores"].values()],
            round(np.mean(front.timing(r))) if "tides" in r else None,
            flush=True,
        )
        save(f"nl_{mode}_{p}", r)
