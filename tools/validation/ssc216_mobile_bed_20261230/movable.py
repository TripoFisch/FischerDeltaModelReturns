"""Test directional movement of freshly settled fines between finite volumes."""

import json
import pickle
import sys
from pathlib import Path
from unittest.mock import patch

import memory
import numpy as np
import replay
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_runner import delta

MODES = ("both", "zero", "rest", "closed", "cross", "pulse", "cross2", "pulse2")
RELEASE = replay.release


class Paths:
    def __init__(self, net, home):
        self.net = net
        self.home = home
        ch = net.channel_of
        self.ch = ch
        self.idx = np.arange(net.cells)
        self.start = np.asarray(net.first)
        self.end = self.start + net.n - 1
        self.edge_nodes = np.r_[net.up, net.down].astype(int)
        self.edge_cells = np.r_[self.start, self.end].astype(int)
        self.fraction = (self.idx - self.start[ch]) / net.n[ch]
        self.local = ch == home
        self.link_total = 0.0
        self.moved = 0.0
        self.imported = 0.0
        self.exported = 0.0
        self.worst = 0.0

    def move(self, mass, speed, dt, flow, connect, sweeps):
        ch = self.ch
        up = flow[ch, 0]
        du = flow[ch, 1] - up
        left = up + self.fraction * du
        right = left + du / self.net.n[ch]
        # Use the supplied end flux exactly on boundaries, including slack.
        right[self.end] = flow[:, 1]
        forward = (left + right) > 0
        active = np.where(forward, right > 0, (left + right < 0) & (left < 0))
        outside = np.where(
            forward, self.idx == self.end[ch], self.idx == self.start[ch]
        )
        target = self.idx + np.where(forward, 1, -1)
        target[outside] = self.idx[outside]
        eff = -np.expm1(-speed * dt / (sweeps * self.net.dx))
        eff[~active] = 0.0
        if connect:
            # Only outward water flux from this same node can receive material.
            # Promote archive floats before normalizing receiver shares.
            flow = np.asarray(flow, dtype=np.float64)
            recipients = np.maximum(np.r_[flow[:, 0], -flow[:, 1]], 0.0)
            nodes = self.edge_nodes
            amounts = np.bincount(nodes, weights=recipients, minlength=self.net.nodes)
            share = np.divide(
                recipients,
                amounts[nodes],
                out=np.zeros_like(recipients),
                where=amounts[nodes] > 0,
            )
            ports = np.where(
                forward, np.asarray(self.net.down)[ch], np.asarray(self.net.up)[ch]
            )
            eff[outside & (amounts[ports] == 0)] = 0.0
        else:
            eff[outside] = 0.0
        before = mass.sum()
        for _ in range(sweeps):
            take = mass * eff
            mass = mass - take
            moved = take.sum()
            self.moved += moved
            if connect:
                send = np.where(outside, take, 0.0)
                gather = np.bincount(ports, weights=send, minlength=self.net.nodes)
                receive = np.bincount(
                    self.edge_cells,
                    weights=share * gather[nodes],
                    minlength=self.net.cells,
                )
                self.link_total += send.sum()
                self.exported += send[self.local].sum()
                self.imported += receive[self.local].sum()
                np.testing.assert_allclose(
                    send.sum(), receive.sum(), atol=1e-8, rtol=1e-11
                )
                take[outside] = 0.0
                mass += receive
            mass += np.bincount(target, weights=take, minlength=self.net.cells)
        error = abs(mass.sum() - before) / max(1.0, before)
        self.worst = max(error, self.worst)
        if np.any(mass < 0) or error > 1e-12:
            raise ValueError("Movement budget")
        return mass


class Mobile(replay.Intervention):
    def __init__(self, mode, g, base, clock, issue):
        super().__init__(mode, g, base, clock, issue)
        self.paths = Paths(g.net, g.channel_ids.index(90))
        self.local = self.paths.local
        self.mobile = np.zeros(g.net.cells)
        self.pending = 0.0
        self.returned = 0.0

    def release(self, mode, stock, shear, limit, tau, depth, dt, local, patch=None):
        active = stock - self.mobile
        if np.any(active < -2e-10 * np.maximum(1.0, stock)):
            raise ValueError("Mobile layer exceeds available bed")
        x, _ = RELEASE(
            "both", np.maximum(0.0, active), shear, limit, tau, depth, dt, local
        )
        if mode != "zero":
            self.mobile += self.trapped
            self.pending += self.trapped.sum()
        return x, None

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] <= self.issue or self.mode == "both":
            return super().step(record, tr, geo, flow, dt)
        g = tr.net
        ch = g.channel_of
        top = geo.surface[record, ch] / g.n[ch]
        alpha = -np.expm1(
            np.divide(
                -self.base.ws * dt * top, tr.v, out=np.zeros_like(top), where=tr.v > 0
            )
        )
        q = memory.signed_q(tr, flow)
        self.trapped = 0.5 * tr.c * tr.v / 1000 * alpha * (q != 0)
        if self.mode not in ("rest", "zero"):
            shear = memory.initial(tr, geo, record, q)
            if self.mode.startswith("pulse"):
                shear = np.maximum(shear - self.base.tau, 0.0)
            speed = np.sqrt(shear / 1000.0)
            moved = self.paths.move(
                self.mobile,
                speed,
                dt,
                flow,
                self.mode != "closed",
                2 if self.mode.endswith("2") else 1,
            )
            self.base.bed -= self.mobile
            if np.any(self.base.bed < -2e-10 * np.maximum(self.mobile, 1.0)):
                raise ValueError("Mobile transfer overdraft")
            np.maximum(self.base.bed, 0.0, out=self.base.bed)
            self.base.bed += moved
            self.mobile = moved
        loss = self.mobile * alpha
        self.mobile -= loss
        self.returned += loss.sum()
        return super().step(record, tr, geo, flow, dt)


def ledger(trial):
    p = trial.paths
    trace = trial.trace[trial.clock > trial.issue]
    eroded = trace[:, 0].sum()
    deposited = trace[:, 1].sum()
    net = p.imported - p.exported
    residual = trace[-1, 2] - trial.initial["local_kg"] - deposited + eroded - net
    mobile = trial.mobile.sum()
    if (
        abs(residual) > 1e-5
        or p.worst > 1e-12
        or abs(trial.pending - trial.returned - mobile) > 1e-8 * max(trial.pending, 1.0)
    ):
        raise ValueError("Storage closure failed")
    return {
        "erosion_kg": eroded,
        "deposition_kg": deposited,
        "error_kg": residual,
        "terminal_kg": trace[-1, 2],
        "mobile_in_kg": p.imported,
        "mobile_out_kg": p.exported,
        "network": {
            "captured_kg": trial.pending,
            "returned_kg": trial.returned,
            "mobile_end_kg": mobile,
            "moved_between_reaches_kg": p.link_total,
            "gross_motion_kg": p.moved,
            "worst_relative_motion_error": p.worst,
        },
    }


def run(water, out, d):
    if d not in replay.DATES:
        raise ValueError("Unregistered date")
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]
    folder = water if d == "11-19" else water / d
    file = folder / "network.pickle"
    forcing = folder / "wired" / oq.INPUT
    if (
        replay.digest(file) != ref["water_sha256"]
        or replay.digest(forcing) != ref["input_sha256"]
    ):
        raise ValueError("Wrong input vintage")
    with file.open("rb") as f:
        g, w, ch, z = pickle.load(f)
    settings = delta.load(replay.ROOT / "regions/sf-bay-delta")
    data = json.loads(forcing.read_bytes())
    clock = oq.clock_of(g, w)
    issue = ref["issue"]
    assert (
        data["issue"] == issue
        and clock[-1] == ref["last"]
        and np.all(np.diff(clock) == 300)
    )
    times = clock[(clock % 900 == 0) | (clock == clock[0])]
    checks = settings["sediment_checks"]
    assert not {s["site"] for s in checks} & {
        s["site"] for s in settings["sediment"]["water"]
    }
    slots = [g.channel_ids.index(s["channel"]) for s in checks]
    geo = oq.surface_exchange.sections(ch, z, w)
    for mode in MODES:
        supply, initial, bed = oq.forcing(data, settings, "ssc", g, clock)
        trial = Mobile(mode, g, bed, clock, issue)
        method = RELEASE if mode == "both" else trial.release
        with patch.object(replay, "release", method):
            layer, budget = oq.carry(
                "ssc",
                g,
                w,
                times,
                geo,
                (supply, initial, trial),
                first=1,
                checks=checks,
            )
        sha = replay.signature(layer.channels)
        if mode in ("both", "zero") and sha != ref["sediment"]["channel_sha256"]:
            raise ValueError("Baseline changed")
        row = {
            "mode": mode,
            "date": d,
            "source": ref["input_sha256"],
            "water": ref["water_sha256"],
            "issue": trial.initial,
            "channel_hash": sha,
            "closure": budget,
            "local": ledger(trial),
        }
        (out / f"{d}-{mode}.json").write_text(
            json.dumps(row, allow_nan=False, indent=2) + "\n"
        )
        np.savez(
            out / f"{d}-{mode}.npz",
            times=times[times > issue],
            sites=[s["site"] for s in checks],
            ssc=layer.channels[times > issue][:, slots],
        )
        print(d, mode, budget["relative_error"], row["local"]["error_kg"], flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
