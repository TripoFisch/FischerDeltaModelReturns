"""Paired test on supported, disjoint calibration reaches."""

import json
import sys

import numpy as np
from warm import qd

from common_west import HERE, frozen, restart, water_check, western
from west_start import initialize, sample_in_arm


def run(case, arm):
    st, proof = frozen(case)
    w, src, g, issue, last, tr, clock, given, held, prior, past = st
    times = clock[issue - 300 : issue + 1]
    cfg = western.CFG
    if arm == "existing":
        obs = restart(case, st)
    else:
        assert arm == "revised"
        from common_west import HOL, stations

        initialize(cfg, g, w, tr, issue, times, prior, given, past)
        obs = stations("river", case, g, given, held) + [
            next(x for x in given if x[0] == HOL)
        ]
        obs.extend(o for o in given if o[1:] not in [s[1:] for s in obs])
        obs = [sample_in_arm(g, s) for s in obs]
    entries = [
        s for s in cfg["salt_start"] if s["site"] in {"LIB", "MSD", "SRH", "TRN"}
    ]
    assert len(entries) == 4
    used = {
        i
        for r in cfg["salt_start"]
        if r["site"] in ("OH4", "VCU", "DSJ", "FAL")
        for i in r["channels"]
    } | {215, 260}
    readings = {}
    for s in entries:
        assert used.isdisjoint(s["channels"])
        for h in [s, *s.get("confirm", [])]:
            idx = [
                i for i, r in enumerate(given) if g.channel_ids[r[1]] == h["channel"]
            ]
            if not idx:
                continue
            (j,) = idx
            assert given[j] not in held
            readings[h["site"]] = [
                (int(t), float(x))
                for t, x in zip(times, past[:, j], strict=True)
                if np.isfinite(x)
            ]
    log = western.salt_restart.initialize(g, tr, times, prior, entries, readings)
    low = float("inf")

    def check(i, q, *_):
        nonlocal low
        for v in [q.c, q.cp, q.cn]:
            assert np.isfinite(v).all()
            low = min(low, float(v.min()))

    check(issue, tr)
    rr, y, _, b = qd.run(w, src, g, issue, last, obs, every=3, start=tr, tally=check)
    water_check(w, proof)
    residual = abs(b["unaccounted"]) / b["mass_start"]
    assert residual < 1e-6 and low >= 0
    dest = HERE / (case + "-" + arm + ".npz")
    np.savez_compressed(dest, t=clock[rr], y=y)
    log.update(residual=residual, minimum=low)
    dest.with_suffix(".json").write_text(
        json.dumps(log, indent=2, allow_nan=False) + "\n"
    )
    print(case, arm, residual, [p["site"] for p in log["gauges"] if "difference" in p])


if __name__ == "__main__":
    for arm in ("existing", "revised"):
        run(sys.argv[1], arm)
