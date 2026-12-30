"""Check exact preceding trajectories and condition without using verifying sensors."""

import json
import pickle

import numpy as np
from fdmr_plugins.dsm2 import qual_driver as qd
from sources117 import REFERENCE, ROOT, delta, digest, oq, signature

PREFIX = {"11-02": "10-18", "11-19": "11-02"}


def read(w, d):
    ref = json.loads(REFERENCE.read_bytes())["inputs"][d]
    folder = w if d == "11-19" else w / d
    path = folder / "network.pickle"
    src = folder / "wired" / oq.INPUT
    if (
        ref["sediment"] is None
        or digest(path) != ref["water_sha256"]
        or digest(src) != ref["input_sha256"]
    ):
        raise ValueError("No verified inputs")
    with path.open("rb") as f:
        g, h, ch, z = pickle.load(f)
    t = oq.clock_of(g, h)
    cfg = json.loads(src.read_bytes())
    assert cfg["issue"] == ref["issue"] and np.all(np.diff(t) == 300)
    return g, h, ch, z, t, cfg


def identical(a, b):
    if isinstance(a, (list, tuple)):
        for x, y in zip(a, b, strict=True):
            identical(x, y)
    else:
        np.testing.assert_array_equal(a, b)


def same_mesh(a, b):
    for name in (
        "channel_ids",
        "node_ids",
        "pool_names",
        "lengths_ft",
        "qext_names",
        "qext_at",
        "qext_pool",
    ):
        identical(getattr(a, name), getattr(b, name))
    for name in (
        "up",
        "down",
        "channel_of",
        "n",
        "length",
        "open_node",
        "open_pool",
        "boundary_nodes",
    ):
        identical(getattr(a.net, name), getattr(b.net, name))
    for basin_a, basin_b in zip(a.net.basins, b.net.basins, strict=True):
        assert basin_a.cells == basin_b.cells
        assert pickle.dumps(basin_a, protocol=5) == pickle.dumps(basin_b, protocol=5)


def history(w, day, mode, refresh=None, freeze=False):
    if day not in PREFIX or mode not in ("history", "matched"):
        raise ValueError("No earlier archive authorized")
    predecessor = PREFIX[day]
    main, later, c, z, t, target = read(w, day)
    join = t[1]
    del later, c, z
    g, h, ch, height, times, src = read(w, predecessor)
    same_mesh(g, main)
    stop = int(np.searchsorted(times, join))
    start = 1 if mode == "history" else stop - 149 * 12
    assert 1 <= start < stop < len(times) and times[stop] == join < target["issue"]
    delta_cfg = delta.load(ROOT / "regions/sf-bay-delta")
    saved = src["ssc"]
    supplement = {}
    if refresh is not None:
        src, supplement = refresh(src, join, delta_cfg)
    source, first, bed = oq.forcing(src, delta_cfg, "ssc", g, times)
    sections = oq.surface_exchange.sections(ch, height, h)
    if mode == "matched":
        first = float(
            np.mean(
                [
                    np.interp(
                        times[start], src["start"] + np.arange(len(v)) * src["step"], v
                    )
                    for v in (saved if freeze else src["ssc"]).values()
                ]
            )
        )

    def step(record, tr, flow, *_):
        assert times[record] <= join
        bed.step(record, tr, sections, flow, 300.0)
        assert np.min(tr.c) >= 0.0 and np.isfinite(tr.c).all()

    _, _, state, ledger = qd.run(
        h,
        source,
        g,
        start,
        stop,
        [],
        first,
        every=h.records,
        tally=step,
        concentration_unit=oq.LAYERS["ssc"][1],
    )
    err = abs(ledger["unaccounted"] - bed.transferred) / max(
        abs(ledger["mass_start"]) + abs(ledger["in"]) + abs(bed.transferred), 1.0
    )
    assert err < 1.0e-7 and np.all(bed.bed >= 0.0)
    traces = {}
    for key, v in src["ssc"].items():
        source_times = src["start"] + np.arange(len(v)) * src["step"]
        eligible = (source_times >= max(times[start], src["issue"])) & (
            source_times <= join
        )
        trace = np.asarray(v)[eligible]
        traces[key] = {
            "post_issue_distinct": int(np.unique(trace).size),
            "post_issue_n": len(trace),
            "join_difference": float(
                np.interp(
                    join,
                    target["start"]
                    + np.arange(len(target["ssc"][key])) * target["step"],
                    target["ssc"][key],
                )
                - np.interp(join, source_times, v)
            ),
        }
    info = {
        "predecessor": predecessor,
        "start": int(times[start]),
        "end": int(join),
        "first_mg_l": float(first),
        "issue": int(target["issue"]),
        "predecessor_issue": int(src["issue"]),
        "relative_error": float(err),
        "suspended_kg": float(state.mass() / 1000.0),
        "bed_kg": float(bed.bed.sum()),
        "fields": {k: signature(getattr(state, k)) for k in ("c", "cp", "cn")},
        "forcing": traces,
        "updates": supplement,
    }
    print(day, mode, "earlier", info, flush=True)
    return state, bed.bed.copy(), info
