"""Test layer counts on the same clock with explicit unmatched-water burdens."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from audit import save, utc
from layer_run import collapse, momentum, property_at, stacked
from march_inputs import BLOCK, FIELDS, parser, prepare, read_property
from transport_check import WINDOWS, assess, digest
from transport_steps import evolve, interval


def water(s, sigma, counts):
    """Absolute unmatched water summed before time cancellation, by owner."""
    n = len(sigma)
    owners = s.V.shape[1] // n
    L, R = s.o.left, s.o.right
    net = s.Q[:, 0] - s.Q[:, 1]
    D = np.array(
        [
            np.bincount(L, q, minlength=n * owners) - np.bincount(R, q, minlength=n * owners)
            for q in net
        ]
    )
    signed = np.zeros((n, owners))
    total = signed.copy()
    worst = 0.0
    for k, count in enumerate(counts):
        q0 = s.V[k + 1] - s.V[k] + BLOCK * D[k]
        dq = BLOCK * (D[k + 1] - D[k])
        block = 0.0
        for j in range(count):
            step = (q0 + ((j + 0.5) / count) * dq).reshape(n, -1) / count
            # A local mismatch would accumulate if vertical handling varied
            # through the interval. Test every individual step and owner.
            remainder = step - sigma[:, None] * step.sum(axis=0)
            worst = max(worst, float(np.max(abs(remainder) / s.V[0].reshape(n, -1))))
            total += abs(step)
            block = block + step
        relative = float(np.max(abs(block.ravel() - s.residual[k]) / s.V[0]))
        ensure(relative < 1e-9, "changed pressure ledger")
        signed += block
    ensure(worst < 1e-9, "changed layer shares")
    return SimpleNamespace(signed=signed.sum(0), absolute=total.sum(0), worst=worst)


def in_mask(p, totals):
    out = {}
    for key, m in p.sites.items():
        if not m.any():
            continue
        v = float(p.V[0, m].sum())
        signed = float(totals.signed[m].sum())
        gross = float(totals.absolute[m].sum())
        integrated = float(abs(p.residual[:, m]).sum())
        ensure(integrated <= gross + 1e-6 * v, "unresolved water not additive")
        out[key] = {
            "start_volume_m3": v,
            "signed_m3": signed,
            "absolute_m3": gross,
            "fraction": gross / v,
            "half_hour_fraction": integrated / v,
            "lost_to_cancellation_m3": gross - integrated,
        }
    return out


def trajectory(p, s, n, counts):
    """No target or later property is available to evolve()."""
    rows = []
    sigma = s.sigma if n > 1 else np.ones(1)
    for start, stop in WINDOWS:
        plan = interval(s, start, stop)
        plan.counts = counts[2 * start : 2 * stop]
        initial = property_at(p, n, start) if n > 1 else read_property(p, start)
        original = digest(initial)
        solved = evolve(plan, initial, "net")
        ensure(digest(initial) == original, "changed starting field")
        known = s.residual[2 * start : 2 * stop].sum(0)
        difference = float(np.max(abs(solved.other_water - known) / plan.V[0]))
        ensure(difference < 1e-9, "changed synthesized layer water")
        solved.summary["water_relative"] = difference
        solved.summary["final_sha256"] = digest(solved.final)
        result = SimpleNamespace(final=collapse(solved.final, sigma))
        profile = property_at(p, n, stop) if n > 1 else read_property(p, stop)
        target = read_property(p, stop)
        ensure(np.max(abs(collapse(profile, sigma) - target)) < 1e-10, "changed target profile")
        ensure(
            np.max(abs(collapse(initial, sigma) - read_property(p, start))) < 1e-10,
            "changed start profile",
        )
        scores = assess(p, collapse(initial, sigma), {"net": result}, target, stop)
        rows.append(
            {
                "start": utc(p.times[start]),
                "finish": utc(p.times[stop]),
                "hours": stop - start,
                "initial_sha256": original,
                "target_sha256": digest(profile),
                "mean_target_sha256": digest(target),
                "scores": scores,
                "ledger": {"net": solved.summary},
            }
        )
    return {"fields": FIELDS, "windows": rows}


def compare(rows):
    table = {}
    for key, values in rows["1"]["windows"][0]["scores"].items():
        area = {}
        for name, baseline in values.items():
            stats = {"hold": baseline["hold"]}
            for n, record in rows.items():
                stats[n] = record["windows"][0]["scores"][key][name]["net"]
            dec = {}
            for method, s in stats.items():
                bias = s["volume_bias"]
                rms = s["volume_rms"]
                ensure(abs(bias) <= rms + 1e-10, "inconsistent moments")
                dec[method] = {
                    "rms": rms,
                    "bias": bias,
                    "centred_rms": float(np.sqrt(max(0.0, rms * rms - bias * bias))),
                    "bias_fraction": (bias / rms) ** 2 if rms > 0 else None,
                }
            area[name] = dec
        table[key] = area
    return table


def report(p):
    # Keep independent clocks on the records so differences remain auditable.
    states = {1: p}
    for n in (2, 4):
        states[n] = stacked(p, momentum(p, n), True)
    counts = np.stack([s.counts for s in states.values()]).max(0)
    info = {}
    control = water(p, np.ones(1), counts)
    trials = {}
    for n, s in states.items():
        totals = water(s, s.sigma, counts) if n > 1 else control
        discrepancy = max(
            float(np.max(abs(getattr(totals, k) - getattr(control, k)) / p.V[0]))
            for k in ("signed", "absolute")
        )
        ensure(discrepancy < 1e-9, "different column mismatch")
        info[str(n)] = {
            "peak_share_relative": totals.worst,
            "column_relative": discrepancy,
            "safe_steps": s.counts.tolist(),
            "unknown_absolute_m3": float(totals.absolute.sum()),
            "unknown_signed_m3": float(totals.signed.sum()),
        }
        rows = trajectory(p, s, n, counts)
        reported = rows["windows"][0]["ledger"]["net"]["absolute_other_volume_m3"]
        ensure(
            abs(reported / totals.absolute.sum() - 1.0) < 1e-10, "different water in tracer step"
        )
        trials[str(n)] = rows
    return {
        "counts": counts.tolist(),
        "steps": int(counts.sum()),
        "controls": info,
        "water": in_mask(p, control),
        "trials": trials,
        "split": compare(trials),
    }


if __name__ == "__main__":
    opts = parser().parse_args()
    save(opts.out, report(prepare(opts)))
