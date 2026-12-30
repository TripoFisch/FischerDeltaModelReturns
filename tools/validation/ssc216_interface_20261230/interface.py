"""Local sediment inventory at the density interface, without new water."""

import json
import math
import sys
from functools import partial
from pathlib import Path
from unittest.mock import patch

import benicia as b
import numpy as np
import replay
from fdmr_plugins.dsm2 import operated_quality as oq
from return_flow import Accounting, geometry
from vertical import paired

MODES = (
    "plain",
    "transit",
    "stirring",
    "settling",
    "attached",
    "thermal",
    "saline",
    "combined",
)
G = 9.81


def density(archive, issue):
    jumps = {}
    support = {}
    for name, sensor, scale in (
        ("thermal", "water_temperature", -0.0002),
        ("saline", "specific_conductance", 0.00075 / 1500),
    ):
        t, y, _, flags = paired(archive, issue - 7 * b.DAY, issue, sensor)
        row = support[name] = b.support(t, issue) | flags
        value = None
        if row["eligible"]:
            recent = y[t > issue - b.WINDOW]
            value = float(np.mean(recent[:, 1] - recent[:, 0]))
        row["jump"] = value
        jumps[name] = 0.0 if value is None else scale * value
    jumps["combined"] = sum(jumps.values())
    return jumps, support


def compete(stock, feed, dt, mobile, sink):
    """Analytic exits with uniform input, including stable small-rate limits."""
    if min(stock, feed, dt, mobile, sink) < 0 or not math.isfinite(
        stock + feed + dt + mobile + sink
    ):
        raise ValueError("Invalid mass or rate")
    k = mobile + sink
    x = dt * k
    if not x:
        return stock + feed, 0.0, 0.0
    gain = -math.expm1(-x)
    fraction = x * (0.5 - x / 6 + x * x / 24) if x < 1e-5 else 1 - gain / x
    exits = stock * gain + feed * fraction
    return (
        stock * math.exp(-x) + feed * (gain / x),
        exits * mobile / k,
        exits * sink / k,
    )


class Contact:
    def __init__(self, mode, jump):
        if mode not in MODES:
            raise ValueError(mode)
        self.mode = mode
        self.jump = jump
        self.turbulent = 0.0
        self.cumulative = {
            "feed": 0.0,
            "release": 0.0,
            "ebb_release": 0.0,
            "deposited": 0.0,
            "eroded": 0.0,
            "held": 0.0,
            "grains": 0.0,
            "abs_error": 0.0,
        }

    def step(self, q, v, area, length, dt, tau, coefficient, feed):
        c = self.cumulative
        if min(v, area, length, tau, dt) <= 0 or feed < 0:
            raise ValueError("Dry section or invalid load")
        depth = v / area
        friction = math.sqrt(G) * abs(q) * length / (50 * v)
        self.turbulent += (friction - self.turbulent) * -math.expm1(
            -dt * max(friction, self.turbulent) / depth
        )
        mix = 8 * self.turbulent / (15 * depth)
        if self.jump > 0:
            frequency = math.sqrt(G * self.jump / (0.5 * depth))
            mix *= min(1.0, self.turbulent / (frequency * 0.1 * depth))
        if self.mode == "transit":
            mix = 0.0
        drift = 0.0 if self.mode == "attached" else abs(q) / v
        fall = 0.0 if self.mode in ("transit", "stirring") else 0.00025 / (0.5 * depth)
        capacity = dt * area * coefficient * max(1000 * friction**2 / tau - 1.0, 0.0)
        erode = min(capacity, c["grains"])
        before = c["held"] + c["grains"]
        held, released, deposit = compete(
            c["held"] + erode, feed, dt, drift + mix, fall
        )
        c["held"] = held
        c["grains"] = c["grains"] - erode + deposit
        c["deposited"] += deposit
        c["eroded"] += erode
        c["feed"] += feed
        c["release"] += released
        c["ebb_release"] += released if q < 0 else 0.0
        c["abs_error"] += abs(before + feed - c["grains"] - held - released)
        if (
            min(c.values()) < 0
            or c["abs_error"] > 1e-10 * max(c["feed"], 1.0)
            or not math.isfinite(sum(c.values()))
        ):
            raise ValueError("Interface budget")
        return released


class Exchange(Accounting):
    def __init__(self, mode, g, base, clock, issue):
        super().__init__(mode, g, base, clock, issue)
        (node,) = g.net.boundary_nodes
        (k,) = np.flatnonzero((g.net.up == node) | (g.net.down == node))
        self.k = k
        self.first = g.net.up[k] == node
        self.shares = []

    @property
    def transferred(self):
        return self.base.transferred + 1000 * self.store.cumulative["release"]

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] > self.issue and self.mode != "plain":
            k = self.k
            first = int(tr.net.first[k])
            stop = first + int(tr.net.n[k])
            cell = first if self.first else stop - 1
            q = float(flow[k, 0] if self.first else -flow[k, 1])
            if q != self.flow[record] or tr.v[cell] <= 0:
                raise ValueError("Ambiguous boundary flow or dry cell")
            v = float(tr.v[first:stop].sum())
            amount = self.store.step(
                q,
                v,
                float(geo.surface[record, k]),
                float(tr.net.length[k]),
                dt,
                self.base.tau,
                self.base.coefficient,
                self.feed[record],
            )
            tr.c[cell] += 1000.0 * amount / tr.v[cell]
        super().step(record, tr, geo, flow, dt)
        if hasattr(self, "totals") and len(self.shares) < len(self.totals):
            self.shares.append(self.store.cumulative.copy())


def balance(a, z, x, y):
    initial = a["suspended"] + a["bed"] + x["held"] + x["grains"]
    final = z["suspended"] + z["bed"] + y["held"] + y["grains"]
    income = z["gross_in"] - a["gross_in"] + y["feed"] - x["feed"]
    expense = z["gross_out"] - a["gross_out"]
    sea = z["model_sea_export"] - a["model_sea_export"]
    discrepancy = initial + income - expense - final
    relative = abs(discrepancy) / max(1.0, initial + income)
    if (
        min(initial, final, income, expense, sea, expense - sea) < -1e-6
        or not math.isfinite(relative)
        or relative > 1e-7
    ):
        raise ValueError(f"Whole budget error {relative}")
    return {
        "initial_kg": initial,
        "final_kg": final,
        "in_kg": income,
        "out_kg": expense,
        "sea_kg": sea,
        "residual_kg": discrepancy,
        "relative": relative,
    }


def run(folder, archive, out, date):
    if replay.digest(archive) != b.prior.ARCHIVE:
        raise ValueError("Unknown archive")
    inputs = b.load(folder, date)
    issue, clock, flow, base = inputs
    t, y, _ = b.pairs(archive, issue - 7 * b.DAY, issue)
    preds, clips = b.forecast(inputs, t, y)
    if clips["wake"] or not b.support(t, issue)["eligible"]:
        raise ValueError("Invalid forecast")
    jumps, coverage = density(archive, issue)
    geo = geometry(folder, date, issue)
    ledger = {}
    carry = oq.carry
    means = preds["wake"].mean(axis=1)
    extra = np.maximum(preds["wake"][:, 1] - preds["wake"][:, 0], 0.0) / 2
    active = clock > issue
    positive = flow[active] > 0

    def replacement(field, g, w, times, sections, inputs, *, first=0, checks=()):
        source, _, trial = inputs
        (node,) = source.boundary
        field_in = source.boundary[node]
        np.testing.assert_array_equal(field_in, base)
        trial.store = Contact(trial.mode, jumps.get(trial.mode, 0.0))
        trial.flow = flow
        trial.feed = np.zeros_like(clock, dtype=float)
        delta = extra * positive if trial.mode != "plain" else np.zeros_like(means)
        field_in[active] = means - delta
        trial.feed[active] = delta * flow[active] * g.dt / 1000
        layer, book = carry(
            field, g, w, times, sections, inputs, first=first, checks=checks
        )
        values = trial.totals
        stocks = trial.shares
        full = balance(values[0], values[-1], stocks[0], stocks[-1])
        intervals = [
            balance(a, z, x, y)
            for a, z, x, y in zip(
                values[:-1], values[1:], stocks[:-1], stocks[1:], strict=True
            )
        ]
        if ledger:
            np.testing.assert_allclose(
                ledger["plain"]["combined"]["in_kg"],
                full["in_kg"],
                rtol=1e-10,
                atol=1e-6,
            )
        ledger[trial.mode] = {
            "stock_kg": stocks,
            "network_checkpoints_kg": values,
            "combined": full,
            "interval_balances": intervals,
        }
        return layer, book

    tracker = partial(oq.qd.Transport, track_boundary_export=True)
    with (
        patch.multiple(replay, Intervention=Exchange, MODES=MODES),
        patch.object(oq, "carry", replacement),
        patch.object(oq.qd, "Transport", tracker),
    ):
        replay.replay(folder, out, date, MODES)
    results = {
        "section": {k: geo[k] for k in ("channel", "node", "length_m", "mean_area_m2")},
        "gradients": jumps,
        "support": coverage,
        "trials": ledger,
    }
    (out / f"{date}-interface.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
