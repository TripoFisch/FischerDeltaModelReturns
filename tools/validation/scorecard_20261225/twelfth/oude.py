"""Check transport at the Nieuwe Maas and Oude Maas fork."""

import itertools
import json
import sys
from datetime import datetime
from unittest.mock import patch

import intrusion
import loss
import numpy as np
import rhine
import wedge
from support import ROOT, save

from period12 import OLD, source


def mapping(cells, faces, flags):
    """Route a second marine path to the last Oude Maas West section."""
    ch = next(
        c
        for c in json.loads((ROOT / "regions/rhine-meuse/tidal.json").read_bytes())[
            "channels"
        ]
        if c["id"] == "hartelkanaal"
    )
    length = ch["length_m"]
    n = round(length / cells[0][-1])
    xy = np.array(ch["coords"]) * [111195 * np.cos(np.radians(51.92)), 111195]
    chain = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    chain *= length / chain[-1]
    dx = length / n
    step = np.diff(
        np.column_stack(
            [np.interp(np.linspace(0, length, n + 1), chain, k) for k in xy.T]
        ),
        axis=0,
    )
    direction = np.degrees(np.arctan2(*step.T)) % 360
    start = len(cells)
    tip = next(a for a, b, *_ in faces if b == -3)
    end = tip - 1
    assert (start, tip, end) == (60, 59, 58)
    for i in range(n):
        sec = min(ch["sections"], key=lambda s: abs(s["at_m"] - dx * (i + 0.5)))
        cells.append((sec["z"], sec["w"], sec["p"], dx))
    path = [-4 if "sea" in flags else 0, *range(start, len(cells)), end]
    for i, (a, b) in enumerate(itertools.pairwise(path)):
        f = len(faces)
        distance = ((cells[a][-1] if a >= 0 else 0) + cells[b][-1]) / 2
        if not i and "lip" in flags:
            # Mouth cell shares the western end. Do not add another
            # half-cell to the 20.48 km path.
            assert a == 0
            distance = cells[b][-1] / 2
        faces.append(
            (
                a,
                b,
                distance,
                float(direction[min(i, n - 1)]),
                f - 1 if i else -1,
                f + 1 if i < n else -1,
            )
        )
    return n


def apertures(stamp):
    # SR101 pp.26–27. Times in CET. Mid-step linear travel, including
    # assumed ramps where only the start or end of operations was given.
    ref = datetime.fromisoformat("2023-12-21T20:10:00+01:00").timestamp()
    minutes = (stamp - ref) / 60.0

    def fraction(start, stop):
        return float(
            np.interp(minutes, [start, stop, 350, 470], [1.0, 0.01, 0.01, 1.0])
        )

    return {5: fraction(30, 80), 62 + 25: fraction(0, 30)}


def opening(levels, fraction):
    # Move the obstruction down from the surface and up from the bed on
    # reopening. Average layer elevations in the same way as the solver.
    if fraction == 1:
        return 0.0, np.ones(3)
    eta, bed = levels[0], levels[-1]
    draft = (eta - bed) * (1 - fraction) / 0.99
    if fraction <= 0.01:
        return 40.0, np.full(3, 0.01)
    portion = (eta - draft - levels[1:]) / np.maximum(1.0e-6, levels[:-1] - levels[1:])
    return draft, np.clip(portion, 0.01, 1.0)


def run(p, method, track=False):
    flags = set(method.split("-"))
    canal = bool(flags & {"sea", "loop"})
    original = wedge.lengthen
    obj = rhine.NATIVE
    apply = intrusion.Intrusion.apply
    inventory, port, levels = [], [], []
    info = {}

    def network(*args):
        cells, faces, j = original(*args)
        # The first sections of both distributaries are cuts through the
        # same open fork. Test using the first section inside each arm.
        for name, k in (("arm", 55), ("main", 23)):
            if name not in flags:
                continue
            inside = cells[k + 1]
            cells[k] = (*inside[:3], cells[k][-1])
        info["n"] = mapping(cells, faces, flags) if canal else 0
        return cells, faces, j

    class Block:
        def __init__(self, cells, faces, count, *args, **kw):
            info["length"] = np.array([c[-1] for c in cells])
            if "gates" in flags:
                self.t = rhine.gauge(p, rhine.MOUTH)[0][0]
                assert faces[87][:2] == (84, 85) and faces[5][:2] == (4, 5)
                self.active = {}
            self.block = obj(cells, faces, count + int("sea" in flags), *args, **kw)

        def __getattr__(self, k):
            return getattr(self.block, k)

        def advance(self, dt, x, y, *args):
            if "sea" in flags:
                x, y = [*x, x[0]], [*y, y[0]]
            if "gates" in flags:
                update = apertures(self.t + dt / 2)
                self.t += dt
                info["layers"] = {}
                for f, portion in update.items():
                    if "shutter" in flags:
                        if portion != 1.0 or self.active.get(f, 1.0) != 1.0:
                            i, j = (4, 5) if f == 5 else (84, 85)
                            depth = np.asarray(self.block.levels())[[i, j]].mean(0)
                            draft, share = opening(depth, portion)
                            info["layers"][f] = share
                            self.block.set_face_surface_keel(f, draft, 0.0)
                    elif self.active.get(f, 1.0) != portion:
                        self.block.set_face_surface_keel(
                            f, 40.0 if portion < 1 else 0.0, portion
                        )
                self.active = info["fraction"] = update
            r = self.block.advance(dt, x, y, *args)
            ports = np.array(r[2])
            if track:
                port.append(ports[:, 0:4:2] - ports[:, 1:4:2])
            if "sea" in flags:
                ports[0] += ports[3]
                return *r[:2], ports[:3]
            return r

    def measure(grid, b, dt, diag):
        mixing = flags & {
            "through",
            "reach",
            "equal",
            "mid",
            "strat",
            "trunk",
            "more",
            "land",
            "side",
            "ebb",
            "lower",
            "top",
            "stable",
            "brake",
        }
        if "gates" in flags:
            if not hasattr(grid, "ungated"):
                grid.ungated = grid.width.copy()
            grid.width = grid.ungated.copy()
            if "shutter" in flags:
                if info["layers"]:
                    grid.width = np.repeat(grid.width, 3, axis=1)
                    for f, portion in info["layers"].items():
                        grid.width[grid.f == f] /= portion
            else:
                for f, portion in info["fraction"].items():
                    grid.width[grid.f == f] /= portion
        if mixing:
            if "through" in mixing:
                mixing.add("main")
            loss.exchange(grid, b, dt, diag, mixing)
        else:
            apply(grid, b, dt, diag)
        if track:
            a = np.array(b.areas())
            s = np.array(b.salinities())
            inventory.append(
                np.column_stack((a.sum(1), (a * s).sum(1))) * info["length"][:, None]
            )
            levels.append(np.array(b.levels())[:, 0])

    with (
        patch.object(loss, "source", source),
        patch.object(wedge, "lengthen", network),
        patch.object(rhine, "NATIVE", Block),
        patch.object(intrusion.Intrusion, "apply", measure),
    ):
        r = loss.run(p, "base" if method == "base" else "current")
    r["trial"] = method
    if track:
        from stations12 import compare

        delta = np.diff(np.array(inventory)[287:], axis=0) / 600
        flux = np.array(port)[288:] / 600
        assert np.max(abs(delta.sum(1) - flux.sum(1))) < 1e-6
        # At the cross section upstream of the Hartel inlet the branch has
        # only one external boundary. Positive means towards Spijkenisse.
        upstream = delta[:, 59] - flux[:, 2]
        d = delta[:, 55:59].sum(1) + upstream
        if "sea" in flags:
            feed = flux[:, 3] - delta[:, 60 : 60 + info["n"]].sum(1)
            d -= feed

        def summary(f):
            return {
                "net": f.mean(0),
                "positive": np.maximum(f, 0).mean(0),
                "negative": np.minimum(f, 0).mean(0),
            }

        out = {
            "from_fork": summary(d),
            "toward_spijkenisse": summary(upstream),
            "boundary": flux.mean(0),
            "stage": compare(
                p,
                datetime.fromisoformat(r["start"]).timestamp(),
                np.array(levels)[288:],
                info["n"],
            ),
        }
        if "loop" in flags:
            out["combined_entry"] = out.pop("from_fork")
        if "sea" in flags:
            out["hartel"] = summary(feed)
        save(f"cut_{method}_{p}", out)
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [x for x in sys.argv[2:] if x not in ("trace", "cut")] or OLD["nl"]:
        r = run(p, method, "cut" in sys.argv)
        print(method, p, [round(v["rmse"]) for v in r["scores"].values()], flush=True)
        save(f"nl_{method}_{p}", r)
