"""Local advective and wave-delay sensitivities at actual measured discharges."""

from __future__ import annotations

import numpy as np
from fdmr_plugins.river_routing import channel
from id_sections import singleton
from id_sources import STARTS, archive
from im_geometry import axes, length

from ax_sources import anchors, positive, read, save


def prior(key, year=2023):
    training = [
        v for v in singleton(archive()[key]) if v.v.valid and v.t < STARTS[year]
    ]
    if len(training) < 8 or len({v.m.flow for v in training}) < 2:
        return training, None
    return training, channel.fit([v.m for v in training])


def speed(section, observations):
    q = np.array([r.m.flow for r in observations])
    a = np.array([r.m.area for r in observations])
    w = np.array([r.m.width for r in observations])
    return {
        "local": q / a,
        "fitted": q / section.area(q),
        "kinematic": (5.0 / 3.0) * q / a,
        "wave": q / a + np.sqrt(9.81 * a / w),
    }


def effects(delta, vel):
    out = {}
    for k, u in vel.items():
        dt = delta / u
        assert np.isfinite(dt).all()
        out[k] = {
            "n": len(dt),
            "median_s": np.median(dt),
            "p90_abs_s": np.quantile(abs(dt), 0.90),
            "over_step": int(np.sum(abs(dt) > 900.0)),
        }
    return out


def order():
    d = read("projection")
    choices = next(iter(d.values()))["candidate"].keys()
    out = {}
    for k, (_, dist, _) in axes().items():
        checks = {}
        for c in choices:
            alt = {
                key: d[k + "/" + key]["candidate"][c] if k + "/" + key in d else v
                for key, v in dist.items()
            }
            values = [alt[key] for key in sorted(dist, key=dist.get)]
            checks[c] = {
                "outside": [key for key, v in alt.items() if not 0 <= v <= length(k)],
                "nonincreasing": np.sum(np.diff(values) <= 0),
                "min_gap_m": min(np.diff(values)) if len(values) > 1 else None,
                "origin": values[0],
                "tail_m": length(k) - values[-1],
            }
        out[k] = checks
    return out


def run():
    from ax_lock import complete

    complete()
    top = read("topology")
    projection = read("projection")
    estimates = {}
    total = {}
    for tag, row in anchors().items():
        key = row["field"]
        k = row["reach"]
        data, fit = prior(key)
        phase = projection[tag]
        note = {
            "training": len(data),
            "shape_available": fit is not None,
            "proxy": phase["proxy"],
            "direction": "upstream travel to station",
            "years": {},
        }
        estimates[tag] = note
        if fit is None:
            continue
        for year in (2023, 2024):
            obs = positive(key, year)
            assert not {v.visit for v in data} & {v.visit for v in obs}
            if not obs:
                continue
            u = speed(fit, obs)
            q0 = min(v.m.flow for v in data)
            q1 = max(v.m.flow for v in data)
            stats = {
                "count": len(obs),
                "outside_prior_q": sum(not q0 <= r.m.flow <= q1 for r in obs),
                "reference": {},
            }
            note["years"][year] = stats
            for name, at in phase["candidate"].items():
                dt = effects(at - row["registered_m"], u)
                stats["reference"][name] = dt
                for subset in ("all", "direct"):
                    if subset == "direct" and phase["proxy"]:
                        continue
                    base = total.setdefault(subset, {}).setdefault(name, {})
                    for mode, d in dt.items():
                        entry = base.setdefault(
                            mode, {"n": 0, "over_step": 0, "stations": []}
                        )
                        entry["n"] += d["n"]
                        entry["over_step"] += d["over_step"]
                        if tag not in entry["stations"]:
                            entry["stations"].append(tag)
            if k in top:
                d0 = top[k]["prior"]["length_m"]
                stats["segment"] = {
                    p: effects(d["length_m"] - d0, u) for p, d in top[k].items()
                }
    save("travel", {"order": order(), "by_station": estimates, "aggregate": total})


if __name__ == "__main__":
    run()
