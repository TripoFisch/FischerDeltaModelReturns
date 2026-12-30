"""No-bank control and three explicit storage alternatives."""

from __future__ import annotations

import sys

import numpy as np
from arrival_cases import HOUR, Delivery
from compare_rules import brief, run
from ledger_cases import transit
from receipts import save
from signal_check import boundary, selective

MODES = ("reservoir", "spill", "valve")
METHODS = ("plateau", *MODES)
FACTOR = HOUR / 1.0e6


def residence(p, w, clocks):
    rate = []
    mean = []
    for site, q in p.u.items():
        d = [m[site] for m in clocks]
        a = sum(
            v * transit(q, t)[0][p.cutoff] for v, t in zip(w, d, strict=True) if v > 0.0
        )
        if not np.isfinite(a):
            raise ValueError("Unknown bank anchor")
        rate.append(max(0.0, a))
        mean.append(w @ d)
    return float(max(1.0, np.average(mean, weights=rate if sum(rate) > 0 else None)))


def side(q, goal, anchor, tau, mode):
    if mode not in MODES or tau < 1:
        raise ValueError("Invalid storage")
    frac = -np.expm1(-1 / tau)
    equilibrium = mode == "reservoir"
    start = 0.2 * max(0.0, anchor) / frac if equilibrium else 0.0
    cap = None if equilibrium else 0.10 * max(0.0, anchor) * tau
    storage = np.empty(len(q) + 1)
    take = np.empty_like(q, dtype=float)
    give = np.empty_like(q, dtype=float)
    storage[0] = start
    for i, (flow, need) in enumerate(zip(q, goal, strict=True)):
        released = frac * storage[i]
        inventory = storage[i] - released
        if equilibrium:
            captured = 0.2 * max(0.0, flow)
        elif mode == "spill":
            captured = min(max(0.0, cap - inventory), max(0.0, flow - max(0.0, anchor)))
        else:
            # Released parcels pass downstream. Only new surplus can enter.
            difference = flow - need
            if difference > 0:
                captured = min(max(0.0, cap - inventory), difference, max(0.0, flow))
            else:
                lent = min(max(0.0, -difference - released), inventory)
                released += lent
                inventory -= lent
                captured = 0.0
        take[i] = captured
        give[i] = released
        storage[i + 1] = inventory + captured
    result = q + give - take
    if np.any(storage < 0) or (cap is not None and np.max(storage) > cap + 1.0e-9):
        raise ValueError("Overdraft or overflow")
    if np.any(result < np.minimum(0.0, q) - 1.0e-10):
        raise ValueError("Extra reverse flow")
    error = np.abs(result + np.diff(storage) - q)
    relative = error.sum() / max(1.0, abs(q).sum())
    if relative > 1.0e-9:
        raise ArithmeticError("Unaccounted water")
    budget = {
        "residence_h": tau,
        "start": start * FACTOR,
        "end": storage[-1] * FACTOR,
        "capacity": cap * FACTOR if cap is not None else None,
        "maximum": np.max(storage) * FACTOR,
        "captured": take.sum() * FACTOR,
        "released": give.sum() * FACTOR,
        "peak_rate_error": np.max(error),
        "relative": relative,
    }
    return result, budget


def stored(p):
    candidates = selective(p)
    original = candidates["plateau"]
    clocks, w, _, _, _ = boundary(p)
    tau = residence(p, w, clocks)
    out = {"hold": candidates["hold"], "plateau": original}
    for mode in MODES:
        prediction, record = side(
            original.forecast, candidates["local"].forecast, p.y[-1], tau, mode
        )
        original_budget = original.balance
        summary = dict(original_budget)
        d = record["end"] - record["start"]
        summary.update(
            delivered=FACTOR * prediction.sum(),
            storage_change=original_budget["storage_change"] + d,
            details=record,
        )
        terms = [
            summary["input"],
            summary["gain"],
            -summary["loss"],
            -summary["delivered"],
            -summary["storage_change"],
        ]
        closure = abs(sum(terms)) / max(1.0, sum(abs(v) for v in terms))
        summary["error"] = max(closure, summary["error"], record["relative"])
        if summary["error"] > 1.0e-9:
            raise ArithmeticError("Full ledger mismatch")
        out[mode] = Delivery(prediction, summary)
    return out


def balances(rows):
    answer = {}
    for k, v in rows.items():
        answer[k] = {}
        for mode in MODES:
            col = [
                row["methods"][mode]["details"]
                for row in v.values()
                if "methods" in row
            ]
            answer[k][mode] = {
                m: max(entry[m] for entry in col)
                for m in ("start", "maximum", "end", "peak_rate_error")
            }
            answer[k][mode].update(
                {m: sum(entry[m] for entry in col) for m in ("captured", "released")}
            )
    return answer


if __name__ == "__main__":
    z = run(sys.argv[1], stored, METHODS)
    z["bank_Mm3"] = balances(z["nominal"]["daily"]["rows"])
    save(z, sys.argv[2])
    brief(z)
    for k in ("colusa", "ripon", "vernalis"):
        print(
            k,
            [
                [round(float(v), 4) for v in a.values()]
                for a in z["bank_Mm3"][k].values()
            ],
        )
