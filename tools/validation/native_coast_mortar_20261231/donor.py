"""Directional transfer alternatives, including donor support and active-flow tests."""

from collections import Counter

import numpy as np
from graph import frame
from hourly import merged, populations
from operators import diagnose, divide, face_data
from project import Rejected, constrained
from receipts import parser, require, sources

from audit import save, stat


def split(F):
    return np.column_stack((np.maximum(F, 0.0), np.maximum(-F, 0.0)))


def limbs(g, f):
    return np.column_stack((f.x.q[g.pair, 0], f.z.q[:, 1]))


def counterflow(g, f, F):
    """Closest support-preserving outgoing pair with a fixed signed difference."""
    target = limbs(g, f)
    w = np.column_stack((f.x.ds[g.pair] / f.x.area[g.pair], f.z.ds / f.z.area))
    streams = split(F)
    extra = np.maximum(0.0, np.sum(w * (target - streams), axis=1) / np.sum(w, axis=1))
    extra[np.any(target == 0, axis=1)] = 0.0
    return streams + extra[:, None]


def trace(a):
    """First order face contact, H and property both linear."""
    require(np.min(a.h) > 0, "partially dry donor")
    depth = a.h.sum(1)
    weights = (a.h + depth[:, None]) / (3 * depth[:, None])
    require(
        np.all(weights >= 0) and np.max(abs(weights.sum(1) - 1.0)) <= 1e-12, "bad trace weights"
    )
    salt, temp = [np.sum(x * weights, axis=1) for x in (a.salt, a.temp)]
    for mean, ends in ((salt, a.salt), (temp, a.temp)):
        require(
            np.all((mean >= ends.min(1) - 1e-10) & (mean <= ends.max(1) + 1e-10)),
            "trace outside endpoints",
        )
    return salt, temp


def details(g, f, i, F, delta, signed, strict):
    result = diagnose(g, f, F, delta, signed)
    old = np.r_[f.speed, f.coast_speed]
    final = old + np.r_[divide(delta, f.x.area), (F - f.coast) / f.z.area]
    active = abs(old) > 0.1
    result["stopped"] = int(np.count_nonzero(active & (abs(final) < 1e-8)))
    result["turn"] = int(np.count_nonzero(active & (np.sign(old) * final < -1e-9)))
    result["stopped_outer"] = int(np.count_nonzero(active[g.open] & (abs(final[g.open]) < 1e-8)))
    result["max_gain"] = float(np.max(divide(signed, limbs(g, f))))
    result["opposing"] = int(np.count_nonzero(np.all(signed > 1e-8, axis=1)))
    if strict:
        ok = result["missing"] == 0
    else:
        x = trace(frame(g.join, i))
        z = trace(frame(g.receive, i))
        for key, b, c in zip(("salt", "temp"), x, z, strict=True):
            outgoing = signed[:, 0] * b - signed[:, 1] * c
            require(np.isfinite(outgoing).all(), "invalid scalar transfer")
            result[key + "_contact"] = float(outgoing.sum())
        ok = True
    result["trial_pass"] = bool(
        result["closure"] and result["velocity"] and not result["turn"] and ok
    )
    return result


def describe(rows):
    out = merged(rows)
    valid = [q for q in rows if "error" not in q]
    out["failures"] = dict(Counter(q["error"] for q in rows if "error" in q))
    cert = [q["cut"] for q in rows if q.get("cut")]
    out["certified"] = len(cert)
    if cert:
        out["largest_cut"] = max(cert, key=lambda c: c["shortfall"])
    if valid:
        out["status"] = dict(Counter(q["status"] for q in valid))
        for k in ("trial_pass", "stopped", "turn", "stopped_outer", "opposing"):
            out[k + "_total"] = sum(q[k] for q in valid)
        out["gain_max"] = max(q["max_gain"] for q in valid)
        if "salt_contact" in valid[0]:
            out["salt_contact_psu_m3_s"] = stat([q["salt_contact"] for q in valid])
            out["temp_contact_degC_m3_s"] = stat([q["temp_contact"] for q in valid])
    return out


def run(g, limit=None):
    data = {k: [] for k in ("outgoing", "contact", "counterflow")}
    for i in range(len(g.clock[:limit])):
        f = face_data(g, i)
        for strict in (True, False):
            modes = ("outgoing", "counterflow") if strict else ("contact",)
            try:
                F, delta, status = constrained(g, f, strict)
                for mode in modes:
                    signed = counterflow(g, f, F) if mode == "counterflow" else split(F)
                    row = details(g, f, i, F, delta, signed, strict)
                    data[mode].append(row | {"step": i, "status": status})
            except Rejected as e:
                for mode in modes:
                    data[mode].append({"step": i, "error": str(e), "cut": e.certificate})
        if i % 24 == 0:
            print(
                i, [(k, v[-1].get("error", v[-1].get("cell"))) for k, v in data.items()], flush=True
            )
    return {
        k: {mask: describe(sample) for mask, sample in populations(rows, g).items()}
        for k, rows in data.items()
    }


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {name: run(g, a.limit) for name, g in sources(a)})
