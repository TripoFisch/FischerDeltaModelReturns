"""Cross-season comparison without any fitted coefficient."""

import numpy as np
from rr_metrics import scores
from rs_comparison import LEADS, aggregate

from qt_data import assemble
from qt_scores import KEYS, heat, predictions
from qt_source import YEARS, check, save


def limits(support, full, exposure):
    result = {}
    for i, k in enumerate(KEYS):
        rows = {}
        for lead in LEADS:
            stats = full[k][lead]
            if not stats["n"]:
                rows[lead] = {"enough": False}
                continue
            q = stats["scores"]
            e = q["ensemble"]["rmse"]
            controls = ("step", "three", "mean") if i < 2 else ("step", "mean")
            rows[lead] = {
                "support": support[k]["share"] >= 0.8,
                "within": all(e <= q[j]["rmse"] + 0.05 for j in controls),
                "wins": {j: e < q[j]["rmse"] for j in controls},
            }
        result[k] = rows
    heat = exposure["raw"]["calls"]
    result["warnings"] = {
        j: heat["ensemble"][j] <= heat["mean"][j] for j in ("miss", "false")
    }
    return result


def compact(z, p, i, clean=False):
    g = scores(z, p, i, clean)
    return {lead: g[lead] for lead in LEADS}


def evaluate(y, spring, mode):
    x, z = assemble(y, spring, mode)
    p, cube, support = predictions(y, spring, x)
    ids = np.arange(len(x["start"]))
    spaced = np.array([0, 14, 22]) if spring else ids[::14]
    assert np.diff(x["start"][spaced]).min() >= 14 * 86400
    full = {k: compact(z[k], p[k], ids) for k in KEYS}
    keep = ("mean", "three", "step", "ensemble")
    few = {k: {name: p[k][name] for name in keep} for k in KEYS}
    partial = {
        tag: {k: compact(z[k], few[k], m, tag == "clean") for k in KEYS}
        for tag, m in (("clean", ids), ("spaced", spaced))
    }
    small = x["storage"] < 1e6
    tall = x["storage"] >= 1e6
    source = {}
    for tag, where in (("low", small), ("higher", tall), ("unknown", ~(small | tall))):
        a = p["ORF25"]
        subset = np.flatnonzero(where)
        active = abs(a["ensemble"][subset] - a["mean"][subset]) > 1e-10
        limited = abs(a["reserve"][subset] - a["ensemble"][subset]) > 1e-10
        source[tag] = {
            "launches": len(subset),
            "available": np.isfinite(x["minimum"][subset]).sum(),
            "moved": active.sum(),
            "restricted": limited.sum(),
            "scores": compact(z["ORF25"], a, subset),
        }
    exposure = {
        name: heat(x, z, p, cube, d)
        for name, d in (("raw", 0.0), ("warm", 0.3), ("cold", -0.3))
    }
    return {
        "dates": x["start"],
        "support": support,
        "gates": limits(support, full, exposure),
        "points": full,
        "lower": aggregate(full),
        "checks": partial,
        "exposure": exposure,
        "storage": source,
    }


def run(year, spring):
    results = evaluate(year, spring, "main")
    tail = str(year) + ("-spring" if spring else "-fall")
    save("test-" + tail, results)
    if not spring:
        for mode in ("civil", "embargo"):
            d = evaluate(year, False, mode)
            save(
                mode + "-" + tail,
                {k: d[k] for k in ("lower", "points", "support", "gates")},
            )
    print(tail, len(results["dates"]), flush=True)


if __name__ == "__main__":
    check("chosen")
    for y in YEARS:
        run(y, False)
        if y >= 2023:
            run(y, True)
