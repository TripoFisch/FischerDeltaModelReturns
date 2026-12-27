"""Barrier controller sandbox. Never change the production operating rule."""

from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys
import json
from unittest.mock import patch

import numpy as np
from fdmr_plugins.open_network.rules import SurgeBarrier
from paired import HERE, START, END, Snapshot, pair, save

LOCAL = timezone(timedelta(hours=1))
DURATION = {20: 380 - 25, 21: 270 - 25, 22: 238 - 25}
INLETS = {
    "Lido": ["mose-lido-treporti", "mose-lido-sannicolo"],
    "Malamocco": ["mose-malamocco"],
    "Chioggia": ["mose-chioggia"],
}


def metrics(events):
    fast = []
    outside = []
    counts = 0
    days = {}
    for gate, rows in events.items():
        assert not rows[0][1]
        for prev, current in zip(rows[1:], rows[2:]):
            t, closed = current
            if closed and t - prev[0] <= 3600:
                fast.append([gate, t, t - prev[0]])
        for t, closed in rows:
            if closed and datetime.fromtimestamp(t, LOCAL).day not in DURATION:
                outside.append([gate, t])
    errors = {k: [] for k in INLETS}
    for day, target in DURATION.items():
        start = int(datetime(2026, 12, day, tzinfo=LOCAL).timestamp())
        stop = start + 86400
        result = {}
        for inlet, gates in INLETS.items():
            group = []
            for gate in gates:
                rows = events[gate]
                starts = sum(1 for t, is_closed in rows if is_closed and start <= t < stop)
                counts += abs(starts - 1)
                minutes = (
                    sum(
                        max(0, min(stop, end) - max(start, t))
                        for (t, closed), (end, _) in zip(rows, rows[1:] + [[END, False]])
                        if closed
                    )
                    / 60
                )
                group.append(abs(target - minutes))
                result[gate] = dict(
                    closures=starts, minutes=minutes, absolute_error_minutes=abs(target - minutes)
                )
            errors[inlet].append(float(np.mean(group)))
        days[str(day)] = dict(reference_minutes=target, simulation=result)
    return dict(
        events=days,
        rapid=fast,
        outside=outside,
        count_error=counts,
        inlet_mae={k: float(np.mean(v)) for k, v in errors.items()},
        mae=float(np.mean(list(errors.values()))),
    )


def checks(before, after):
    return dict(
        fewer_repeats=len(after["rapid"]) < len(before["rapid"]),
        lower_mae=after["mae"] < before["mae"],
        count=after["count_error"] <= before["count_error"],
        no_new_events=all(x in before["outside"] for x in after["outside"]),
        by_inlet=all(v <= before["inlet_mae"][k] for k, v in after["inlet_mae"].items()),
    )


def main(archive):
    reference = json.loads((HERE / "paired.json").read_bytes())["regions"]["venice-lagoon"]
    traced = json.loads((HERE / "barriers.json").read_bytes())
    base = SurgeBarrier.settings

    def clear(rule, t, node_z, levels, gate):
        assert gate.id.startswith("mose-") and not rule.warnings
        active = any(levels[x["station"]] >= x["level"] for x in rule.cfg["close_at"])
        was_shut = rule.shut
        held = t - rule.shut_since_t if was_shut else None
        # In this experiment only, reuse the existing mechanism for holding
        # a gate shut during an active warning. Never extend past this step.
        if active and was_shut:
            with patch.object(rule, "warnings", [(t, t)]):
                params = base(rule, t, node_z, levels, gate)
        else:
            params = base(rule, t, node_z, levels, gate)
        if not was_shut and rule.shut:
            assert active
        if was_shut and not rule.shut:
            assert not active and held >= rule.min_shut_s and node_z[gate.to_node] < node_z[gate.from_node]
        return params

    with patch.object(SurgeBarrier, "settings", clear):
        altered, _ = pair("venice-lagoon", archive)
    results = {}
    for label in ("original", "routed"):
        key = label + "_gate_state_changes"
        assert reference[key] == {
            g: [[x["t"], x["closed"]] for x in events] for g, events in traced[label]["transitions"].items()
        }
        assert reference[label] == altered[label]
        before, after = metrics(reference[key]), metrics(altered[key])
        criteria = checks(before, after)
        results[label] = dict(before=before, after=after, checks=criteria)
        print(
            label,
            [(x["mae"], x["inlet_mae"], x["count_error"], len(x["rapid"])) for x in (before, after)],
            criteria,
        )
    results["engineering_check"] = altered["engineering_pass"]
    results["pilot_pass"] = altered["engineering_pass"] and all(
        all(results[label]["checks"].values()) for label in ("original", "routed")
    )
    results["sensitivity"] = {k: v for k, v in altered.items() if k not in ("original", "routed")}
    results["start"] = START
    save("reopening", results)
    print(results["pilot_pass"])


if __name__ == "__main__":
    main(Snapshot(Path(sys.argv[1])))
