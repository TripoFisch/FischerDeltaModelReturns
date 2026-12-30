"""Frequency-dependent mismatch, fixed diagnostic harmonics only."""

import sys
from pathlib import Path

import numpy as np
from timing import KEYS, get_input, record

HOURS = {
    "O1": 25.81934,
    "K1": 23.93447,
    "M2": 12.42060,
    "S2": 12.0,
    "M4": 12.42060 / 2.0,
    "M6": 12.42060 / 3.0,
}
SITES = ("TRN", "HOL", "OH4", "OBI", "MDM")
GROUPS = ("mean", "daily", "twice", "fast")


def matrix(t):
    hours = (t - t[0]) / 3600.0
    bases = []
    for length in HOURS.values():
        angle = 2 * np.pi * hours / length
        bases.extend((np.cos(angle), np.sin(angle)))
    return np.column_stack([np.ones(len(t)), *bases])


def coefficients(x, y):
    fit, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    assert rank == x.shape[1]
    return fit, float(np.sum((y - x @ fit) ** 2))


def split(x, err):
    previous = float(err @ err)
    report = {"total": previous}
    for label, n in zip(GROUPS, (1, 5, 9, 13), strict=True):
        _, res = coefficients(x[:, :n], err)
        report[label] = previous - res
        previous = res
    report["remaining"] = previous
    _, without = coefficients(x[:, [0, 1, 2, 3, 4, 9, 10, 11, 12]], err)
    report["unique_twice"] = without - previous
    return report


def phase(a, b, length):
    # Positive when the measured tide follows the modeled tide.
    return float(np.angle(a * np.conj(b)) * length * 60 / (2 * np.pi))


def harmonic(x, v):
    r, _ = coefficients(x, v)
    return r[1::2] - 1j * r[2::2]


def pairs(x, model, obs):
    ma = harmonic(x, model)
    mb = harmonic(x, obs)
    a = 0.05 * model.std()
    b = 0.05 * obs.std()
    return {
        key: {
            "simulated": float(abs(z)),
            "measured": float(abs(w)),
            "delay": phase(z, w, HOURS[key]),
            "weak": bool(abs(z) < a or abs(w) < b),
        }
        for key, z, w in zip(HOURS, ma, mb, strict=True)
    }


def check(m):
    ref = m["M2"]
    angle = ref["delay"] * 2 * np.pi / (60 * HOURS["M2"])
    if ref["weak"] or not 0 < angle < np.pi / 2:
        return None
    tau = float(np.tan(angle) * HOURS["M2"] * 60 / (2 * np.pi))
    result = {"tau_min": tau, "clock": {}, "storage": {}}
    for key in ("O1", "K1", "M2", "S2"):
        obs = m[key]
        if obs["weak"]:
            continue
        w = 2 * np.pi / (60 * HOURS[key])
        gain = obs["measured"] / obs["simulated"]
        for method, phase, g in (
            ("clock", ref["delay"], 1.0),
            ("storage", np.arctan(tau * w) / w, 1 / np.hypot(1.0, tau * w)),
        ):
            de = float(np.angle(np.exp(1j * w * (phase - obs["delay"]))) / w)
            ge = float(g / gain - 1.0)
            result[method][key] = {
                "gain": float(g),
                "time": float(phase),
                "gain_error": ge,
                "phase_error": de,
                "passes": abs(ge) <= 0.2 and abs(de) <= 20,
            }
    return result


def analyze(t, q, y, v=None):
    good = np.isfinite(q + y)
    if v is not None:
        good &= np.isfinite(v)
    r = {"n": int(good.sum())}
    if good.mean() < 0.75:
        return r
    x = matrix(t[good])
    a = q[good]
    b = y[good]
    r.update(squares=split(x, a - b), modes=pairs(x, a, b), condition=float(np.linalg.cond(x)))
    if v is not None:
        r.update(meter=pairs(x, a, v[good]), responses=check(r["modes"]))
    return r


def main(w, x, ref, out):
    rows = {}
    for d in KEYS:
        m, _, t, _, obs, sim, _ = get_input(d, w, x)
        custom = {
            s: analyze(t, sim[s + "q"], obs[s, 20], obs[s, 21] if s == "TRN" else None) for s in SITES
        }
        rows[d] = {"water": m["water"], "issue": m["issue"], "sites": custom}
        r = custom["TRN"]
        e = r["squares"]
        u = r["responses"]
        print(
            d,
            *[round(e[k] / e["total"], 3) for k in (*GROUPS, "remaining", "unique_twice")],
            [("*" if a["weak"] else round(a["delay"], 1)) for a in r["modes"].values()],
            round(u["tau_min"], 1),
            [k for k, z in u["storage"].items() if z["passes"]],
        )
        if d == "10-18":
            print(r["modes"], u)
    record(rows, out / "tides.json")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
