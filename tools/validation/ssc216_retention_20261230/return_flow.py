"""Offline link to the pinned regional river and estuary transport run."""

import json
import pickle
import sys
from functools import partial
from pathlib import Path
from unittest.mock import patch

import benicia as b
import numpy as np
import replay
from excess import MODES, STEP, route
from fdmr_plugins.dsm2 import operated_quality as oq


def geometry(folder, date, issue):
    path = (folder if date == "11-19" else folder / date) / "network.pickle"
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"][date]
    if replay.digest(path) != ref["water_sha256"]:
        raise ValueError("Hydraulic receipt mismatch")
    with path.open("rb") as f:
        g, w, _, _ = pickle.load(f)
    (node,) = g.net.boundary_nodes
    clock = oq.clock_of(g, w)
    js = np.flatnonzero((g.net.up == node) | (g.net.down == node))
    if len(js) != 1:
        raise ValueError("This test requires one unambiguous mouth")
    j = int(js[0])
    length = float(g.net.length[j])
    i = (clock > issue - b.WINDOW) & (clock <= issue)
    if i.sum() != b.WINDOW // STEP or length <= 0:
        raise ValueError("Incomplete pre-issue section")
    area = w.volume[i, j].astype(float) / length
    if np.any(area <= 0):
        raise ValueError("Dry mouth")
    return {
        "channel": int(g.channel_ids[j]),
        "node": int(g.node_ids[node]),
        "mean_area_m2": area.mean(),
        "length_m": length,
        "approx_offset_m": 4000.0,
        "volume_m3": area.mean() * 4000 / 2,
    }


class Accounting(replay.Intervention):
    def step(self, record, tr, geo, flow, dt):
        super().step(record, tr, geo, flow, dt)
        lag = self.clock[record] - self.issue
        if lag < 0:
            return
        if lag == 0:
            self.totals = []
        if lag % (7 * 86400 // 2) == 0 or record == len(self.clock) - 1:
            self.totals.append(
                {
                    "suspended": tr.mass() / 1000.0,
                    "bed": float(self.base.bed.sum()),
                    "gross_in": tr.inn / 1000.0,
                    "gross_out": tr.out / 1000.0,
                    "model_sea_export": float(tr.boundary_export.sum()) / 1000.0,
                }
            )


def combined(first, last, storage):
    """Account exterior, ordinary network, bed and near-bed inventory together."""
    incoming = last["gross_in"] - first["gross_in"]
    outgoing = last["gross_out"] - first["gross_out"]
    sea = last["model_sea_export"] - first["model_sea_export"]
    other = incoming - storage["delivered_kg"]
    total_in = other + storage["gross_sea_in_kg"]
    total_out = outgoing + storage["returned_kg"]
    m0 = first["suspended"] + first["bed"] + storage["initial_kg"]
    m1 = last["suspended"] + last["bed"] + storage["final_kg"]
    residual = m0 + total_in - total_out - m1
    ratio = abs(residual) / max(1.0, m0 + total_in)
    if (
        min(other, outgoing - sea, sea, m1) < -1e-6
        or not np.isfinite(ratio)
        or ratio > 1e-7
    ):
        raise ValueError(f"Invalid combined closure {ratio}")
    return {
        "initial_kg": m0,
        "final_kg": m1,
        "in_kg": total_in,
        "out_kg": total_out,
        "model_sea_export_kg": sea,
        "combined_sea_export_kg": sea + storage["returned_kg"],
        "other_in_kg": other,
        "other_out_kg": outgoing - sea,
        "residual_kg": residual,
        "relative": ratio,
    }


def run(folder, archive, out, date):
    if replay.digest(archive) != b.prior.ARCHIVE:
        raise ValueError("Unexpected archive")
    inputs = b.load(folder, date)
    issue, clock, flow, base = inputs
    t, y, _ = b.pairs(archive, issue - 7 * b.DAY, issue)
    preds, clips = b.forecast(inputs, t, y)
    if clips["wake"]:
        raise ValueError("Negative source estimate")
    geo = geometry(folder, date, issue)
    initial = np.mean(
        np.maximum(0.0, y[t > issue - b.WINDOW, 1] - y[t > issue - b.WINDOW, 0])
    )
    carry = oq.carry
    ledger = {}

    def replacement(field, g, w, times, sections, inputs, *, first=0, checks=()):
        source, _, trial = inputs
        (node,) = source.boundary
        field_in = source.boundary[node]
        np.testing.assert_array_equal(field_in, base)
        active = clock > issue
        series, stock = route(
            trial.mode, geo["volume_m3"], initial, flow[active], preds["wake"]
        )
        field_in[active] = series
        layer, book = carry(
            field, g, w, times, sections, inputs, first=first, checks=checks
        )
        values = trial.totals
        full = combined(values[0], values[-1], stock["full"])
        intervals = [
            combined(a, c, entry)
            for a, c, entry in zip(
                values[:-1], values[1:], stock["periods"], strict=True
            )
        ]
        if ledger:
            np.testing.assert_allclose(
                ledger["through"]["combined"]["in_kg"],
                full["in_kg"],
                rtol=1e-10,
                atol=1e-6,
            )
        ledger[trial.mode] = {
            "store": stock,
            "network_checkpoints_kg": values,
            "combined": full,
            "interval_balances": intervals,
        }
        return layer, book

    tracker = partial(oq.qd.Transport, track_boundary_export=True)
    with (
        patch.multiple(replay, Intervention=Accounting, MODES=tuple(MODES)),
        patch.object(oq, "carry", replacement),
        patch.object(oq.qd, "Transport", tracker),
    ):
        replay.replay(folder, out, date, tuple(MODES))
    results = {"section": geo, "trials": ledger}
    (out / f"{date}-edge.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
