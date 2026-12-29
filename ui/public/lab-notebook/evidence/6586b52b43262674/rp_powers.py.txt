"""Two reference measurements, pure power-law extrapolation and selecting a mechanism."""

import numpy as np

from rp_data import rows, subsets
from rp_scores import metrics
from rp_sills import estimate
from rp_sources import save


def powers(flow, h, sigma=0.002):
    # flow is discharge per unit width or total discharge in fixed geometry.
    # Only reference depths are accepted, never the target values.
    assert len(h) == 2 and np.all(h > 0) and flow[0] != flow[1]
    dx = np.log(flow[1] / flow[0])
    beta = np.log(h[1] / h[0]) / dx
    uncertainty = np.hypot(sigma / h[0], sigma / h[1]) / abs(dx)
    # Shrink toward a prior centered between Manning and shallow flow.
    fraction = 0.15**2 / (0.15**2 + uncertainty**2)
    values = {
        "manning": 0.6,
        "shallow": 0.4,
        "local": beta,
        "bounded": np.clip(beta, 0.2, 0.8),
        "weighted": np.clip(0.5 + (beta - 0.5) * fraction, 0.2, 0.8),
    }
    ref = np.sqrt(h[0] * h[1])
    ratio = flow[2:] / np.sqrt(flow[0] * flow[1])
    out = {k: ref * ratio**v for k, v in values.items()}
    out["one_manning"] = h[0] * (flow[2:] / flow[0]) ** 0.6
    out["one_shallow"] = h[0] * (flow[2:] / flow[0]) ** 0.4
    return out, values


def choose(paths, target):
    keys = ["manning", "obstacle", "crest"]
    known = target[1]
    predicted = min(keys, key=lambda k: abs(paths[k][1] - known))
    oracle = min(keys, key=lambda k: np.sum((paths[k][2:] - target[2:]) ** 2))
    return {
        "chosen": paths[predicted][2:],
        "oracle": paths[oracle][2:],
        "one_crest": paths["crest"][2:],
    }, {"chosen": predicted, "oracle": oracle}


def score(v, mode, shift):
    forecasts = {}
    truth = []
    diagnostics = {}
    for group in np.unique(v.group):
        g = v.take(v.group == group)
        order = np.argsort(g.q)
        if mode == "highest":
            order = order[::-1]
        g = g.take(order)
        anchors = g.h[:2] + np.array([shift, -shift])
        out, beta = powers(g.q, anchors)
        evidence = {"slopes": beta}
        if shift == 0:
            paths, _ = estimate(g.q, g.h[0], g.bed[0], g.d[0])
            branch, info = choose(paths, g.h)
            evidence.update(info)
            out.update(branch)
        diagnostics[str(group)] = evidence
        for method, h in out.items():
            forecasts.setdefault(method, []).extend(h)
        truth.extend(g.h[2:])
    results = {
        k: metrics(np.array(v) * 1000.0, np.array(truth) * 1000.0)
        for k, v in forecasts.items()
    }
    return {
        "scores": results,
        "diagnostics": diagnostics,
        "negative": sum(x["slopes"]["local"] <= 0 for x in diagnostics.values()),
    }


if __name__ == "__main__":
    sets = subsets(rows())
    total = {}
    for mode in ("lowest", "highest"):
        total[mode] = {
            label: {k: score(v, mode, shift) for k, v in sets.items()}
            for label, shift in (("main", 0.0), ("up", 0.002), ("down", -0.002))
        }
        print(
            mode,
            {
                k: round(v["rmse"], 2)
                for k, v in total[mode]["main"]["test"]["scores"].items()
            },
        )
    save("powers", total)
