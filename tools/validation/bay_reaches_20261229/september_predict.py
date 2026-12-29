"""Freeze forecasts before opening any September 18 scoring labels."""

from september import (
    C,
    D,
    HERE,
    SCR,
    archived,
    digest,
    json,
    loc,
    np,
    save,
    sc,
    sys,
    warm,
)
from coupled import history


def point(c, g, given, held):
    locs = sc.rt.stations("river", c, g, given, held) + [
        next(s for s in given if s[0] == sc.rt.HOL)
    ]
    locs.extend(o for o in given if o[1:] not in [s[1:] for s in locs])
    assert len(locs) == 43
    index = [[x[1:] for x in given + held].index(s[1:]) for s in locs]
    assert sorted(index) == list(range(43))
    pos = [sc.rt.sample_in_arm(g, s) for s in locs]
    return pos + [(k, g.channel_ids.index(j), x) for k, j, x in loc], index


def forecast(st, c, key, weights):
    w, src, g, i, last, initial, clock, given, held, hist, y = st
    tr = warm.solve.snapshot(initial)
    t = clock[i - 300 : i + 1]
    cfg = sc.rt.western.CFG
    start = tr.c.copy()
    info = sc.research_start.initialize(cfg, g, w, tr, i, t, hist, given, y)
    control = tr.mass()
    supplied = tr.added
    u, a = weights
    d = sc.project(u - a * (tr.c - start), a, tr.v, tr.c, "")
    increment = tr.v @ d
    tr.c[:] += d
    tr.added += increment
    residual = abs(tr.mass() - control - (tr.added - supplied)) / control
    assert residual < 1e-10
    meter, index = point(c, g, given, held)
    lo = float("inf")

    def check(k, s, *_):
        nonlocal lo
        for z in [s.c, s.cp, s.cn, *s.cb]:
            assert np.isfinite(z).all()
            if z.size:
                lo = min(lo, z.min())

    rr, pred, _, budget = warm.qd.run(
        w, src, g, i, last, meter, every=3, start=tr, tally=check
    )
    ratio = abs(budget["unaccounted"]) / budget["mass_start"]
    assert ratio < 1.0e-6 and np.isfinite(pred).all() and lo >= 0.0
    assert len(rr) == 1344 and (clock[rr] == clock[i] + 900 * np.arange(1, 1345)).all()
    record = dict(
        name=key,
        increment=increment,
        added=tr.added,
        ledger=residual,
        budget=budget,
        residual=ratio,
        minimum=lo,
        locations=meter,
        index=index,
        fallback=info["fallback"],
        digest=digest(pred),
        clock=digest(clock[rr]),
        weights=digest([u, a]),
    )
    return pred, record


def rehearse():
    c = "sep03"
    st, _ = history(c)
    report = {}
    with np.load(SCR / "safe" / (c + "-weights.npz")) as f:
        weekly = f["leastref"]
    with np.load(SCR / (c + "-resist.npz")) as f:
        base = f["controlcloud"]
    with np.load(SCR / "extra" / (c + "-frozen.npz")) as f:
        for key, v in [
            ("cloudzero", base * 0),
            ("inverse", base),
            ("leastref", weekly),
        ]:
            a, b = forecast(st, c, key, v)
            with np.load(SCR / (c + "-" + key + ".npz")) as p:
                np.testing.assert_array_equal(a[:, :43], p["y"])
                np.testing.assert_array_equal(
                    a[:, 43:], p["western"] if key == "leastref" else f[key]
                )
            report[key] = b
            print("Verified", c, key, flush=True)
    save("september-rehearsal.json", report)


def freeze(keys):
    ref = json.loads((HERE / "sep18-stability-predictors.json").read_bytes())["shapes"]
    st = archived()
    with np.load(SCR / "stability" / (C + "-weights.npz")) as p:
        for key in keys:
            assert digest(list(p[key])) == ref[key]["digest"]
            a, b = forecast(st, C, key, p[key])
            np.savez_compressed(D / (key + "-prediction.npz"), forecast=a)
            save("september-" + key + "-forecast.json", b)
            print(key, b["residual"], b["digest"][:12], flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        rehearse()
    else:
        freeze(sys.argv[1:])
