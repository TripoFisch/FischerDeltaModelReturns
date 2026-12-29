"""Section sensitivity under common slope. No independent observed dispersion."""

import sys

import fdmr_py
import numpy as np

from sv_fold import panels, ready
from sv_sources import read, save

SLOPE = 0.0002


def components(q, a, w):
    u = q / a
    h = a / w
    us = np.array(fdmr_py.shear_velocities(h.tolist(), SLOPE))
    k = np.array(fdmr_py.fischer_ks(u.tolist(), w.tolist(), h.tolist(), us.tolist()))
    eps = fdmr_py.ELDER_LATERAL * h * us
    np.testing.assert_allclose(k, 0.011 * u * u * w * w / (h * us), rtol=1.0e-10)
    np.testing.assert_allclose(eps, 0.23 * h * np.sqrt(9.81 * h * SLOPE), rtol=1.0e-10)
    return np.column_stack([1000 / u, k, eps])


def evaluate(groups, names):
    ans = {}
    for code in names:
        panels = []
        for group in groups:
            q = group.targets.q
            measured = components(q, group.a, group.w)
            a, w = np.exp(group.forecast()[code]).T
            modeled = components(q, a, w)
            diff = np.log(modeled / measured)
            area = np.log(a / group.a)
            width = np.log(w / group.w)
            np.testing.assert_allclose(diff[:, 0], area, atol=1.0e-9)
            np.testing.assert_allclose(diff[:, 1], 3.5 * (width - area), atol=1.0e-9)
            np.testing.assert_allclose(diff[:, 2], 1.5 * (area - width), atol=1.0e-9)
            panels.append((diff, modeled - measured))
        scores = {}
        for i, var in enumerate(("seconds_per_km", "fischer", "elder")):
            z = np.vstack([v[0] for v in panels])[:, i]
            e = np.vstack([v[1] for v in panels])[:, i]
            scores[var] = {
                "n": len(z),
                "sites": len(panels),
                "rmsle": np.sqrt(np.mean([np.mean(v[0][:, i] ** 2) for v in panels])),
                "p50_factor": np.exp(np.median(abs(z))),
                "p90_factor": np.exp(np.quantile(abs(z), 0.9)),
                "p99_factor": np.exp(np.quantile(abs(z), 0.99)),
                "max_factor": np.exp(np.max(abs(z))),
                "p50_abs": np.median(abs(e)),
                "p90_abs": np.quantile(abs(e), 0.9),
            }
        ans[code] = scores
    return ans


if __name__ == "__main__":
    stage = sys.argv[1]
    ready(stage)
    names = list(
        dict.fromkeys(
            [
                "production",
                read("choice")["best_challenger"],
                "robust",
                "curve",
                "physical",
                "smooth_curve",
                "weighted",
            ]
        )
    )
    for year, groups in panels(stage)[0].items():
        result = evaluate(groups, names)
        save("transport-" + year, result)
        print(
            year, [(k, round(v["fischer"]["p90_factor"], 1)) for k, v in result.items()]
        )
