"""Synthetic native and wrapper comparisons. Always preserve the baseline separately."""

import hashlib
import json
import math
from pathlib import Path
import sys
import numpy as np
import fdmr_py

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FILE = "python/fdmr_plugins/tidal_network/__init__.py"
ACTUAL = ROOT / FILE
BEFORE = "272155341dce136c563ed6fd0701f66e432c79f01b0297decd2f03c7687542b7"
NAMES = (
    "stage",
    "pool",
    "channel",
    "channel_pool",
    "two_links",
    "flood",
    "channel_flood",
)
TIMES = ((29, 1), (29, 3), (29, 12), (29, 29), (29, 30), (29, 0), (0, 1))
TOL = 1e-7


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fixture(mod, name, n):
    """Generate a valid stage-only, storage, channel, link or flooded network."""
    if name not in NAMES:
        raise ValueError(name)
    m = 5
    channel_count = 2 if name == "two_links" else int(name.startswith("channel"))
    nodes = channel_count + 1
    sec = ([-5.0, 5.0], [50.0, 50.0], [50.0, 70.0])
    channels = [(i, i + 1, 4000.0, 0.03, [sec] * m) for i in range(channel_count)]
    init = [([0.0] * m, [0.0] * m) for _ in channels]
    pools = []
    links = []
    flooded = []
    start = []
    params = []
    # Independent expected width, tested against ordinary native rows.
    size = 0
    if name in ("pool", "channel_pool"):
        ops = [(0, 0.0, 0.0, 0, []), (nodes - 1, 0.0, 0.0, 1, [])]
        pools.append((([0.0, 1.0], [1e6, 1e6]), ops, -1))
        start.append([0.0, 0.0, 0.0])
        params = [(0, 0, [80.0] * n), (0, 1, [20.0] * n)]
        size += 4
    if name == "two_links":
        links = [(0, 1), (1, 2)]
        start.extend(([0.0], [0.0]))
        params = [(0, 0, [2.0] * n), (1, 0, [1.0] * n)]
        size += 4
    if name in ("flood", "channel_flood"):
        # Two separate openings, one still-water level. State length alone
        # cannot predict the two transfer columns plus volume.
        block = (
            4,
            4,
            100.0,
            [-2.0] * 16,
            [0.025] * 16,
            [(0, [(4, 0)], []), (nodes - 1, [(11, 1)], [])],
            (-1, -1),
            ([], [], []),
        )
        flooded.append(block)
        start.append([0.0])
        size += 3
    net = mod.Network(
        nodes,
        channels,
        pools,
        links,
        list(range(nodes)),
        list(range(len(channels))),
        ["pool"] * len(pools),
        ["link"] * len(links),
        flooded=flooded,
        flooded_names=["pond"] * len(flooded),
    )
    stage = [
        (i, [0.02 * math.sin((s + 1) * 0.31 + i * 0.2) for s in range(n)])
        for i in range(nodes)
    ]
    run = mod.Run(
        946684800,
        5.0,
        n,
        0.5,
        stage=stage,
        params=params,
        initial=([0.0] * nodes, init, start),
    )
    return net, run, size


def raw(net, r, every, points):
    return fdmr_py.saint_venant_run(
        net.nodes,
        net.channels,
        net.pools,
        net.links,
        net.flooded,
        r.initial,
        r.dt,
        r.steps,
        every,
        r.theta,
        TOL,
        r.stage,
        r.inflow,
        r.params,
        points=points,
        midpoints=net.midpoints,
    )


def snapshot(items):
    output = []
    for a in items:
        assert (
            isinstance(a, np.ndarray) and np.isfinite(a).all() and a.dtype == np.float64
        )
        output.append(
            (tuple(a.shape), a.dtype.str, hashlib.sha256(a.tobytes()).hexdigest())
        )
    return hashlib.sha256(repr(output).encode()).hexdigest()


def blocked(net, run):
    native = fdmr_py.SaintVenant(
        net.nodes,
        net.channels,
        net.pools,
        net.links,
        net.flooded,
        run.initial,
        run.dt,
        run.steps,
        run.theta,
        TOL,
        run.stage,
        run.inflow,
        run.params,
        midpoints=net.midpoints,
    )
    volumes, exchange = native.block_water(0)
    previous = np.array(exchange)
    v = [volumes]
    f = [np.zeros_like(previous)]
    for _ in range(run.steps):
        native.step([], [])
        volumes, exchange = native.block_water(0)
        v.append(volumes)
        f.append(exchange - previous)
        previous = np.array(exchange)
    return np.array(v), np.array(f)


def equal(actual, expected):
    assert actual.shape == expected.shape
    np.testing.assert_array_equal(actual, expected)


def test_case(mod, name, n, every, points, factory=fixture):
    net, r, width = factory(mod, name, n)
    nout = n // max(1, every)
    ref = raw(net, r, every, points)
    z, q, e, p = ref
    assert [len(row) for row in ref] == [nout, nout, nout, (nout + 1 if points else 0)]
    nc = len(net.channels)
    shapes = [(nout, net.nodes), (nout, nc, 2), (nout, width)]
    expected = [np.array(a).reshape(s) for a, s in zip((z, q, e), shapes, strict=True)]
    record = dict(
        site=name,
        steps=n,
        every=every,
        points=points,
        shape=[list(s) for s in shapes],
        native=snapshot(expected + ([np.array(p)] if points else [])),
    )
    forbidden = bool(net.flooded and points and every != 1)
    try:
        result = mod.simulate(net, r, every=every, points=points, tolerance=TOL)
    except ValueError as exc:
        if forbidden:
            assert "every=1" in str(exc)
            return dict(record, status="restricted")
        return dict(record, status="exception", error=str(exc))
    assert not forbidden and len(result) == 3 + points
    items = list(result[:3])
    for a, b in zip(items, expected, strict=True):
        equal(a, b)
    if nout:
        idx = np.arange(max(1, every) - 1, n, max(1, every))
        np.testing.assert_allclose(
            result[0][:, 0], np.asarray(r.stage[0][1])[idx], rtol=0.0, atol=TOL
        )
        if net.pools:
            np.testing.assert_allclose(
                result[2][:, 3], 500.0 * (idx + 0.5), rtol=0.0, atol=1.0e-5
            )
    if points:
        pts = result[3]
        flat = np.array(p)
        assert len(pts.z) == len(pts.q) == nc
        assert pts.area.shape == (nout + 1, nc, 2) and pts.volume.shape == (
            nout + 1,
            nc,
        )
        items.extend([pts.area, pts.volume])
        off = 0
        for c, chan in enumerate(net.channels):
            j = len(chan[4])
            equal(pts.z[c], flat[:, off : off + j])
            off += j
            equal(pts.q[c], flat[:, off : off + j])
            off += j
            equal(pts.area[:, c, :], flat[:, off : off + 2])
            off += 2
            equal(pts.volume[:, c], flat[:, off])
            off += 1
            items.extend([pts.z[c], pts.q[c]])
        assert off == flat.shape[1]
        assert len(pts.blocks) == len(net.flooded)
        if net.flooded:
            v, f = blocked(net, r)
            equal(pts.blocks[0].volume, v)
            equal(pts.blocks[0].passed, f)
            items.extend([v, f])
    return dict(record, status="pass", values=snapshot(items))


def controls(mod):
    # The wrapper must still reject malformed data even if no row is due.
    for steps, every in ((29, 30), (0, 1)):
        net, r, _ = fixture(mod, "channel_pool", steps)
        r.initial = ([], r.initial[1], r.initial[2])
        try:
            mod.simulate(net, r, every=every)
        except ValueError as exc:
            assert "initial" in str(exc)
        else:
            raise AssertionError("Invalid initial conditions accepted")
    for width in (0, 1):
        try:
            mod.points_from(np.zeros((2, width + 1)), [])
        except ValueError as exc:
            assert "channel state" in str(exc)
        else:
            raise AssertionError("Inconsistent point width accepted")


def collect(mod):
    controls(mod)
    results = [
        test_case(mod, name, n, interval, points)
        for name in NAMES
        for n, interval in TIMES
        for points in (False, True)
    ]
    return dict(
        cases=results,
        source_sha256=sha(Path(mod.__file__)),
        sources={
            name: sha(ROOT / name)
            for name in (
                "crates/fdmr-py/src/lib.rs",
                "crates/fdmr-math/src/saint_venant/mod.rs",
                "crates/fdmr-math/src/saint_venant/flooded.rs",
            )
        },
        environment=dict(numpy=np.__version__, python=sys.version.split()[0]),
        time_step_s=5.0,
        inputs="Deterministic synthetic nodes, channels, links, pools and flooded basins only.",
    )


def summary(results):
    from collections import Counter

    cases = results["cases"]
    print("total", Counter(r["status"] for r in cases))
    print("errors", Counter(r.get("error") for r in cases if "error" in r))
    print(
        "window",
        Counter(
            (
                "zero steps"
                if r["steps"] == 0
                else "truncated"
                if r["every"] > r["steps"]
                else "ordinary",
                r["status"],
            )
            for r in cases
        ),
    )


def save(out, path):
    data = json.dumps(out, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if path.exists():
        assert path.read_text() == data
    else:
        with path.open("x") as dst:
            dst.write(data)


if __name__ == "__main__":
    from fdmr_plugins import tidal_network as current

    assert (
        __debug__
        and sha(ACTUAL) == BEFORE
        and Path(current.__file__).resolve() == ACTUAL
    )
    output = collect(current)
    summary(output)
    save(output, HERE / "before.json")
