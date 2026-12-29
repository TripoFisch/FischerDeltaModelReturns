"""Post-score reporting of the registered boundary and site diagnostics.

The Severn appears on two source cards with identical profile and stage
pairs but different authors' roughness assignments. Keep the second
sensitivity out of all grouped selection and uncertainty calculations.
"""

import numpy as np

from lt_calibrate import reference
from lt_lock import check
from lt_momentum import METHODS
from lt_profiles import profile
from lt_score import evaluate, summarize
from lt_sources import MAIN, read, save, site


def alternate():
    check()
    v, _, _ = evaluate("SEV2B", "archive")
    alt = summarize({"SEV2B": v}, ["SEV2B"])
    a = read("flow-field-archive")["sites"]["SEV2"]
    registered = read("flow-field-standard")["sites"]
    data = {}
    for key in MAIN:
        s = site(key)
        entry = {}
        for label in ("standard", "limits", "separate"):
            w, _ = reference(key, variant=label)
            x = profile(key, label == "limits")
            z = np.interp(x.limits, x.xy[:, 0], x.xy[:, 1])
            aa = reference(key)[0]
            entry[label] = {
                "open_edge": int((s.h > min(z)).sum()),
                "area_changes": int((abs(w.spaces - aa.spaces) > 1.0e-7).sum()),
                "maximum_relative_change": max(abs(w.spaces / aa.spaces - 1)),
            }
        entry["site_error"] = {
            quant: {model: registered[key][quant][model]["rmsle"] for model in METHODS}
            for quant in ("all", "upper", "adjusted")
        }
        data[key] = entry
    save("boundaries", {"field": data, "severn": {"first": a, "alternate": alt}})


if __name__ == "__main__":
    alternate()
