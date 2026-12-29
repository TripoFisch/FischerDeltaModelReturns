"""Rebuild all hydraulic states before branching the four salt initializations."""

from pathlib import Path
from unittest.mock import patch
import json, sys, copy, shutil
import numpy as np
import coupled, fringe, overbank
from circuit import adapted
from meter_ec import digest
from sherman import HERE, SCR, save
from coupled import breach

LABELS = ["inverse", "levelmean", "penhalf", "mudjoint"]


def run(c, source):
    h, ctrl = {
        "bench": ("benchcheck", "thinmid"),
        "margin": ("margincheck", "deepstrip"),
    }[source]
    opts = LABELS
    old, _ = coupled.history(c)
    _, _, prior, i, end, _, clock = old[:7]
    answer = {}
    original = breach.initialize

    def restart(cfg, g, w, tr, *args, **kw):
        assert not answer
        initial = tr.c.copy()
        out = original(cfg, g, w, tr, *args, **kw)
        answer.update(before=tr.c - initial, mass=tr.mass())
        return out

    transport = breach.qd.run
    with np.load(SCR / (c + "-resist.npz")) as f:
        parts = {k: f[k] for k in opts[:-1]}
    with np.load(SCR / "mud" / (c + "-weights.npz")) as f:
        parts["mudjoint"] = f["mudjoint"]
    pos = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"]

    def track(*args, **kwargs):
        if not answer or len(args) < 6 or not args[5] or int(args[3]) != i:
            return transport(*args, **kwargs)
        w, src, g, k, last, stations = args[:6]
        start = kwargs["start"]
        assert k == i and last == end and len(stations) == 43
        assert list(prior.channel_ids) == list(g.channel_ids)
        for name in ["n", "first", "length", "channel_of"]:
            np.testing.assert_array_equal(
                getattr(g.net, name), getattr(prior.net, name)
            )
        extra = [(key, g.channel_ids.index(ch), where) for key, ch, where in pos]
        zero = None
        for arm in ["zero", *opts]:
            ident = c + "-" + source + arm
            tr = copy.deepcopy(start)
            info = dict(shared=c + "-" + h, baseline=ctrl, design="frozen input grid")
            if arm != "zero":
                x, weight = parts[arm]
                assert len(x) == len(tr.c)
                dc = np.maximum(-tr.c, x - weight * answer["before"])
                mass = tr.v @ dc
                tr.c[:] += dc
                tr.added += mass
                assert np.isfinite(tr.c).all() and tr.c.min() >= 0
                err = abs(tr.mass() - answer["mass"] - mass) / answer["mass"]
                assert err < 1.0e-10
                info.update(
                    input=digest([x, weight]),
                    balance=err,
                    increment=mass,
                    analysis_mass=tr.mass(),
                    updated=int(np.count_nonzero(dc)),
                )
            minimum = float("inf")

            def monitor(t, q, *_):
                nonlocal minimum
                for a in (q.c, q.cp, q.cn):
                    assert np.isfinite(a).all()
                    minimum = min(minimum, a.min())

            rr, y, _, b = transport(
                w, src, g, i, end, [*stations, *extra], every=3, start=tr, tally=monitor
            )
            err = abs(b["unaccounted"]) / b["mass_start"]
            assert (
                err < 1e-6
                and minimum >= 0
                and y.shape[1] == 47
                and np.isfinite(y).all()
            )
            ref = SCR / (c + "-" + ctrl + ".npz")
            with np.load(ref) as p:
                np.testing.assert_array_equal(p["t"], clock[rr])
                if arm == "zero":
                    np.testing.assert_array_equal(p["y"], y[:, :43])
            info.update(minimum=minimum, budget=b, residual=err)
            np.savez_compressed(
                SCR / (ident + ".npz"), t=clock[rr], y=y[:, :43], western=y[:, 43:]
            )
            save(ident + "-trial.json", info)
            print(ident, round(err, 11), flush=True)
        answer["ran"] = True
        return transport(*args, **kwargs)

    with (
        patch.object(breach, "initialize", restart),
        patch.object(breach.qd, "run", track),
    ):
        if source == "bench":
            share = json.loads((HERE / "corridor.json").read_text())["positive"][
                "min_share"
            ]
            overbank.CHOICES[h] = (share, 0.5, None)
            overbank.perform(c, h)
        else:
            start = '"deepstrip": ("min", False),'
            launch = adapted(fringe.movement, start, '"margincheck": ("min", False),')
            launch(c, h)
    assert answer["ran"]
    for tail in [".npz", "-water.npz"]:
        base = SCR / (c + "-" + ctrl + tail)
        check = SCR / (c + "-" + h + tail)
        with np.load(base) as a, np.load(check) as m:
            for key in a.files:
                np.testing.assert_array_equal(a[key], m[key])
        if "water" in tail:
            for k in ["zero", *opts]:
                shutil.copyfile(check, SCR / (c + "-" + source + k + tail))
    save(
        c + "-" + h + "-identity.json",
        dict(control=ctrl, cells=True, water=True, salt=True),
    )


if __name__ == "__main__":
    run(*sys.argv[1:])
