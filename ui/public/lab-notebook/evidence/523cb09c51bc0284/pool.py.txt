"""Separate direct bed activity on four channels and test a no-return storage bound."""

import json
import sys
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
import replay
from paths import SITES, Trial, run


def settled(concentration, volume, area, speed, dt):
    if min(volume, area, speed, dt) <= 0 or concentration < 0:
        raise ValueError("Invalid pool state")
    return concentration * volume * -np.expm1(-speed * dt * area / volume) / 1000.0


class Pool(Trial):
    def __init__(self, mask, g, base, clock, issue, area):
        super().__init__(mask, g, base, clock, issue)
        self.area = area
        self.pool = g.pool_names.index("franks_tract")
        self.work = np.zeros((len(clock), len(SITES), 6))
        self.release = np.zeros(len(clock))
        self.retained = 0.0

    @property
    def transferred(self):
        return self.base.transferred - self.retained * 1000

    def budget(self):
        return {
            **self.base.budget(),
            "pool_retained_kg": self.retained,
            "pool_area_m2": self.area,
        }

    def step(self, record, tr, geo, flow, dt):
        b = self.base
        if self.clock[record] <= self.issue:
            super().step(record, tr, geo, flow, dt)
            return
        old = b.bed.copy()
        earlier = replay.release

        def watch(mode, stock, shear, limit, tau, depth, dt, local, patches):
            amount, patch1 = earlier(
                mode, stock, shear, limit, tau, depth, dt, local, patches
            )
            for k, mask in enumerate(self.columns):
                active = shear[mask] > tau
                tired = active & (amount[mask] >= stock[mask])
                self.work[record, k, :5] = [
                    active.mean(),
                    tired.mean(),
                    shear[mask].max(),
                    amount[mask].sum(),
                    shear[mask].mean(),
                ]
            return amount, patch1

        with patch.object(replay, "release", watch):
            super().step(record, tr, geo, flow, dt)
        for k, ix in enumerate(self.columns):
            self.work[record, k, 5] = (b.bed[ix] - old[ix]).sum() + self.work[
                record, k, 3
            ]
        if self.area:
            p = self.pool
            kg = settled(tr.cp[p], tr.vp[p], self.area, b.ws, dt)
            tr.cp[p] -= 1000.0 * kg / tr.vp[p]
            self.release[record] = kg
            self.retained += kg
            assert tr.cp[p] >= 0


def execute(w, out, date, archive, kind):
    from terrain import LINES

    assert kind in ("trap", "audit", "joint")
    if replay.digest(archive) != LINES:
        raise ValueError("Unexpected pool geometry")
    with ZipFile(archive) as bundle:
        info = json.loads(bundle.read("geometry.json"))
    (pool,) = [p for p in info["pools"] if p["id"] == "franks_tract"]
    area = pool["area_m2"] if kind != "audit" else 0.0
    tests = []

    def trial(*args):
        obj = Pool(*args, area)
        tests.append(obj)
        return obj

    dest = out / kind
    dest.mkdir(exist_ok=True)
    run(w, dest, date, [5 if kind == "joint" else 7], factory=trial, unaltered=False)
    (obj,) = tests
    idx = obj.clock > obj.issue
    if kind == "audit":
        for ext in ("npz", "json"):
            x = dest / (date + "-7." + ext)
            y = out / x.name
            if ext == "npz":
                with np.load(x) as a, np.load(y) as b:
                    for k in b.files:
                        np.testing.assert_array_equal(a[k], b[k])
            else:
                meta = json.loads(x.read_bytes())
                old = json.loads(y.read_bytes())
                for k, v in old["closure"].items():
                    assert meta["closure"][k] == v
                assert meta["channel_hash"] == old["channel_hash"]
    np.savez(
        dest / (date + "-exchange.npz"),
        kg=obj.release[idx],
        observed=obj.work[idx],
        tau=obj.base.tau,
        speed=obj.base.ws,
    )


if __name__ == "__main__":
    execute(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        sys.argv[3],
        Path(sys.argv[4]),
        sys.argv[5],
    )
