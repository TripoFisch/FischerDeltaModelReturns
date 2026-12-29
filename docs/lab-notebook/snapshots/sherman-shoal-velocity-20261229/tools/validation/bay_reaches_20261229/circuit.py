"""A second, terrain-screened western topology sensitivity, with no added prism.

Only load the solver and replay functions from the pinned checkout. The extra
link is appended after all rivers. All previously surveyed stations retain
their IDs and channel distances. No new boundary variables or salt mass.
"""

import sys, inspect, json
from pathlib import Path
from unittest.mock import patch
import numpy as np
from fdmr_runner import shadow as runner
from fdmr_plugins.dsm2 import shadow_transport as source
from axial import sections, set_sections, check, scaled, storage, KNOTS, transfer_mass
import coupled, breach
from sherman import SCR, save
from strip_trial import launch

NEW = 90001
# Fractions bracket a disappearing link and redistribution within 297.
TESTS = {
    "tiny": (0.002, 2250.0),
    "small": (0.01, 2250.0),
    "sidewater": (0.35, 2250.0),
    "sidewide": (0.8, 2250.0),
    "shortway": (0.35, 1672.611832957),
    "sidepart": (0.10, 2250.0),
}


def adapted(function, before, after):
    code = inspect.getsource(function)
    assert code.count(before) == 1
    # Pinned helper functions only. Retain the original globals so the
    # normal warm cache, receipt path and replay checks all still apply.
    local = {}
    exec(
        compile(code.replace(before, after), "<append-one>", "exec"),
        function.__globals__,
        local,
    )
    return local[function.__name__]


def run(c, arm):
    orig_expand = runner.expand
    fraction, length = TESTS[arm]
    notes = {}
    restored = []

    def expand(net, h, *args, **kw):
        result = orig_expand(net, h, *args, **kw)
        assert NEW not in net.channel_ids and len(net.channels) == len(
            net.midpoints
        ) == len(h.initial[1])
        x = net.channel_ids.index(297)
        start = net.node_ids.index(354)
        left, right, l, n, _ = net.channels[x]
        assert net.node_ids[left] == 459 and net.node_ids[right] == 470
        original = sections(net, x)
        lateral = [scaled(part, 1 - fraction) for part in original]
        new = [scaled(part, fraction * l / length) for part in original]
        err = check(original, l, new, length, lateral, fraction)
        set_sections(net, x, lateral)
        z, q = h.initial[1][x]
        z0 = h.initial[0][start]
        # Partition the inherited flows as well as the three cross sections.
        h.initial[1][x] = (z, (np.asarray(q) * (1 - fraction)).tolist())
        h.initial[1].append(([z0, z[1]], (np.asarray(q) * fraction).tolist()))
        net.channels.append((start, right, length, n, [new[0], new[2]]))
        net.midpoints.append([new[1]])
        net.channel_ids.append(NEW)
        notes.update(
            storage_error=err,
            first_level_m=z0,
            old_level_m=z[0],
            length_m=length,
            share=fraction,
        )
        return result

    grid_fn = adapted(
        source._solver_grid,
        "    # A carried reach",
        "    disp[90001] = disp[297]\n    # A carried reach",
    )
    transfer_fn = adapted(
        source.transfer,
        "        if cid not in common:",
        "        if cid == 90001:\n            block.c[new]=0.0\n            continue\n        if cid not in common:",
    )

    def start(base, warm, g, w, joins):
        t, proof = transfer_fn(base, warm, g, w, joins)
        restored.append(g)
        info = transfer_mass(t, g, 297, NEW, fraction)
        notes.update(info)
        return t, proof

    dry = adapted(
        breach.run,
        "old.channel_ids == g.channel_ids",
        "list(old.channel_ids) + [90001] == list(g.channel_ids)",
    )

    def probe(pkg, case, arm, review, history=None):
        def check_extra(st, w, y, labels):
            prior, i, end = st[2:5]
            [g] = restored
            assert list(g.channel_ids[:-1]) == list(prior.channel_ids)
            assert g.channel_ids[-1] == NEW
            j = g.channel_ids.index(297)
            x = g.channel_ids.index(NEW)
            notes["initial_joint_m3"] = float(w.volume[0, j] + w.volume[0, x])
            notes["initial_old_m3"] = float(st[0].volume[0, j])
            notes["shift_m3"] = notes["initial_joint_m3"] - notes["initial_old_m3"]
            q = w.flow[i + 1 : end + 1, x].astype(float)
            v = w.volume[i : end + 1, x].astype(float)
            opposite = w.flow[i + 1 : end + 1, j, 1] * q[:, 1] < 0
            err = np.diff(v) - g.dt * (q[:, 0] - q[:, 1])
            r = abs(err).sum() / (g.dt * abs(q).sum())
            notes.update(
                ledger=r,
                peak_m3=float(abs(err).max()),
                mean=float(q[:, 1].mean()),
                gross=float(abs(q[:, 1]).mean()),
                counter_hours=float(opposite.sum() * g.dt / 3600),
                min_store=float(v.min()),
            )
            assert np.isfinite(q).all() and v.min() > 0 and r < 1e-5
            np.savez_compressed(SCR / (case + "-" + arm + "-side.npz"), q=q, v=v)
            review(st, w, y, labels)

        dry(pkg, case, arm, check_extra, history)

    with (
        patch.object(runner, "expand", expand),
        patch.object(source, "_solver_grid", grid_fn),
        patch.object(source, "transfer", start),
        patch.object(breach, "run", probe),
    ):
        launch(c, arm, lambda n, h, a: dict(connect=[354, 470], share=fraction))
    save(c + "-" + arm + "-inventory.json", notes)
    print(notes, flush=True)


if __name__ == "__main__":
    run(*sys.argv[1:])
