"""Carry only release changes meeting the existing event definition."""

import json

import numpy as np
from history import H, load, release
from tides import mismatch


def evaluate():
    out = {}
    flows = load()
    for period in ("april", "november"):
        station, up = (flows[period, s] for s in ("GRL", "THA"))
        retained = release(flows, period)["leads"]
        record = out[period] = {}
        for h, ref in retained.items():
            vals = []
            pulse_times = set()
            missing = 0
            for t in sorted(up):
                start = t - 3 * H
                end = min(t, start + H * h)
                if (
                    t not in station
                    or t + h * H not in station
                    or start not in up
                    or end not in up
                ):
                    continue
                # Only transmit an event when its whole interval has been seen.
                change = 0.0
                if all(i in up for i in range(start, end + 1, H)):
                    for i in range(start + H, end + 1, H):
                        dq = up[i] - up[i - H]
                        if abs(dq) >= 10 and abs(dq) >= 0.08 * max(up[i], up[i - H]):
                            change += dq
                            pulse_times.add(i)
                else:
                    missing += 1
                vals.append([station[t + H * h], station[t], station[t] + change])
            truth, last, candidate = np.array(vals).T
            assert len(vals) == ref["n"]
            record[h] = {
                "n": len(vals),
                "incomplete": missing,
                "events": len(pulse_times),
                "active": int(np.sum(last != candidate)),
                "hold": ref["hold"]["rmse"],
                "all_changes": ref["change"]["rmse"],
                "pulse": mismatch(truth, candidate),
            }
    return out


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, allow_nan=False))
