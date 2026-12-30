"""Factorial area and node precision controls on actual network day files."""

import json
import sys
import zlib
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import fdmr_py
import long
import numpy as np
from fdmr_plugins.transport import reach

ORIGINAL = reach._day_fields


def use(arm):
    # Keep the original study runnable even when production flags change later.
    def selected(*args, **kwargs):
        groups = ORIGINAL(*args, **kwargs)

        def quantise(name, q):
            if name == "area":
                return arm not in ("area", "both")
            if name in ("inflow", "withdrawal", "export"):
                return arm not in ("node", "both")
            return q

        return tuple(
            [(n, u, quantise(n, q), v) for n, u, q, v in group] for group in groups
        )

    reach._day_fields = ORIGINAL if arm == "installed" else selected


def saved(d):
    raw = packed = 0
    fields = {}
    for p in sorted(d.glob("*.fdf")):
        buf = p.read_bytes()
        raw += len(buf)
        packed += len(zlib.compress(buf, 1))
        spec = fdmr_py.read_field_file(str(p))
        for name, _, x in spec[7]:
            fields.setdefault(name, []).append(np.asarray(x).reshape(-1, spec[2]))
    return {k: np.concatenate(v) for k, v in fields.items()}, [raw, packed]


def metrics(current, exact):
    r = {}
    for key, x in current.items():
        y = exact[key]
        good = np.isfinite(y)
        assert np.array_equal(good, np.isfinite(x))
        delta = abs(x[good] - y[good])
        r[key] = {
            "changed": int(np.count_nonzero(delta)),
            "max_error": float(delta.max()),
            "suppressed": int(((y != 0) & (x == 0) & good).sum()),
            "invented": int(((x != 0) & (y == 0) & good).sum()),
        }
    for key in ("flow_up", "flow_down"):

        def velocity(series, key=key):
            a = series["area"]
            return np.divide(series[key], a, out=np.zeros_like(a), where=a > 0)

        err = abs(velocity(current) - velocity(exact))
        r[key].update(
            max_speed_error=float(err.max()), speed_over_1cm=int((err > 0.01).sum())
        )
    return r


def test(root, cache, out, day, method):
    g, w, cuts = long.read(root, day)
    net = replace(g.net, basins=[])
    path = str(cache / day) + "-"
    ids = np.load(path + "index.npz")["ids"]
    water = long.prepare(g, w, cuts, long.timing(w, cuts), ids, path, method)
    r = {}
    for arm in ("both", "area", "node", "old"):
        use(arm)
        fields = []
        tracks = []
        sizes = []
        for shift in (0, 25200):
            block = replace(water, t0=water.t0 + shift)
            with TemporaryDirectory() as tmp:
                d = Path(tmp)
                lay = reach.write(
                    net, block, d, g.qext_at, g.qext_pool, write_geometry=False
                )
                x, n = saved(d)
                fields.append(x)
                sizes.append(n)
                tracks.append(
                    [
                        long.trajectory(lay, d, block.t0, sign, long.SEEDS[0])
                        for sign in (1, -1)
                    ]
                )
        if arm == "both":
            exact = fields[0]
        r[arm] = {
            "sizes": sizes,
            "partition": metrics(*fields),
            "precision": metrics(fields[0], exact),
            "motion": [],
        }
        for x, y in zip(*tracks, strict=True):
            hist, h = x
            other, k = y
            r[arm]["motion"].append(
                {
                    "equal": [a == b for a, b in zip(h, k, strict=True)],
                    "counts": (abs(hist - other).sum(axis=1) // 2).tolist(),
                    "gone": abs(hist[:, -1] - other[:, -1]).tolist(),
                }
            )
        print(
            day,
            method,
            arm,
            [sum(z["equal"]) for z in r[arm]["motion"]],
            [max(z["counts"]) for z in r[arm]["motion"]],
            flush=True,
        )
    (out / ("precision-" + day + "-" + method + ".json")).write_text(
        json.dumps(r, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    root, cache, out = map(Path, sys.argv[1:4])
    day, mode, arm = sys.argv[4:]
    if arm == "factor":
        test(root, cache, out, day, mode)
    else:
        use(arm)
        long.run(root, cache, out, day, mode)
