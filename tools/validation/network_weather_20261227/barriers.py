"""Trace every gate transition without changing the configured controller."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

from fdmr_plugins.open_network.rules import SurgeBarrier
from paired import HERE, START, END, WARM, JOIN, Snapshot, run_case, save


def trace(archive, trial):
    slug = "venice-lagoon"
    original = SurgeBarrier.settings
    events = {}
    calls = {}

    def observe(rule, t, node_z, levels, gate):
        old = rule.shut
        held_s = int(t - rule.shut_since_t) if old else 0
        values = original(rule, t, node_z, levels, gate)
        prev = calls.get(gate.id, START)
        assert t == prev + 180
        calls[gate.id] = int(t)
        log = events.setdefault(gate.id, [])
        if not log or old != rule.shut:
            log.append(
                dict(
                    t=int(t),
                    closed=bool(rule.shut),
                    phase="warm-up" if t <= WARM else "historical" if t <= JOIN else "extension",
                    inside_m=node_z[gate.from_node],
                    outside_m=node_z[gate.to_node],
                    closing=[
                        dict(site=x["station"], threshold_m=x["level"], input_m=levels[x["station"]])
                        for x in rule.cfg["close_at"]
                    ],
                    held_s=held_s,
                )
            )
        return values

    with patch.object(SurgeBarrier, "settings", observe):
        result = run_case(slug, archive, trial)
    prior = json.loads((HERE / "paired.json").read_bytes())["regions"][slug]
    label = "routed" if trial else "original"
    assert all(t == END for t in calls.values())
    assert result["barriers"] == prior[label + "_gate_state_changes"]
    assert result["files"] == prior[label + "_files"]
    for gate, rows in events.items():
        assert [[x["t"], x["closed"]] for x in rows] == result["barriers"][gate]
        for x in rows[1:]:
            if x["closed"]:
                assert any(r["input_m"] >= r["threshold_m"] for r in x["closing"])
            else:
                assert x["held_s"] >= 3600 and x["outside_m"] < x["inside_m"]
    fast = [
        dict(gate=gate, t=row["t"], seconds_open=row["t"] - prev["t"])
        for gate, rows in events.items()
        for prev, row in zip(rows[1:], rows[2:])
        if row["closed"] and row["t"] - prev["t"] <= 3600
    ]
    return dict(steps_per_gate=(END - START) // 180, transitions=events, reclosed_within_hour=fast)


if __name__ == "__main__":
    archive = Snapshot(Path(sys.argv[1]))
    before = trace(archive, False)
    after = trace(archive, True)
    save("barriers", dict(original=before, routed=after))
    print(
        "Closures repeated within the hour",
        len(before["reclosed_within_hour"]),
        len(after["reclosed_within_hour"]),
    )
