"""Replay the current paired controls or a registered tracer-only partition."""

import hashlib
import json
import sys

import numpy as np
from exchange import GAUGES, PORTS
from exchange import HERE as PREV
from gradient import HOL, inputs
from transport_trials import load, qd, receipt, setup, stations, water_check

from ledger import HERE, Ledger, verify


def run(case, arm):
    inputs()
    state = load(case)
    water, src, g, issue, last, tr, clock, given, held, *_ = state
    extra = case in ("aug19", "oct18")
    proof = (
        json.loads((HERE / (case + "-inputs.json")).read_bytes())
        if extra
        else receipt(case)
    )
    water_check(water, proof)
    setup(case, "river", state, False)
    memory = arm in ("history", "history_split")
    western = memory or arm in ("west", "west_split")
    if western:
        from western import apply

        before = tr.c.copy()
        updates = apply(state)
    obs = stations("river", case, g, given, held) + [
        next(x for x in given if x[0] == HOL)
    ]
    if arm != "mixed":
        obs.extend(o for o in given if o[1:] not in [s[1:] for s in obs])
    if arm in ("mixed", "reference", "west", "history"):
        study = Ledger(tr, g)
    else:
        from partition import Partition

        study = Partition(
            tr, g, "separate" if arm in ("west_split", "history_split") else arm
        )
    if memory:
        from memory import initialize

        history = initialize(state, study, tr.c - before)
    tr.partition = study
    minimum = float("inf")

    def guard(i, tr, *_):
        nonlocal minimum
        assert np.isfinite(tr.c).all() and np.isfinite(tr.cp).all()
        minimum = min(minimum, float(tr.c.min()), float(tr.cp.min()))

    rr, y, _, budget = qd.run(
        water, src, g, issue, last, obs, every=3, start=tr, tally=guard
    )
    water_check(water, proof)
    relative = abs(budget["unaccounted"]) / budget["mass_start"]
    assert relative < 1e-6 and minimum >= 0 and np.isfinite(y).all()
    data = np.asarray(study.history)
    balance = np.asarray(study.balance)
    check = verify(data, balance)
    if extra:
        assert arm != "mixed"
        with np.load(HERE / "sep03-observed.npz") as f:
            np.testing.assert_array_equal(f["names"], [o[0] for o in obs])
        control = y
    else:
        with (
            np.load(PREV / (case + "-hol.npz")) as hol,
            np.load(PORTS / (case + "-river.npz")) as orig,
        ):
            np.testing.assert_array_equal(clock[rr], hol["t"])
            control = np.column_stack([orig["control"], hol["hol"]])
            if arm == "mixed":
                np.testing.assert_array_equal(control, y)
                assert relative == float(hol["residual"])
                with np.load(PREV / (case + "-storage.npz")) as old:
                    np.testing.assert_allclose(
                        data[:, 0, [2, 3, 0, 1]],
                        old["ledger"][:, :4],
                        rtol=1e-8,
                        atol=1e-5,
                    )
        info = json.loads((GAUGES / (case + "-river.json")).read_bytes())
        assert [o[0] for o in obs[:10]] == info["runs"]["control"]["stations"]
    if arm == "reference":
        from observations import record

        np.testing.assert_array_equal(y[:, : control.shape[1]], control)
        record(case, obs, given, held, clock[rr], clock[issue])
    if arm not in ("mixed", "reference"):
        with np.load(HERE / (case + "-reference.npz")) as ref:
            np.testing.assert_array_equal(ref["t"], clock[rr])
            control = ref["y"]
    change = float(np.max(np.abs(y[:, : control.shape[1]] - control)))
    if arm == "neutral":
        assert change < 1e-5
    out = HERE / (case + "-" + arm + ".npz")
    arrays = (
        {"ports": data, "balance": balance}
        if arm == "mixed"
        else ({} if arm in ("reference", "west", "history") else {"trace": study.trace})
    )
    np.savez_compressed(out, t=clock[rr], y=y, **arrays)
    rec = dict(
        sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        minimum=minimum,
        max_change=change,
        budget=relative,
        issue=int(clock[issue]),
        start=float(study.start),
        steps=len(data),
        **check,
    )
    if arm == "mixed":
        rec["available"] = [[n, int(g.channel_ids[i])] for n, i, x in given + held]
    elif arm not in ("reference", "west", "history"):
        rec.update(study.summary())
    if western:
        rec["western"] = updates
    if memory:
        rec["past"] = history
    out.with_suffix(".json").write_text(
        json.dumps(rec, indent=2, allow_nan=False) + "\n"
    )
    print(case, arm, relative, change, check)


if __name__ == "__main__":
    for arm in sys.argv[2:]:
        run(sys.argv[1], arm)
