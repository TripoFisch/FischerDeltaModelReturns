"""Apply one fully booked post-spinup correction, then forecast without later updates."""

from pathlib import Path
from unittest.mock import patch
import sys, os
import numpy as np
import replay_tide as rt
import research_start
from sherman import SCR, save
from meter_ec import digest


def project(x, weight, v, c, method):
    """Two ways to make initial salt redistribution exactly neutral."""
    d = np.maximum(-c, x)
    if method == "paired":
        take = float(v @ np.maximum(-d, 0))
        give = float(v @ np.maximum(d, 0))
        if min(take, give) <= 0:
            return d * 0
        return np.where(d > 0, d * min(1, take / give), d * min(1, give / take))
    if method == "neutral":
        # The offset is applied only to the region supported by the tags.
        use = weight > 1e-7
        if not use.any():
            return d * 0.0
        z, vv, b = x[use], v[use], c[use]
        lo, hi = min(z), max(z)
        for _ in range(80):
            mid = (lo + hi) / 2
            mass = vv @ np.maximum(-b, z - mid)
            if mass > 0:
                lo = mid
            else:
                hi = mid
        result = d * 0.0
        result[use] = np.maximum(-b, z - hi)
        return result
    return d


def run(c, tag):
    updates = {}

    def f(cfg, g, water, tr, issue, times, history, given, readings):
        start = tr.c.copy()
        info = research_start.initialize(
            cfg, g, water, tr, issue, times, history, given, readings
        )
        base = tr.mass()
        before = tr.added
        correction = tr.c - start
        key, _, variant = tag.partition("_")
        with np.load(SCR / (c + "-weights.npz")) as p:
            x, weight = p[key]
        # Subtract the share already present in the guarded analysis.
        raw = x - weight * correction
        d = project(raw, weight, tr.v, tr.c, variant)
        increment = tr.v @ d
        tr.c[:] += d
        tr.added += increment
        assert tr.c.min() >= 0 and np.isfinite(tr.c).all()
        relative = abs(tr.mass() - base - (tr.added - before)) / base
        assert relative < 1e-10
        if variant:
            assert variant in ("neutral", "paired") and abs(increment) < 1e-10 * base
        updates.update(
            fallback=info["fallback"],
            earlier_added=before,
            initial=base,
            analysis_added=increment,
            l1=tr.v @ abs(d),
            clipped=int(np.sum(raw + tr.c - d < 0)),
            relative=relative,
            extremes=[d.min(), d.max()],
            updated=int((d != 0).sum()),
            weights=digest([x, weight]),
        )
        return info

    with patch.object(rt, "initialize", f):
        st, proof, obs, _ = rt.start(c)
    w, src, g, i, last, tr, clock = st[:7]
    low = float("inf")

    def audit(k, q, *_):
        nonlocal low
        for z in (q.c, q.cn, q.cp):
            assert np.isfinite(z).all()
            low = min(low, float(z.min()))

    rr, y, _, b = rt.qd.run(w, src, g, i, last, obs, every=3, start=tr, tally=audit)
    updates.update(rt.validate(c, st, proof, rr, y, b, low))
    with np.load(rt.HERE / (c + "-margin.npz")) as p:
        np.testing.assert_array_equal(clock[rr], p["t"])
        if tag == "cloudzero":
            np.testing.assert_array_equal(y, p["y"])
        updates["largest"] = np.max(abs(y - p["y"]))
    np.savez_compressed(SCR / (c + "-" + tag + ".npz"), y=y, t=clock[rr])
    save(c + "-" + tag + "-trial.json", updates)
    print(c, tag, updates["largest"], updates["residual"], flush=True)


if __name__ == "__main__":
    c = sys.argv[1]
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c)
    for tag in sys.argv[2:]:
        run(c, tag)
