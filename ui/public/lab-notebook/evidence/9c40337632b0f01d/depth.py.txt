"""Test geometric support separately from the concentration source."""

import json
from pathlib import Path

import numpy as np

from column_run import conditions, load, local, score
from section import save


def projection(h, first, count, step):
    z = first + 0.3 * np.arange(count)
    wt = np.clip(count / 2 - np.arange(count), 0, 1) * 2 / count
    if step:
        # Fraction of each 0.30 m measurement bin below mid-depth.
        value = 2 * np.clip(((h[:, None] * 0.5 - z) / 0.30 + 0.5), 0, 1) - 1.0
    else:
        value = 2.0 - 4.0 * z / h[:, None]
    return value @ (0.5 * (wt - wt[::-1]))


def run(k, info, terrain):
    w = load(k)
    u, g, h, c = conditions(w)
    bed = 1.0 - terrain["0"]["elevation_navd88_m"]
    pressure = w["depth"].copy()
    heights = {
        "sampled": h,
        "five": np.full_like(h, 5.0),
        "mapped": np.full_like(h, bed),
        "median": np.full_like(h, info["pressure_m"][2]),
        "pressure": pressure,
    }
    out = {}
    for name, H in heights.items():
        base = local(u, g, H, c, "coupled")
        out[name] = base
        if k.endswith("CM24"):
            out[name + "_linear_ec"] = (
                base[0],
                base[1] * (26 * 0.3048) / (0.5 * H),
                base[2],
            )
    count = round(info["sample_m"] / 0.3)
    assert abs((info["last_m"] - info["first_m"]) - 0.3 * (count - 1)) < 1e-8
    support = {}
    d, j, diag = out["pressure"]
    for mode in ("step", "linear"):
        p = projection(pressure, info["first_m"], count, mode == "step")
        ok = w["keep"]
        assert np.all(p[ok] >= 0.0) and np.all(p[ok] <= 1.0 + 1e-12)
        if mode == "step":
            assert (
                abs(projection(np.array([0.3 * count]), 0.15, count, True)[0] - 1.0)
                <= 1.0 / count + 1e-8
            )
        support[mode] = np.quantile(p[ok], [0, 0.5, 1]).tolist()
        # The diagnostic recentres sampled anomalies about the observed mean.
        out[mode] = (
            p * d,
            j * (26 * 0.3048) / (0.5 * pressure) if k.endswith("CM24") else j,
            diag,
        )
    report = score(w, out)
    report["velocity_multiplier"] = support
    return report


def main():
    data = json.loads(Path("section.json").read_text())
    save(
        "depth",
        {
            "cases": {
                k: run(
                    k, i, data["terrain"][k[-4:] if not k.endswith("TOL") else "TOL"]
                )
                for k, i in data["profiles"].items()
                if not i.get("missing")
            }
        },
    )


if __name__ == "__main__":
    main()
