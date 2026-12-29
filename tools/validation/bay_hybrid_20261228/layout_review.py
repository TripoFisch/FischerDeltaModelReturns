"""Pair two layouts using the same solver tolerance and exact opposite controls."""

import sys
import os
from pathlib import Path
from unittest.mock import patch
from fdmr_plugins.dsm2 import operate
import numpy as np
import hashlib
import breach
import fixed_ports
from breach import HERE, save
from equivalent import exact


class Steps:
    """Transparent pass through the solver, recording time subdivision and rules."""

    def __init__(self, sv):
        self.sv = sv
        self.records = []

    def __getattr__(self, name):
        return getattr(self.sv, name)

    def step(self, params, inflow):
        sig = hashlib.sha256(repr((params, inflow)).encode()).hexdigest()
        n = self.sv.step(params, inflow)
        self.records.append((sig, n))
        return n


def trial(
    pkg, c, arm, base="tight", tol=1.0e-6, collect=False, opening="closed", history=None
):
    path = Path.cwd() / ("pair" + base)
    path.mkdir(exist_ok=True)
    solver, apply = operate.solver, fixed_ports.apply
    sources = []

    def bind(*args, **kw):
        assert len(args) == 3 and "tolerance" not in kw
        obj = Steps(solver(*args, **kw, tolerance=tol))
        if hasattr(obj, "configure"):
            obj.configure(*args)
        sources.append(obj)
        return obj

    def edit(net, h, mode):
        if mode == base:
            evidence = exact(net, h, apply)
            save(c + "-equivalence.json", evidence)
            p = net.pool_names.index("liberty")
            return dict(mode=mode, ports=[{"column": net.pool_columns[p][0]}])
        return apply(net, h, opening)

    def assess(st, w, y, labels):
        if collect:
            save(
                c + "-" + arm + "-why.json",
                dict(
                    ids=st[2].channel_ids,
                    pools=st[2].pool_names,
                    events=[v.log for v in sources if v.records],
                ),
            )
        fields = dict(y=y, volume=w.volume, flow=w.flow)
        raw = {k: getattr(st[0], k) for k in ("volume", "flow")}
        with np.load(Path(os.environ["TR"]) / (c + "-margin.npz")) as z:
            raw["y"] = z["y"]
        traced = [v for v in sources if v.records]
        assert len(traced) == 1
        if hasattr(traced[0], "check"):
            traced[0].check(c, arm)
        settings, ns = map(np.asarray, zip(*traced[0].records, strict=True))
        np.savez_compressed(HERE / (c + "-" + arm + "-steps.npz"), n=ns, s=settings)

        def first(d):
            j = np.flatnonzero(d)
            return int(j[0]) if len(j) else None

        def delta(base):
            res = {}
            for k, y in fields.items():
                ref = np.asarray(base[k], float)
                diff = y - ref
                idx = np.unravel_index(abs(diff).argmax(), diff.shape)
                res[k] = {
                    "relative": np.linalg.norm(diff) / np.linalg.norm(ref),
                    "max": abs(diff[idx]),
                    "at": list(idx),
                    "first": first((diff != 0).reshape(len(y), -1).any(axis=1)),
                }
                if k == "y":
                    res[k]["station"] = labels[idx[1]][0]
            return res

        out = dict(
            original=delta(raw), steps=len(ns), split=int((ns > 1).sum()), tol=tol
        )
        if arm == base:
            for k, v in fields.items():
                np.save(path / (k + ".npy"), v)
        else:
            out["paired"] = delta(
                {k: np.load(path / (k + ".npy"), mmap_mode="r") for k in fields}
            )
            with np.load(HERE / (c + "-" + base + "-steps.npz")) as z:
                out.update(
                    first_settings=first(settings != z["s"]),
                    first_split=first(ns != z["n"]),
                )
        save(c + "-" + arm + "-error.json", out)

    with (
        patch.object(operate, "solver", bind),
        patch.object(fixed_ports, "apply", edit),
    ):
        breach.run(pkg, c, arm, assess, history)


if __name__ == "__main__":
    for a in sys.argv[3:]:
        trial(Path(sys.argv[1]), sys.argv[2], a)
