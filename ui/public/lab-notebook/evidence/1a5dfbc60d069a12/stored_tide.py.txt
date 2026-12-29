"""Run multiple tracer histories on the identical verified east layout."""

import copy
from pathlib import Path
from unittest.mock import patch
import sys
import os
import numpy as np
import fdmr_py
from breach import HERE, save, means, initialize, western, solve, qd, CH
from valve_trial import Endpoints
import layout_review as layout
from local_trials import Pump, SLOW
from pocket import Pocket

MODES = ("eve", "evefast", "evesweep", "evewash", "dayfill", "daydrain")


def branches(c, w, src, g, initial, i, last, clock, given, past, positioned, normal):
    p = g.pool_names.index("liberty")
    for tag in MODES:
        low = float("inf")

        def audit(k, x, *_):
            nonlocal low
            for a in (x.c, x.cp, x.cn):
                assert np.isfinite(a).all()
                low = min(low, float(a.min()))

        details = {}
        if tag.startswith("day"):
            tr = copy.deepcopy(normal)
            box = Pump(tr, p, tag[3:], w.pool_volume[: i + 1, p], g.dt)
            details["daily"] = box.daily
        else:
            tr = solve.snapshot(initial)
            which = {
                "eve": "remote",
                "evefast": "near",
                "evesweep": "pulse",
                "evewash": "remote",
            }[tag]
            box = Pocket(tr, p, SLOW, which)
            prior = np.full((301, len(g.channel_ids)), np.nan)

            def collect(k, x, *args):
                audit(k, x)
                if k >= i - 300:
                    prior[k - i + 300] = means(x)

            _, _, tr, b = qd.run(
                w, src, g, 0, i, [], every=last + 1, start=tr, tally=collect
            )
            assert (
                np.isfinite(prior).all()
                and abs(b["unaccounted"] / b["mass_start"]) < 1e-6
            )
            init = initialize(
                western.CFG, g, w, tr, i, clock[i - 300 : i + 1], prior, given, past
            )
            assert box.combined == tr.cp[p]
            details.update(
                warm=b,
                restart=init["fallback"],
                before=[box.port, box.north, box.combined],
            )
            if tag == "evewash":
                box.port = box.north = box.combined
        rr, y, _, b = qd.run(
            w, src, g, i, last, positioned, every=3, start=tr, tally=audit
        )
        ratio = abs(b["unaccounted"] / b["mass_start"])
        assert ratio < 1e-6 and box.err < 1e-12 and low >= 0 and np.isfinite(y).all()
        with np.load(HERE / (c + "-easttest.npz")) as old:
            np.testing.assert_array_equal(old["t"], clock[rr])
            q = w.flow[i + 1 : last + 1, [g.channel_ids.index(k) for k in CH]].astype(
                float
            )
            np.testing.assert_array_equal(q, old["ends"])
        details.update(residual=ratio, budget=b, minimum=low, mixing=box.err)
        np.savez_compressed(
            HERE / (c + "-" + tag + ".npz"),
            t=clock[rr],
            y=y,
            history=np.array(box.history),
        )
        save(c + "-" + tag + ".json", details)
        print(c, tag, ratio)


def run(pkg, c):
    assert (
        Path(fdmr_py.__file__).resolve().parent
        == Path(os.environ["RESEARCH"]) / "build/valve"
    )
    os.environ["DELTA_RESEARCH_VALVE"] = "minimum"
    with patch.object(layout, "Steps", Endpoints):
        layout.trial(
            pkg,
            c,
            "islandcopy",
            base="valveminimum",
            tol=1e-4,
            collect=True,
            opening="eastfixed",
            history=branches,
        )
    with (
        np.load(HERE / (c + "-easttest.npz")) as x,
        np.load(HERE / (c + "-islandcopy.npz")) as y,
    ):
        np.testing.assert_array_equal(x["y"], y["y"])


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2])
