"""Bounded loop-current replays with the guarded issue state."""

from dataclasses import replace
from pathlib import Path
import sys
import numpy as np
from fdmr_plugins.dsm2.network import read
from local_trials import start, rt, save, HERE
from flow_truth import channels
import loop_pressure as loop


def trial(pkg, c, arms):
    net, _ = read(
        pkg
        / ("20261119T1200Z-asof" if c == "nov19" else "run")
        / "output/hist_fc_mss.h5",
        100,
        4,
    )
    for arm in arms:
        st, proof, obs, _ = start(c)
        w, src, g, i, last, tr, clock, *_ = st
        m = len(net.channels)
        assert net.channel_ids == g.channel_ids[:m]
        N, B = loop.basis(g.net.up[:m], g.net.down[:m])
        target = [g.channel_ids.index(k) for k in (309, 310)]
        idx, C = loop.component(N, target)
        assert set(target).issubset(idx)
        L, n, A, R = loop.factors(
            net, idx, w.volume[i + 1 : last + 1, idx].astype(float)
        )
        extra = np.zeros(len(idx))
        specs = channels()
        for j in target:
            loc = np.flatnonzero(idx == j)[0]
            extra[loc] = specs[g.channel_ids[j]][1].length - L[loc]
            assert extra[loc] > 0
        q = w.flow[i - 299 : last + 1, idx].astype(float).mean(2)
        dq, stats = loop.correction(C, q, L, extra, n, A, R, g.dt, arm)
        gap = abs(B[:, idx] @ dq.T).max()
        assert gap < 1.0e-9
        flow = w.flow.astype(float)
        flow[i + 1 : last + 1, idx] += dq[:, :, None]
        np.testing.assert_allclose(
            np.diff(flow, axis=2),
            np.diff(w.flow.astype(float), axis=2),
            atol=1.0e-10,
            rtol=0,
        )
        if arm == "zero":
            np.testing.assert_array_equal(flow, w.flow)
        low = float("inf")

        def audit(j, qa, *_):
            nonlocal low
            for v in (qa.c, qa.cp, qa.cn):
                assert np.isfinite(v).all()
                low = min(low, float(v.min()))

        rr, y, _, b = rt.qd.run(
            replace(w, flow=flow), src, g, i, last, obs, every=3, start=tr, tally=audit
        )
        notes = rt.validate(c, st, proof, rr, y, b, low)
        with np.load(rt.HERE / (c + "-margin.npz")) as z:
            np.testing.assert_array_equal(z["t"], clock[rr])
            maxdiff = abs(y - z["y"]).max()
        if arm == "zero":
            assert maxdiff < 1.0e-5
        columns = [g.channel_ids.index(x) for x in rt.CH]
        ends = flow[i + 1 : last + 1, columns]
        mean = ends.mean(2)
        old = w.flow[i + 1 : last + 1, columns].astype(float).mean(2)
        notes.update(
            stats,
            changed=maxdiff,
            channels=len(idx),
            cycles=C.shape[1],
            gap=gap,
            net_change_m3=dict(
                zip(map(str, rt.CH), list(g.dt * (mean - old).sum(0)), strict=True)
            ),
        )
        tag = c + "-loop" + arm
        np.savez_compressed(HERE / (tag + ".npz"), y=y, t=clock[rr], ends=ends)
        save(tag + ".json", notes)
        print(c, arm, notes["residual"], maxdiff, gap)


if __name__ == "__main__":
    trial(Path(sys.argv[1]), sys.argv[2], sys.argv[3:])
