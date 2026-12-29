"""Audit the compiled reservoir membership before accepting a region switch."""

from datetime import datetime, timezone
import numpy as np
from fdmr_plugins.flooded import ground
from coupled import package, history
from sherman import HERE, SCR, save
from region_review import CASES
import hashlib
import h5py
from pathlib import Path
import tomllib

NAME = "mccormack_williamson"


def choose(blocks, mapping, compiled):
    # mapping from block name to pool name, which need not be the same.
    assert len({k for k, _ in blocks}) == len(blocks)
    return [(k, b) for k, b in blocks if mapping.get(k) not in compiled]


def audit():
    report = {}
    for c in CASES:
        folder = package(c)
        st, _ = history(c)
        w, _, g, i, last, _, clock = st[:7]
        when = datetime.fromtimestamp(int(clock[0]), tz=timezone.utc).date()
        compiled = (
            folder
            / ("20261119T1200Z-asof" if c == "nov19" else "run")
            / "output/hist_fc_mss.h5"
        )
        with h5py.File(compiled) as f:
            names = [
                s.decode().lower().strip()
                for s in f["hydro/geometry/reservoir_names"][:]
            ]
        assert set(names) == set(g.pool_names)
        region = folder / "region"
        cfg = tomllib.loads((region / "dsm2.toml").read_text())
        path = region / cfg["tidal_pools"]
        pools = tomllib.loads(path.read_text())["pool"]
        assert list(pools) == [NAME]
        regular = ground.load(region, on=when)
        explicit = ground.load(region, tidal_pools=False, on=when)
        count = lambda b: int(np.isfinite(np.asarray(b.bed, dtype=float)).sum())
        mapper = {NAME: NAME}
        fitted = choose(explicit, mapper, names)
        assert [n for n, _ in choose(explicit, mapper, [NAME])] == [
            n for n, _ in regular
        ]
        assert [n for n, _ in choose(explicit, mapper, [])] == [n for n, _ in explicit]
        assert sorted(v.cells for v in g.net.basins) == sorted(
            count(b) for n, b in regular
        )
        b = dict(explicit)[NAME]
        entry = report[c] = dict(
            first=when.isoformat(),
            compiled=bool(NAME in names),
            configured=list(pools),
            executed_blocks={k: count(b) for k, b in regular},
            computed=[k for k, b in fitted],
            faces=[[n, len(fc), list(cr)] for n, fc, cr in b.breaches],
            grid=count(b),
            reported=hashlib.sha256(path.read_bytes()).hexdigest(),
        )
        if NAME in names:
            p = g.pool_names.index(NAME)
            columns = np.where(g.net.open_pool == p)[0]
            seq = w.opening_flow[i + 1 :, columns].astype(float)
            inv = w.pool_volume[i:, p].astype(float)
            entry["tide"] = dict(
                node=[int(g.node_ids[g.net.open_node[j]]) for j in columns],
                plus=np.maximum(seq, 0).sum(0) * w.dt,
                minus=np.maximum(-seq, 0).sum(0) * w.dt,
                held_m3=[float(inv.min()), float(inv.max())],
                nonzero=(abs(seq) > 1.0e-5).sum(0),
                remainder=[
                    abs(np.diff(inv) + sign * seq.sum(1) * w.dt).sum()
                    / (np.abs(seq).sum() * w.dt)
                    for sign in (1, -1)
                ],
            )
            print(entry["tide"])
            for k, v in entry["tide"].items():
                if isinstance(v, np.ndarray):
                    entry["tide"][k] = v.tolist()
        print(
            c,
            entry["compiled"],
            entry["executed_blocks"],
            entry["grid"],
            entry["faces"],
            flush=True,
        )
    assert choose([("a", 1), ("b", 2)], {"a": "z", "b": "q"}, ["q"]) == [("a", 1)]
    save("walnut-presence.json", report)


if __name__ == "__main__":
    audit()
