"""Individual point reports. No changes to the conservative tracer state."""

import os
from contextlib import chdir
from pathlib import Path

import numpy as np
import replay_tide as rt

from change_skill import inputs, get, save, HERE, CASES
from common_screen import screen
from forecast_components import block

ARMS = ("lastcycle", "onecycle", "residence", "localgain", "unanimous", "allmiss")
ALIASES = {"Old R at Highway 4": "OH4", "Victoria Canal near Byron": "VCU"}


def evidence(c, names, issue, hold):
    with chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c):
        st, _ = rt.frozen(c)
    w, s, g, i, _, _, clock, obs, held, h, raw = st
    t = clock[i - 300 : i + 1]
    assert t[-1] == issue and len(held) == 8 and len(obs) == 35
    stats = {}
    for j, (label, k, _) in enumerate(obs):
        name = ALIASES.get(label, label)
        ix = names.index(name)
        assert ix not in range(2, 10) and name not in stats
        valid = np.flatnonzero(
            np.isfinite(raw[:, j]) & (raw[:, j] > 0) & np.isfinite(h[:, k])
        )
        if (
            len(valid) < 24
            or t[valid[-1]] - t[valid[0]] < 18 * 3600
            or issue - t[valid[-1]] > 3600
        ):
            continue
        ec = raw[valid, j]
        if not np.isfinite(hold[ix]):
            continue
        np.testing.assert_allclose(hold[ix], ec[-1], rtol=1.0e-9)
        q = w.flow[i - 299 : i + 1, k, :]
        outflow = np.maximum(0.0, -q[:, 0]) + np.maximum(0.0, q[:, 1])
        volume = w.volume[i, k]
        if volume <= 0:
            continue
        stats[name] = dict(
            n=len(valid),
            mean=ec.mean(),
            variance=ec.var(),
            last=ec[-1],
            end=t[valid[-1]],
            loss=outflow.astype(float).mean() / volume,
        )
    return stats


def project(t, issue, pred, hold, names, stats, training):
    trial = {name: pred.copy() for name in ARMS}
    reductions = {}
    for j, name in enumerate(names):
        if 2 <= j < 10 or not np.isfinite(hold[j]):
            continue
        y = pred[:, j]
        if name in stats:
            r = stats[name]
            shift = r["mean"] - block(y)[:, 0]
            trial["lastcycle"][:, j] = y + shift
            trial["onecycle"][:, j] = y + shift * np.exp(-(t - issue) / 90000.0)
            trial["residence"][:, j] = y + shift[0] * np.exp(-(t - issue) * r["loss"])
        history = training.get(name, [])
        if len(history) < 2:
            continue
        reductions[name] = weights = dict(
            localgain=np.clip(np.mean(history), 0.0, 1.0),
            unanimous=np.clip(max(history), 0.0, 1.0),
            allmiss=np.clip(max(history), 0.0, 1.0) if max(history) < 0.5 else 1.0,
        )
        for arm, v in weights.items():
            if v < 1.0:
                trial[arm][:, j] = hold[j] + v * (y - hold[j])
    return trial, reductions


def run():
    ledger = {}
    training = {}
    last = None
    for c in CASES:
        t, issue, obs, hold, names = inputs(c)
        assert last is None or last < issue
        stats = evidence(c, names, issue, hold)
        with get(c, "prior") as z:
            np.testing.assert_array_equal(t, z["t"])
            pred = z["y"]
        out, params = project(t, issue, pred, hold, names, stats, training)
        record = ledger[c] = dict(
            issue=issue, trained_to=last, history=stats, computed=params, negative={}
        )
        for key, y in out.items():
            assert np.isfinite(y).all()
            np.testing.assert_array_equal(y[:, 2:10], pred[:, 2:10])
            record["negative"][key] = int((y < 0.0).sum())
            np.savez_compressed(
                HERE / (c + "-" + key + ".npz"), t=t, y=np.maximum(y, 0.0)
            )
        for j, name in enumerate(names):
            if 2 <= j < 10 or not np.isfinite(hold[j]):
                continue
            ok = np.isfinite(obs[:, j])
            x = pred[ok, j] - hold[j]
            if ok.sum() >= 24 and x @ x > 1.0e-12:
                training.setdefault(name, []).append(
                    (obs[ok, j] - hold[j]) @ x / (x @ x)
                )
        last = t[-1]
    save("point-inputs.json", ledger)
    checks = screen("point", ARMS)
    for name, d in checks.items():
        biggest = max([v["worst"] for v in d["bands"].values()], key=lambda z: z[-1])
        print(name, sum(r["negative"][name] for r in ledger.values()), biggest)


if __name__ == "__main__":
    run()
