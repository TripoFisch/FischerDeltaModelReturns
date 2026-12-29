"""Rebuild all hydraulic states before branching the four salt initializations."""

from pathlib import Path
from unittest.mock import patch
import json, sys, copy, shutil
import numpy as np
import coupled, os
from fdmr_plugins.dsm2 import operate
from meter_ec import digest
from sherman import HERE, SCR, save
from coupled import breach

LABELS = [
    "inverse",
    "levelmean",
    "penhalf",
    "joinweek",
    "joinhalf",
    "joinpart",
    "joinmed",
    "pathmix",
]
MZ = HERE.parent / "bay_montezuma_20261229"
CACHE = Path(os.environ["RESEARCH"]) / "build" / "montezuma"


def run(c, source):
    assert source in ("curve", "gentle", "straight")
    h = source + "check"
    ctrl = "original"
    baseline = (
        CACHE / (c + "-bend.npz") if source == "curve" else SCR / (c + "-original.npz")
    )

    opts = LABELS if source != "straight" else []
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
        parts = {k: f[k] for k in opts[:3]}
    with np.load(SCR / "carry" / (c + "-weights.npz")) as f:
        parts.update({k: f[k] for k in opts[3:]})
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
        _zero = None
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
            ref = baseline
            with np.load(ref) as p:
                np.testing.assert_array_equal(p["t"], clock[rr])
                if arm == "zero" and source != "gentle":
                    np.testing.assert_array_equal(p["y"], y[:, :43])
            info.update(minimum=minimum, budget=b, residual=err)
            np.savez_compressed(
                SCR / (ident + ".npz"), t=clock[rr], y=y[:, :43], western=y[:, 43:]
            )
            save(ident + "-trial.json", info)
            print(ident, round(err, 11), flush=True)
        answer["ran"] = True
        return transport(*args, **kwargs)

    tables = json.loads((MZ / "pressure-coefficients.json").read_bytes())
    positions = json.loads((MZ / (c + "-path-proof.json")).read_bytes())["positions_ft"]
    wide = 1 if source == "curve" else 0.5 if source == "gentle" else 0.0

    def modifier(net, hyd, tag):
        result = {}
        for key, r in tables.items():
            j = net.channel_ids.index(int(key))
            a, b, L, n, sec = net.channels[j]
            assert abs(L - r["length"]) < 1.0e-4 and abs(n - r["original"]) < 1.0e-6
            value = (
                r["bend"]
                if wide == 1
                else np.sqrt(n * n + wide * (r["bend"] ** 2 - n * n))
            )
            net.channels[j] = (a, b, L, value, sec)
            result[key] = dict(length=L, old=n, new=value)
        return result

    sim = operate.simulate
    stage = []

    def wrap(op, hyd, specs, first, watch=None, points=False):
        assert points and watch is None

        def trace(j, w):
            if w.time <= clock[i]:
                return
            y0, q0 = w.at(512, 7234.0)
            y1, q1 = w.at(513, 0.0)
            yn, qn = w.at(513, 12967.0)
            cp, fp = w.at(*positions["CSE"])
            stage.append([w.time, y0, y1, yn, q0, q1, qn, cp])

        return sim(op, hyd, specs, first, watch=trace, points=points)

    with (
        patch.object(breach, "initialize", restart),
        patch.object(breach.qd, "run", track),
        patch.object(operate, "simulate", wrap),
    ):
        coupled.run(c, h, modifier)
    assert answer["ran"]
    z = np.asarray(stage)
    np.testing.assert_array_equal(z[:, 0], clock[i + 1 : end + 1])
    if source == "curve":
        with np.load(CACHE / c / (c + "-bend-monitor.npz")) as a:
            np.testing.assert_array_equal(z, a["stages"][:, [0, 1, 2, 3, 4, 5, 6, 9]])
    np.savez_compressed(SCR / (c + "-" + source + "-levels.npz"), stage=z)
    with (
        np.load(SCR / (c + "-" + h + ".npz")) as a,
        np.load(SCR / (c + "-" + source + "zero.npz")) as ref,
    ):
        for key in ("y", "t"):
            np.testing.assert_array_equal(a[key], ref[key])
    for k in ["zero", *opts]:
        shutil.copyfile(
            SCR / (c + "-" + h + "-water.npz"),
            SCR / (c + "-" + source + k + "-water.npz"),
        )
    save(
        c + "-" + h + "-identity.json",
        dict(
            source=source,
            stage=digest(z),
            clock=True,
            original_reference=source == "straight",
            independent_bend=source == "curve",
            transfer_factor=wide,
        ),
    )


if __name__ == "__main__":
    run(*sys.argv[1:])
