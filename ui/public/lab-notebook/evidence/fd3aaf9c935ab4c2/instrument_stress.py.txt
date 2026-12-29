"""Paired perturbation simulations. Reuse a replay only on identical starting arrays."""

import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

# Keep both selections and their records disjoint. Identical starting
# arrays on the same replay use the same hash-validated cache.
RISK = "--risk" in sys.argv
if RISK:
    import sample_risk as loc
else:
    import localization as loc

PREFIX = "risk-" if RISK else ""
import replay_tide as rt
from breach import HERE, save
from warm import solve

CONDITIONS = ("omit", "west", "east", "high", "low")


def winner():
    selection = json.loads(
        (HERE / ("risk-choice.json" if RISK else "location-choice.json")).read_text()
    )["selected"]
    assert selection in loc.ARMS
    return selection


def key(tr):
    h = hashlib.sha256()
    for a in [tr.c, tr.cn, tr.cp, tr.v, tr.vp, *tr.cb, *tr.vb]:
        h.update(np.ascontiguousarray(a, dtype="<f8").tobytes())
    return h.hexdigest()


def trial(c, what, lo=0, hi=100):
    name = winner()
    with patch.object(rt, "initialize", lambda *args: {}):
        st, proof, points, _ = rt.start(c)
    w, s, g, i, last, tr, clock, obs, held, h, raw = st
    t = clock[i - 300 : i + 1]
    assert (
        len(held) == 8
        and len(obs) == 35
        and set(j for _, j, _ in held).isdisjoint(j for _, j, _ in obs)
    )
    channels = sorted({g.channel_ids[k] for _, k, _ in obs})
    assert all(isinstance(x, int) for x in channels)

    def init(channel=None, mode=None, ref=False):
        block = solve.snapshot(tr)
        values = raw.copy()
        k = g.channel_ids.index(channel) if channel is not None else -1
        if mode in ("high", "low"):
            values[:, [j for j, o in enumerate(obs) if o[1] == k]] *= (
                1.03 if mode == "high" else 0.97
            )
        args = rt.western.CFG, g, w, block, i, t, h, obs, values
        if ref:
            loc.research_start.initialize(*args)
        else:
            original = loc.proposal

            def shifted(*pars):
                y, rows, noise, xx = original(*pars)
                if mode in ("west", "east"):
                    xx[k] = np.clip(
                        xx[k] + (-1 if mode == "west" else 1) / tr.net.n[k], 0.0, 1.0
                    )
                return y, rows, noise, xx

            with patch.object(loc, "proposal", shifted):
                loc.state(*args, mode=name, skip=channel if mode == "omit" else None)
        return block

    directory = Path("sensitivity")
    directory.mkdir(exist_ok=True)
    cache = {key(init(ref=True)): "prior", key(init()): name}
    initial = key(tr)

    def run(block):
        sha = key(block)
        if sha in cache:
            return dict(sha=sha, reused=cache[sha])
        data = directory / (sha + ".npz")
        stamp = directory / (sha + ".json")
        if stamp.exists():
            info = json.loads(stamp.read_text())
            assert info["digest"] == hashlib.sha256(data.read_bytes()).hexdigest()
            return info
        lowest = float("inf")

        def audit(j, b, *_):
            nonlocal lowest
            for v in (b.c, b.cp, b.cn):
                assert np.isfinite(v).all()
                lowest = min(lowest, float(v.min()))

        rr, y, _, b = rt.qd.run(
            w, s, g, i, last, points, every=3, start=block, tally=audit
        )
        test = rt.validate(c, st, proof, rr, y, b, lowest)
        np.savez_compressed(data, t=clock[rr], y=y)
        info = dict(
            sha=sha,
            digest=hashlib.sha256(data.read_bytes()).hexdigest(),
            residual=test["residual"],
            minimum=lowest,
            added=block.added,
        )
        stamp.write_text(json.dumps(info, default=float))
        return info

    for channel in channels[lo:hi]:
        for mode in what:
            assert mode in CONDITIONS
            ref = run(init(channel, mode, True))
            test = run(init(channel, mode))
            record = dict(
                prior=ref, trial=test, channel=channel, direction=mode, candidate=name
            )
            assert key(tr) == initial
            (directory / f"{PREFIX}{mode}{channel}.json").write_text(
                json.dumps(record, default=float)
            )
            print(
                c,
                mode,
                channel,
                ref.get("reused", "rerun"),
                test.get("reused", "rerun"),
            )


def plan():
    a = winner()
    ids = {}
    for c in rt.CASES:
        data = json.loads((HERE / (c + "-" + a + ".json")).read_text())["initial"]
        ids[c] = sorted({d["channel"] for d in data["sites"]})
    assert all(c == ids["aug19"] for c in ids.values())
    save(
        PREFIX + "stress-scope.json",
        dict(name=a, channels=ids["aug19"], cases=rt.CASES),
    )
    print(a, ids["aug19"])


if __name__ == "__main__":
    if RISK:
        sys.argv.remove("--risk")
    if len(sys.argv) == 1:
        plan()
    else:
        trial(sys.argv[1], sys.argv[4:], int(sys.argv[2]), int(sys.argv[3]))
