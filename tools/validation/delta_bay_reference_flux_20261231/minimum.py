"""A lower bound on flow acceleration when the tide reverses across a one-edge passage."""

import argparse
from pathlib import Path

import numpy as np
from boundaries import lower
from bridges import inventory
from graph import WetGraph
from inlet import install
from native import require, utc

from audit import save


def active(g):
    detail = install(g)
    require(detail["failed"] == 0 and not detail["tapers"], "unavailable inlet profile")
    _, cuts = inventory(g)
    inlet, bound, _, free, _ = lower(g, cuts)
    peak = np.maximum(inlet, free)
    evidence = []
    special = [{} for _ in inlet]
    for k, c in cuts.items():
        q = c.water.net
        proposal = q + c.forcing
        mixed = (q * proposal < 0) & ~c.sign
        ar = c.water
        for i in np.flatnonzero(c.sign | mixed):
            gain = proposal[i] / q[i]
            magnitude = float(abs(ar.n[i] * (gain - 1.0)).max())
            okay = bool(c.phase[i] and (magnitude <= peak[i] + 1.0e-10))
            if okay:
                c.sign[i] = True
                special[i][k] = float(c.forcing[i])
            if mixed[i]:
                area = ar.area[i]
                shift = c.forcing[i] / area
                evidence.append(
                    {
                        "edge": k,
                        "at": int(i),
                        "utc": utc(g.case.clock[i]),
                        "original_q_m3_s": float(q[i]),
                        "final_q_m3_s": float(proposal[i]),
                        "original_normal_m_s": ar.n[i].tolist(),
                        "phase": bool(c.phase[i]),
                        "uniform_shift_m_s": float(shift),
                        "reverse_max_edit_m_s": magnitude,
                        "shift_envelope": float(peak[i]),
                        "reverse_eligible": okay,
                    }
                )
    _, newbound, links, _, _ = lower(g, cuts)
    return (
        special,
        np.maximum(inlet, newbound),
        {
            "input_bounds": detail,
            "mixed": evidence,
            "phase_eligible": sum(x["reverse_eligible"] for x in evidence),
            "additional_limits": int((newbound > inlet + 1.0e-8).sum()),
            "max_bound_before_m_s": float(bound.max()),
            "max_bound_after_m_s": float(newbound.max()),
            "max_unrestricted_m_s": float(free.max()),
            "physical_over_inlet": int((free > inlet + 1.0e-9).sum()),
            "worst_link": int(links[np.argmax(newbound)]),
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    a = parser.parse_args()
    save(a.output, active(WetGraph(a.source))[2])
