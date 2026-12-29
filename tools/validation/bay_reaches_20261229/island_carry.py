"""Independent combination of Bradmoor geometry and frozen earlier salt analyses.

Warm up each geometry before using an analysis. Only channel arrays, and
only earlier increments, can be copied across the trials. Never transfer
state between different wetland grids or reuse future water to form weights.
"""

from contextlib import chdir
from unittest.mock import patch
from pathlib import Path
import numpy as np
import sys, json, os
from sherman import SCR, HERE, save
from meter_ec import digest
import breach, water45, gate_cases
from water45 import ground, operate, budget
from marsh import package, sha, MC, HERE as MH, clock

work = SCR / "joined"
choices = {"bank45": "basegrid", "barct": "bankturn", "deepct": "lowturn"}
transforms = dict(
    fixed=("carry", "joinflat"),
    week=("safe", "leastref"),
    path=("passage", "floathalf"),
)


def branches(c):
    for label, (folder, tag) in transforms.items():
        frozen = json.loads((HERE / f"{c}-{folder}-predictors.json").read_bytes())
        with np.load(SCR / folder / (c + "-weights.npz")) as f:
            vals = f[tag]
        assert digest(list(vals)) == frozen["shapes"][tag]["digest"]
        yield label, vals


def forecast(c, arm):
    start, end_time = clock(c)
    tag = choices[arm]
    scratch = work / c
    scratch.mkdir(exist_ok=True, parents=True)
    glacier = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"]
    record = dict(profile=arm, identity={}, grid=sha(MH / "grid-narrow.json"))
    wet, layout = water45.island("deep45" if arm == "deepct" else "bank45")
    loader, sim, initialize = ground.load, operate.simulate, breach.initialize
    params = MH / "pressure-coefficients.json"
    before = {}

    def frozen(case):
        st, proof = gate_cases.historical(case)
        before["initial"] = st[5].c.copy()
        before["channels"] = st[2].net.channel_of.copy()
        return st, proof

    def apply(net, h, mode):
        assert arm == mode
        edit = gate_cases.unchanged(net, h, mode)
        if arm != "bank45":
            measured = json.loads(params.read_bytes())
            assert len(measured) == 7
            for sid, group in measured.items():
                j = net.channel_ids.index(int(sid))
                a, b, l, n, sec = net.channels[j]
                assert (
                    abs(l - group["length"]) < 1e-4
                    and abs(n - group["original"]) < 1e-6
                )
                assert group["bend"] > n
                net.channels[j] = a, b, l, group["bend"], sec
            record["bends"] = sha(params)
        return edit

    def blocks(*a, **kw):
        return [*loader(*a, **kw), ("bradmoor", wet)]

    def run(op, hyd, specs, first, watch=None, points=False):
        assert points and watch is None
        flow = []

        def see(j, w):
            if w.time > start:
                x, y = w.at(513, 12967.0)
                flow.append((w.time, x, y))

        z, q, e, pts = sim(op, hyd, specs, first, watch=see, points=points)
        [(node, values)] = hyd.stage
        np.testing.assert_array_equal(z[:, node], values)
        record["island"] = budget(pts.blocks[-1], layout)
        assert np.min(np.asarray(record["island"]["fill_m3"])) > 0
        with np.load(MC / c / (c + "-" + arm + "-monitor.npz")) as view:
            a = view["stages"][:, [0, 3, 6]]
            np.testing.assert_array_equal(a, np.asarray(flow))
            record["national"] = digest([a])
        return z, q, e, pts

    def launch(cfg, g, w, tr, i, times, prior, given, past):
        assert times[-1] == start and len(times) == 301
        np.testing.assert_array_equal(before["channels"], g.net.channel_of)
        before["simulated"] = tr.c.copy()
        return initialize(cfg, g, w, tr, i, times, prior, given, past)

    def review(st, w, y, labels):
        with np.load(MC / (c + "-" + arm + ".npz")) as view:
            np.testing.assert_array_equal(view["y"], y)
            record["identity"]["geometry"] = digest([view["y"]])

    def sweep(case, w, src, g, initial, i, last, seconds, given, past, positioned, tr):
        assert case == c and seconds[i] == start and seconds[last] == end_time
        assert len(positioned) == 43
        points = [(k, g.channel_ids.index(ch), x) for k, ch, x in glacier]
        # Second Roaring River read follows the Montezuma checks.
        extra = [("far face", g.channel_ids.index(513), 30.48)]
        raw = before["simulated"]
        change = raw - before["initial"]
        original = tr.c - raw
        assert np.all(np.isfinite(change))
        record["drift"] = float(abs(change).max())

        def predictions():
            yield "bare", np.zeros_like(raw)
            for label, (x, weight) in branches(c):
                yield label, x - weight * original
                if label == "path":
                    continue
                bound = np.maximum(raw, before["initial"])
                ratio = np.divide(
                    np.minimum(raw, before["initial"]),
                    bound,
                    out=np.ones_like(raw),
                    where=bound > 0,
                )
                assert np.all((ratio >= 0) & (ratio <= 1.0))
                yield label + "ratio", ratio * (x - weight * original)
                d = x - weight * change
                shared = np.maximum(0.0, np.minimum(x, d)) + np.minimum(
                    0.0, np.maximum(x, d)
                )
                yield label + "share", shared - weight * original

        for name, increment in predictions():
            key = tag + name
            variant = breach.solve.snapshot(tr)
            mass = variant.mass()
            delta = np.maximum(increment, -variant.c)
            amount = float(variant.v @ delta)
            variant.c[:] += delta
            variant.added += amount
            residual = abs(variant.mass() - mass - amount) / mass
            assert residual < 1.0e-10 and variant.c.min() >= 0
            gross = float(variant.v @ abs(delta))
            floor = np.inf

            def tally(step, z, *_):
                nonlocal floor
                for arr in [z.c, z.cn, z.cp, *z.cb]:
                    assert np.isfinite(arr).all()
                    if len(arr):
                        floor = min(floor, float(arr.min()))

            rr, y, done, b = breach.qd.run(
                w,
                src,
                g,
                i,
                last,
                [*positioned, *points, *extra],
                every=3,
                start=variant,
                tally=tally,
            )
            err = abs(b["unaccounted"]) / b["mass_start"]
            assert err < 1e-6 and floor >= 0 and np.isfinite(y).all()
            if name == "bare":
                with np.load(MC / (c + "-" + arm + ".npz")) as z:
                    np.testing.assert_array_equal(z["y"], y[:, :43])
                    np.testing.assert_array_equal(z["t"], seconds[rr])
                with np.load(MC / c / (c + "-" + arm + "-monitor.npz")) as z:
                    np.testing.assert_array_equal(z["other"], y[:, -1])
            proof = dict(
                minimum=floor,
                residual=err,
                warmup=record["drift"],
                initial=mass,
                added=amount,
                book=residual,
                change=gross,
                clipped=int((delta != increment).sum()),
                digest=digest([delta]),
                clock=[int(start), int(end_time)],
                group=arm,
            )
            fn = c + "-" + key
            np.savez_compressed(
                SCR / (fn + ".npz"),
                y=y[:, :43],
                western=y[:, 43:47],
                other=y[:, -1],
                t=seconds[rr],
            )
            save(fn + "-trial.json", proof)
            print(fn, err, floor, flush=True)

    with (
        chdir(scratch),
        patch.object(breach, "HERE", work),
        patch.object(breach, "frozen", frozen),
        patch.object(breach.liberty_ports, "apply", apply),
        patch.object(ground, "load", blocks),
        patch.object(operate, "simulate", run),
        patch.object(breach, "initialize", launch),
    ):
        breach.run(package(c), c, arm, review, sweep)
    raw = json.loads((work / (c + "-" + arm + ".json")).read_bytes())
    record["control"] = raw
    assert "geometry" in record["identity"] and raw["water_continuity"] < 1.0e-5
    save(c + "-" + tag + "-join.json", record)


if __name__ == "__main__":
    forecast(*sys.argv[1:])
