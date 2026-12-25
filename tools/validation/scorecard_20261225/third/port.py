"""MSL ties, end-of-step stage and explicit mudflat increments at Port Chicago."""

import json
from unittest.mock import patch

import numpy as np
from port_chicago import forcing, inputs, profiles, solve
from support import DATA, save


def offset(site):
    doc = json.loads((DATA / "third" / (site + "_datums.json")).read_bytes())
    heights = {r["name"]: r["value"] for r in doc["datums"]}
    return heights["MSL"] - heights["NAVD88"]


def evaluate(period):
    b = inputs()
    h = forcing(b, period)
    geo = profiles()
    delta = offset("9415144") - offset("9414290")
    h["obs"]["port_chicago_wl"] += delta
    out = {"datum_delta_m": delta}
    # The Python binding starts with next=0 and uses stage[i] at each step.
    # Keep the original end-of-step stamps. Never shift to fit observed phase.
    original = b.fdmr_py.SaintVenant
    for mode in ("control", "both", "storage"):

        def build(n, chs, *args, mode=mode):
            if mode == "storage":
                for k, base, high, top in [
                    (3, 1120.0, 1220.0, 1300.0),
                    (4, 1550.0, 4950.0, 5600.0),
                ]:
                    if chs[k][3] not in (0.024, 0.021):
                        continue
                    sections = chs[k][4]
                    for j, (z, w, p) in enumerate(sections):
                        levels = np.unique(np.r_[z, -1.6, -0.4, 1.2, 5.0])
                        extra = np.interp(
                            levels,
                            [-1.6, -0.4, 1.2, 5.0],
                            [0, (high - base) / 2, high - base, top - base],
                        )
                        sections[j] = (
                            levels.tolist(),
                            (np.interp(levels, z, w) + extra).tolist(),
                            (np.interp(levels, z, p) + extra).tolist(),
                        )
            return original(n, chs, *args)

        with patch.object(b.fdmr_py, "SaintVenant", build):
            out[mode] = solve(b, h, geo, mode, None)
    return out


if __name__ == "__main__":
    results = {p: evaluate(p) for p in ("flood", "autumn")}
    for name, out in results.items():
        for label, r in list(out.items())[1:]:
            print(
                name,
                label,
                [
                    (
                        round(x["bias"] * 100, 2),
                        round(x["rmse"] * 100, 2),
                        round(x["centered"] * 100, 2),
                        round(x["lag_min"]),
                    )
                    for x in r.values()
                ],
            )
    save("port", results)
