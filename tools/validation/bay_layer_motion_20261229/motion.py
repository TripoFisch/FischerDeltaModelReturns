"""Test a split, conservative two-layer loop on the unchanged transport run."""

import sys, json
from pathlib import Path
from contextlib import chdir
import numpy as np
from local_trials import start, rt
from port_source import baseline, HIST, HY, digest, PCT, CASES
from port_exchange import edges
from circulation import Circulation

OUT = Path(__file__).resolve().parent / "motion"
OUT.mkdir(exist_ok=True)
MODES = ("control", "opposing", "all", "remix", "density")


def one(c, mode):
    with chdir(HIST / c):
        st, proof, obs, _ = start(c)
    w, src, g, i, last, tr, clock = st[:7]
    survey = json.loads((HY / (c + "-survey.json")).read_text())["positions"]["PCT"]
    pos = survey["cases"]["DWR 2026 PCT66"]["x"]
    assert obs[5][0] == PCT and g.channel_ids[obs[5][1]] == 438
    a, b, weight, length = edges(g, w, i, tr, True)
    cells, rel = np.unique(np.r_[a, b], return_inverse=True)
    ia, ib = np.split(rel, 2)
    original = tr._advance
    model = Circulation(ia, ib, weight, tr.net.dx[cells], g.dt,
                        "opposing" if mode == "control" else mode)
    info = dict(mode=mode, case=c, links=len(a), excursion=length, minimum=1e30)

    def advance(water):
        steps = original(water)
        if mode != "control":
            v = tr.v[cells]
            channel = tr.net.channel_of[cells]
            u = water.q_end[channel].mean(axis=1) * tr.net.dx[cells] / v
            tr.c[cells] = model.step(tr.c[cells], v, u)
        return steps

    def audit(k, q, *unused):
        for x in (q.c, q.cn, q.cp):
            assert np.isfinite(x).all()
            info["minimum"] = min(info["minimum"], float(x.min()))

    tr._advance = advance
    rr, y, _, budget = rt.qd.run(
        w,
        src,
        g,
        i,
        last,
        obs + [("km66", obs[5][1], pos)],
        every=3,
        start=tr,
        tally=audit,
    )
    info.update(model.stats)
    assert info["volume"] < 1e-12
    reference = rt.validate(c, st, proof, rr, y, budget, info["minimum"])
    info["residual"] = float(reference["residual"])
    assert abs(info["residual"]) < 1e-6
    t = clock[rr]
    ts, v = baseline(c)
    np.testing.assert_array_equal(t, ts)
    if mode == "control":
        np.testing.assert_array_equal(y[:, :43], v)
    else:
        assert info["visits"] == last - i
    assert info["closure"] < 1e-12 and info["max_turnover"] <= 0.5000001
    path = OUT / f"{c}-{mode}.npz"
    np.savez_compressed(path, t=t, y=y)
    info["sha256"] = digest(path)
    path.with_suffix(".json").write_text(json.dumps(info, indent=2) + "\n")
    print(c, mode, round(length), info["residual"], info["visits"], flush=True)


if __name__ == "__main__":
    for mode in sys.argv[2:] or MODES:
        assert mode in MODES and sys.argv[1] in CASES
        one(sys.argv[1], mode)
