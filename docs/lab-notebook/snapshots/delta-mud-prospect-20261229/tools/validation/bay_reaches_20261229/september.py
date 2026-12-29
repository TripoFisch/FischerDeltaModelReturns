"""Independent launch from the previously public cadence replay."""

import numpy as np
import os, sys, json, pickle
from pathlib import Path
from unittest.mock import patch
from sherman import HERE, SCR, save
from meter_ec import digest
import warm
import seed_cloud as sc
from coupled import package
from mud_ground import grounds
from stress_map import design, operators, invert

C = "sep18"
D = SCR / "september"
D.mkdir(exist_ok=True)
A = HERE.parent / "bay_cadence_20261227"
source = A / "cadence-sep18.json"
spec = json.loads(source.read_bytes())
origin = spec["start"]
end = spec["end"]
assert (origin, end) == (1789718400, 1790928000)
loc = json.loads((HERE / "aug19-blind-map.json").read_bytes())["points"]
statefile = D / "release.cache"


def prepare():
    base = package(C)
    receipt = dict(
        original=warm.sha(source),
        series=warm.sha(A / "cadence-sep18.npz"),
        package=warm.check(base),
        locations=loc,
    )
    from copy import copy
    from fdmr_plugins.transport import state as transport
    import adaptive

    make = transport.from_solver
    keep = {}

    def compare(net, run, e, points, *args, **kw):
        old = copy(points)
        old.flow_parts = {}
        before = make(net, run, e, old, *args, **kw)
        after = make(net, run, e, points, *args, **kw)
        steps = sorted(points.flow_parts)
        plain = np.ones(len(after.flow), bool)
        plain[steps] = False
        changes = {}
        for key in ("flow", "volume", "qext", "pool_volume", "opening_flow"):
            x, y = getattr(before, key), getattr(after, key)
            np.testing.assert_array_equal(x[plain], y[plain])
            changes[key] = int((x != y).sum())
        keep.update(w=before, steps=steps)
        receipt["differences"] = changes
        receipt["durations"] = {
            str(k): [x[0] for x in points.flow_parts[k]] for k in steps
        }
        return after

    def capture(
        w, src, g, first, last, initial, start, cfg, given, held, analysis, verify
    ):
        assert first == 0 and start == origin and g.dt == 300
        i = warm.qd.record_of(g, start)
        assert len(given) == 35 and len(held) == 8 and i == 2016
        clock = g.t0 + 300 * np.arange(last + 1)
        assert (
            clock[i] == origin
            and clock[-1] == end
            and not np.any(np.isfinite(analysis[i + 1 :]))
        )
        previous = keep["w"]
        current = {}
        for field, value in spec["water"].items():
            actual = getattr(previous, field)
            sha = warm.driver.array_digest
            assert (
                sha(actual) if isinstance(value, str) else [sha(o) for o in actual]
            ) == value, field
            a = getattr(w, field)
            current[field] = sha(a) if isinstance(value, str) else [sha(o) for o in a]
        assert (
            current
            == json.loads((HERE / "september-control.json").read_text())["water"]
        )
        receipt["water"] = current
        for key, bw in (("before", previous), ("after", w)):
            receipt[key] = adaptive.continuity(bw, g.dt, 0, last, keep["steps"])
        # Preserve both paths for the paired follow-up. These data have
        # historical forcing. No score after issue enters a predictor.
        _, _, legacy, _ = warm.qd.run(
            previous,
            src,
            g,
            0,
            i,
            [],
            every=last + 1,
            start=warm.solve.snapshot(initial),
        )
        receipt["original_state"] = warm.driver.state_digest(legacy)
        assert receipt["original_state"] == spec["free_origin"]
        rr, yt, _, _ = warm.qd.run(
            previous,
            src,
            g,
            i,
            last,
            given + held,
            every=3,
            start=warm.solve.snapshot(legacy),
        )
        with np.load(A / "cadence-sep18.npz") as z:
            np.testing.assert_array_equal(yt[:, 35:], z["free"])
        receipt["archive_match"] = int(yt[:, 35:].size)
        with (D / "legacy.cache").open("wb") as file:
            pickle.dump((previous, initial), file, protocol=5)
        receipt["legacy"] = warm.sha(D / "legacy.cache")
        # This private file is only opened by the scoring step.
        np.savez_compressed(D / "targets.npz", truth=verify, t=clock)
        receipt["target_sha"] = warm.sha(D / "targets.npz")
        extra = [(g.channel_ids.index(ch), x) for _, ch, x in loc]
        pre, point, cell, west = [], [], [], []

        def watch(k, tr, *_):
            if k >= i - 300:
                pre.append(warm.means(tr))
                point.append([tr.at(j, x) for _, j, x in given])
                cell.append([tr.at(j, x, operator="channel_cell") for _, j, x in given])
            if 0 < k <= i:
                west.append([tr.at(j, x) for j, x in extra])

        _, _, tr, b = warm.qd.run(
            w,
            src,
            g,
            0,
            i,
            [],
            every=last + 1,
            start=warm.solve.snapshot(initial),
            tally=watch,
        )
        receipt["state"] = warm.driver.state_digest(tr)
        assert (
            receipt["state"]
            == json.loads((HERE / "september-control.json").read_text())["free_origin"]
        )
        assert len(pre) == 301 and len(west) == 2016
        # Isolated reference control, without the later guarded start.
        rr, y, _, _ = warm.qd.run(
            w, src, g, i, last, given + held, every=3, start=warm.solve.snapshot(tr)
        )
        with np.load(A / "cadence-sep18.npz") as q:
            receipt["difference"] = float(np.max(abs(y[:, 35:] - q["free"])))
        receipt["held_free"] = digest(y[:, 35:])
        receipt["held_samples"] = len(y)
        moments = clock[i - 300 : i + 1]
        np.savez_compressed(
            SCR / (C + "-prelocation.npz"), points=point, cells=cell, t=moments
        )
        np.savez_compressed(D / "west.npz", y=west, t=clock[1 : i + 1])
        receipt["west"] = digest(np.asarray(west))
        receipt["pre"] = digest(np.asarray(point))
        st = (
            w,
            src,
            g,
            i,
            last,
            tr,
            clock,
            given,
            held,
            np.array(pre),
            analysis[i - 300 : i + 1].copy(),
        )
        with statefile.open("wb") as f:
            pickle.dump(st, f, protocol=5)
        receipt["cached"] = warm.sha(statefile)
        return {}

    with (
        patch.object(warm.driver, "paired", capture),
        patch.object(transport, "from_solver", compare),
    ):
        actual = warm.driver.run(
            base / "region",
            base / "run",
            base / "gauges.sqlite",
            "own",
            21,
            dsstool=base / "runtime/dsstool",
            origin=origin,
            end=end,
            warmup_days=7,
            conditional_observed_boundaries=True,
        )
    assert receipt["package"] == warm.check(base)
    receipt["observations"] = actual["observation_store_sha256"]
    save("september-launch.json", receipt)
    print(receipt["held_samples"], receipt["state"])


def archived():
    # The workspace is private. Never unpickle an external cache.
    ref = json.loads((HERE / "september-launch.json").read_bytes())
    assert ref["cached"] == warm.sha(statefile)
    with statefile.open("rb") as f:
        st = pickle.load(f)
    assert warm.driver.state_digest(st[5]) == ref["state"]
    return st


if __name__ == "__main__":
    prepare()
