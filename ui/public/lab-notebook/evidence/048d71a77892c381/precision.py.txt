"""Numerical controls at the same prescribed stage, never tuning a gate."""

import json

from cover import codes, load_evidence
from pool import inputs, simulate


def run():
    _, bed, area, owner, z, _, _ = load_evidence()
    good, c = codes(owner, z[:, :, 4])
    _, levels, areas, gates = inputs()

    def trial(dt, tol, closed=None):
        r = simulate(
            dt,
            levels,
            areas,
            gates,
            bed,
            area,
            good[0],
            c[0] == 6,
            tol=tol,
            closed=closed,
            diagnose=True,
        )
        return {"dt": dt, "tol": tol, "closed": closed, **r}

    results = []
    for dt in [300, 150, 75]:
        for tol in [1.0e-4, 2.0e-5, 1.0e-6, 1.0e-8]:
            r = trial(dt, tol)
            results.append(r)
            if "failure" in r:
                results.extend(trial(dt, tol, g.node) for g in gates)
    return {
        "crests": [[g.node, [d.elev * 0.3048 for d in g.devices]] for g in gates],
        "runs": results,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, allow_nan=False))
