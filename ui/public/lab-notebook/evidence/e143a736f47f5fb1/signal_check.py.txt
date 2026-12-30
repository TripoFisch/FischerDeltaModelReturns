"""Which incoming flow changes have support from their measured history?"""

from __future__ import annotations

import sys

import numpy as np
from arrival_cases import BEYOND, HORIZON, HOUR, package, paired, routed
from compare_rules import brief, run
from duration import classify, extend
from finite_boundary import continued, delays, paths, weights
from receipts import save

METHODS = ("plateau", "meter", "agreement", "local")


def threshold(a, r):
    return np.sign(a) * np.maximum(abs(a) - r, 0.0)


def agreement(changes, mixed):
    if np.array(changes).ndim != 2:
        raise ValueError("Vote on complete routed histories")
    aligned = np.vstack(changes) * np.sign(mixed)
    excess = np.maximum(0.0, np.min(aligned, axis=0))
    return np.sign(mixed) * np.minimum(excess, abs(mixed))


def unexplained(p, b):
    z = p.y[-96:] - b.a[p.cutoff - 95 : p.cutoff + 1]
    good = np.isfinite(z[6:]) & np.isfinite(z[:-6])
    if int(good.sum()) < 24:
        return None
    return np.median(abs(z[6:][good] - z[:-6][good]))


def boundary(p):
    clocks = delays(p)
    w, info = weights(p, clocks)
    finite = continued(p, w, clocks, "transit")
    alt = extend(p, finite, classify(p, "plateau"))
    b = paths(alt, w, clocks)
    return clocks, w, info, alt, b


def selective(p):
    clocks, _, info, alt, b = boundary(p)
    x, y = paired(p, b)
    mixed = b.a[BEYOND:] - x[-1]
    meter = 0.05 * (abs(b.a[BEYOND:]) + abs(x[-1]))
    observed = unexplained(p, b)
    raw = b.a[BEYOND:] + (y[-1] - x[-1])
    out = {
        "hold": package(p, b, np.full(HORIZON, y[-1])),
        "plateau": package(p, b, raw),
    }
    zero = "one_path" in info
    if zero:
        agreed = np.zeros(HORIZON)
    else:
        alternatives = [routed(alt, c) for c in clocks]
        if not all(np.isfinite(a.a[p.cutoff]) for a in alternatives):
            zero = True
            agreed = np.zeros(HORIZON)
        else:
            agreed = agreement(
                [a.a[BEYOND:] - a.a[p.cutoff] for a in alternatives], mixed
            )
    cases = {
        "agreement": agreed,
        "meter": threshold(mixed, meter),
        "local": threshold(mixed, meter if observed is None else observed),
    }
    for key, z in cases.items():
        if np.any(abs(z) > abs(mixed) + 1.0e-10) or np.any(z * mixed < 0.0):
            raise ArithmeticError("Amplified correction")
        rate = y[-1] + z
        after = rate if p.signed else np.maximum(rate, 0.0)
        change = abs(after - out["plateau"].forecast)
        metadata = {
            "altered_Mm3": change.sum() * HOUR / 1.0e6,
            "zeroed_hours": int(np.sum((z == 0) & (abs(mixed) > 1.0e-10))),
        }
        if key == "local":
            metadata["floor_m3s"] = observed
        if key == "agreement":
            metadata["fallback"] = zero
        out[key] = package(alt, b, rate, metadata)
    return out


def extras(panel):
    result = {}
    for k in METHODS[1:]:
        terms = {}
        for s, t in panel.items():
            r = [v["methods"][k]["details"] for v in t.values() if "methods" in v]
            terms[s] = {
                "total_absolute_change_Mm3": sum(o["altered_Mm3"] for o in r),
                "suppressed_hours": sum(o["zeroed_hours"] for o in r),
            }
        result[k] = terms
    return result


if __name__ == "__main__":
    out = run(sys.argv[1], selective, METHODS)
    out["lateral_change"] = extras(out["nominal"]["daily"]["rows"])
    save(out, sys.argv[2])
    brief(out)
    for k, t in out["lateral_change"].items():
        print(
            k,
            [
                (s, round(float(t[s]["total_absolute_change_Mm3"]), 4))
                for s in ("colusa", "ripon", "vernalis")
            ],
        )
