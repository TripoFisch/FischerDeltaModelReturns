"""Test the two-anchor fallback and Emmaton's mapped bank with identical water."""

import sys
from unittest.mock import patch

import lanes
import numpy as np

from replay_tide import EMM, HERE, WEST, qd, save, start, validate, western
from research_start import apply


def correct(st, info, arm, levels=None, scales=(1.0, 1.0)):
    _w, _src, g, i, _last, tr, clock, given, _held, hist, values = st
    return apply(
        western.CFG,
        g,
        tr,
        clock[i - 300 : i + 1],
        hist,
        given,
        values,
        info,
        policy=arm,
        levels=levels,
        scales=scales,
    )


class Bank(lanes.Lanes):
    grouped = False

    def activate(self):
        super().activate()
        if self.grouped:
            from run_grouped import identity

            self.tr.net.parent_ports = identity(
                self.tr.net, [r[0] for r in self.rows.values()]
            )

    def sample(self, j, x, **kw):
        if not self.active or j not in self.rows:
            return self.read(j, x, **kw)
        idx, area, *_ = self.rows[j]
        val = np.array([self.read(k, x, **kw) for k in idx])
        self.bulk.append(float(area @ val))
        return float(np.average(val[[2, 5]], weights=area[[2, 5]]))


def run(case, arm):
    model = "memory" if arm == "coupled" else arm.removeprefix("group-")
    if arm == "pairedtrend":
        from front_tide import start_front

        (st, proof, obs, info), extra = start_front(case)
    else:
        st, proof, obs, info = start(case)
    w, src, g, i, last, tr, clock, *_ = st
    bank = None
    if model in ("partition", "memory", "instant", "depth"):
        with patch.dict(lanes.SITES, {"emmaton": ("EMM",)}):
            bank = Bank(tr, g, "emmaton", model)
        bank.grouped = model != arm
        bank.bulk = []
        extra = {"active": True}
    elif arm == "confirm":
        extra = info["fallback"]
    elif arm == "front":
        from front_tide import trend

        levels = trend(case)
        extra = correct(st, info, "corridor", levels)
        extra["levels"] = levels
    elif arm in ("low3", "high3", "low10", "high10"):
        fac = {"low3": 0.97, "high3": 1.03, "low10": 0.90, "high10": 1.10}[arm]
        extra = correct(st, info, "corridor", scales=(fac, fac))
    elif arm != "pairedtrend":
        extra = correct(st, info, arm)
    low = float("inf")

    def audit(j, q, *_):
        nonlocal low
        for v in (q.c, q.cp, q.cn):
            assert np.isfinite(v).all()
            low = min(low, float(v.min()))

    rr, y, _, b = qd.run(w, src, g, i, last, obs, every=3, start=tr, tally=audit)
    data = validate(case, st, proof, rr, y, b, low)
    if bank:
        assert len(bank.bulk) == len(rr), (len(bank.bulk), len(rr))
        j = [s[0] for s in obs].index(EMM)
        bulk = y.copy()
        bulk[:, j] = bank.bulk
        np.savez_compressed(HERE / (case + "-" + arm + "bulk.npz"), y=bulk, t=clock[rr])
        extra.update(peak=bank.peak, worst=bank.worst)
    if not extra["active"] or model == "partition":
        with np.load(WEST / (case + "-bounded.npz")) as f:
            extra["difference"] = float(abs(y - f["y"]).max())
            if not extra["active"]:
                assert extra["difference"] == 0.0
    data.update(extra)
    save(case + "-" + arm + ".json", data)
    np.savez_compressed(HERE / (case + "-" + arm + ".npz"), y=y, t=clock[rr])
    print(case, arm, data["active"], data.get("difference"), data["residual"])


if __name__ == "__main__":
    for arm in sys.argv[2:]:
        run(sys.argv[1], arm)
