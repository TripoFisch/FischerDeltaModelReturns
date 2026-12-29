"""Audit the portable reporting API against every replayed station."""

from contextlib import chdir
from pathlib import Path
import os
import numpy as np
from fdmr_plugins.transport.channel_memory import estimate

from change_skill import inputs, get, CASES, save, HERE, read
from gauge_prediction import ALIASES, rt


def verify():
    evidence = read(HERE / "point-inputs.json")
    checks = {}
    for c in CASES:
        with chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c):
            st, _ = rt.frozen(c)
        w, _, g, i, last, _, clock, gauges, held, h, raw = st
        t, issue, _, hold, names = inputs(c)
        assert issue == clock[i]
        with get(c, "prior") as old, get(c, "traceoldoutside") as ref:
            np.testing.assert_array_equal(t, old["t"])
            np.testing.assert_array_equal(t, ref["t"])
            base, truth = old["y"], ref["y"]
        trial = base.copy()
        active = []
        for col, (name, k, _) in enumerate(gauges):
            name = ALIASES.get(name, name)
            j = names.index(name)
            assert not 2 <= j < 10
            if not np.isfinite(hold[j]):
                continue
            mask = np.isfinite(raw[:, col]) & np.isfinite(h[:, k])
            data = np.column_stack([clock[i - 300 : i + 1], raw[:, col]])[mask]
            if w.volume[i, k] <= 0:
                continue
            args = (
                clock[i : last + 1],
                w.volume[i : last + 1, k],
                w.flow[i + 1 : last + 1, k, 0],
                t,
                base[:, j],
            )
            trial[:, j] = estimate(*args, data, replay=True)
            extra = np.vstack(
                [
                    np.column_stack([data, data[:, 0]]),
                    [issue + 300, 999999.0, issue + 300],
                    [issue, 12345.0, issue + 900],
                ]
            )
            np.testing.assert_array_equal(trial[:, j], estimate(*args, extra))
            if not np.array_equal(base[:, j], trial[:, j]):
                active.append(name)
        np.testing.assert_array_equal(trial[:, 2:10], base[:, 2:10])
        diff = float(abs(trial - truth).max())
        assert np.isfinite(trial).all() and trial.min() >= 0
        assert diff < 1.0e-8, (
            c,
            names[np.argmax(np.max(abs(trial - truth), axis=0))],
            diff,
        )
        assert set(active) <= evidence[c]["history"].keys()
        checks[c] = dict(
            active=active,
            points=trial.size,
            maximum=diff,
            eligible=len(evidence[c]["history"]),
        )
        print(c, len(active), trial.size, diff)
    save("channel-reproduction.json", checks)


if __name__ == "__main__":
    verify()
