"""Historical predictions, native methods and fixed mechanism tests in SI."""

from itertools import product

import fdmr_py as f
import numpy as np

from fc_data import TRAP, catalog
from fc_fetch import read, save
from fc_groups import DATA, groups
from fc_model import alternatives, integral, native
from fc_trace import flume, renton

# Table 33 vertical shear normalization, Table 32 travel span and
# Table 35 approximation based on measured variance and Eq. 57.
VERTICAL = {
    1200: 0.52,
    1300: 0.62,
    1400: 0.53,
    1500: 0.52,
    2300: 0.56,
    2400: 0.58,
    2500: 0.67,
    2600: 0.52,
    2700: 0.66,
}
SPAN = {
    1200: (8.2, 15.8),
    1300: (4, 7),
    1400: (2.6, 4.7),
    1500: (4.3, 13.9),
    2300: (3.9, 14),
    2400: (10.1, 28.8),
    2500: (6.8, 13.6),
    2600: (4.1, 17.3),
    2700: (4.6, 8.3),
    2800: (3, 5),
    2900: (3.4, 5.5),
    3000: (3.8, 5.1),
    3100: (4.6, 8.1),
    3200: (3.1, 5.3),
    3400: (8.4, 16.9),
}
APPROX = {2800: 2150, 2900: 3580, 3000: 5930, 3100: 2820, 3200: 5930, 3400: 1920}


def dimensions(q):
    k = q.key
    norm = q.observed / q.r / q.overall
    width = q.w
    if k in TRAP:
        width = TRAP[k][-1] / 100
    if k == 1600:
        width -= 10 * 0.0254
    rec = {
        "reported_D_over_r_ustar": q.original_ratio,
        "computed": norm,
        "relative_difference": norm / q.original_ratio - 1,
        "input_width": q.w,
        "alternate_width": width,
        "tau": q.tau(),
        "span_table32": SPAN.get(k),
    }
    if k in VERTICAL:
        rec.update(
            {
                "scaled_table33": VERTICAL[k],
                "scaled": q.observed * q.kappa**3 / (q.d * q.star),
            }
        )
    if k in DATA:
        tau = q.tau()
        rec["travel_times"] = [
            {
                "distance": x,
                "measured_t_over_T": p[:, 0].mean() / tau,
                "predicted_t_over_T": x / (q.u * tau),
            }
            for x, p in groups(k)
        ]
        rec["later_than_6T"] = sum(
            int(r["measured_t_over_T"] > 6) for r in rec["travel_times"]
        )
    if k in TRAP:
        dist = f.fickian_distance(q.u, q.w / 2, q.r, q.overall)
        assert abs(dist - 6 * q.u * q.tau()) < 1e-10
        rec["native_6T_distance"] = dist
    if k in APPROX:
        rec["table35_approx"] = APPROX[k] / 1e4
        rec["eq90"] = q.variance * q.tau()
    return rec


def survey(q):
    k = q.key
    g = flume(k)
    rough = integral(g)
    h = flume(k, match=True)
    return {
        "raw_velocity": g.raw_u,
        "reported_velocity": q.u,
        "reported_variance": q.variance,
        "trace_variance": g.raw_variance,
        "depth_averaged_variance": g.variance(),
        "adjusted_depth_averaged_variance": h.variance(),
        "table35_integration": q.thesis,
        "raw_K": integral(flume(k, normalize=False)),
        "K": rough,
        "matched_K": integral(h),
        "resolution": {
            n: integral(flume(k, n)) for n in (12, 24, 32, 48, 64, 96, 128, 256)
        },
        "porosity": {str(p): integral(flume(k, porosity=p)) for p in (0.1, 0.2, 0.3)},
        "open_water_change_m": {
            str(s): integral(flume(k, shift=s)) for s in (-0.005, 0, 0.005)
        },
    }


def predict(q, dim, tr):
    u, w, d, s = q.u, q.w, q.d, q.star
    base, _ = native(u, w, d, s)
    wider, _ = native(u, dim["alternate_width"], d, s)
    total, _ = native(u, w, d, q.overall)
    p = base | {
        "river_alternate_width": wider["river"],
        "river_total_shear": total["river"],
    }
    p["hybrid"] = (
        p["bed"] if q.family in ("smooth", "sand", "stones") else p["parabola"]
    )
    p["hybrid_survey"] = p["hybrid"]
    p["hybrid_match"] = p["hybrid"]
    p["hybrid_power"] = p["hybrid"]
    if q.kappa is not None:
        p["vertical_theory"] = 0.404 * d * s / q.kappa**3
        p["published_fit"] = 0.58 * d * s / q.kappa**3
    if q.key in TRAP:
        t = tr[q.key]
        p.update(alternatives(u, w, d, s, q.variance))
        p.update(
            {
                "original_integral": q.thesis,
                "variance_time": q.variance * q.tau(),
                "trace": t["K"],
                "matched": t["matched_K"],
                "raw": t["raw_K"],
                "hybrid_survey": t["K"],
                "hybrid_match": t["matched_K"],
                "hybrid_power": p["power"],
            }
        )
    return p


def ratios(rows, measured):
    out = {}
    for key in sorted(set.intersection(*(set(r) for r in rows.values()))):
        r = np.array([row[key] / measured[k] for k, row in rows.items()])
        f = np.maximum(r, 1 / r)
        out[key] = {
            "n": len(r),
            "ratios": dict(zip(rows, r, strict=True)),
            "factor": np.exp(np.mean(np.abs(np.log(r)))),
            "median": np.median(f),
            "largest": max(f),
            "closer_than_parabola": sum(
                int(x < abs(np.log(row["parabola"] / measured[k])))
                for x, (k, row) in zip(np.abs(np.log(r)), rows.items(), strict=True)
            ),
        }
    return out


def check():
    sections = catalog()
    dims = {k: dimensions(q) for k, q in sections.items()}
    traces = {k: survey(sections[k]) for k in TRAP}
    values = {k: predict(q, dims[k], traces) for k, q in sections.items()}
    obs = {k: q.observed for k, q in sections.items()}
    bins = {
        label: [k for k, q in sections.items() if q.family == label]
        for label in sorted({q.family for q in sections.values()})
    }
    bins.update(
        {
            "all": list(sections),
            "sloped": list(TRAP),
            "vertical": list(VERTICAL),
            "paired": [3000, 3300],
        }
    )
    scores = {
        label: ratios({k: values[k] for k in keys}, obs) for label, keys in bins.items()
    }
    alt = {k: q.moment for k, q in sections.items()}
    literal = read("variance")["moment_K_literal"]
    scaled = read("variance")["moment_K_divided_by_ten"]
    sensitivity = {
        key: ratios({k: values[k] for k in TRAP}, meas)
        for key, meas in (
            ("moments_printed", alt),
            ("moments_literal", alt | {3300: literal}),
            ("moments_rescaled", alt | {3300: scaled}),
        )
    }
    sensitivity["without_3300"] = ratios({k: values[k] for k in TRAP if k != 3300}, obs)
    r = obs[3000] / obs[3300]
    pair = {}
    for key in scores["paired"]:
        m = values[3000][key] / values[3300][key]
        direction = m > 1
        better = all(
            abs(np.log(values[k][key] / obs[k]))
            < abs(np.log(values[k]["parabola"] / obs[k]))
            for k in (3000, 3300)
        )
        ref = values[3000]["parabola"] / values[3300]["parabola"]
        pair[key] = {
            "ratio": m,
            "log_error": abs(np.log(m / r)),
            "better_both": better,
            "passed": bool(
                direction and better and abs(np.log(m / r)) < abs(np.log(ref / r))
            ),
        }
    save("dimensions", dims)
    save("isovels", traces)
    save(
        "coefficients",
        {"measured": obs, "estimates": values, "measured_pair_ratio": r, "pair": pair},
    )
    save("factors", scores)
    save("sensitivity", sensitivity)


def estimate(g):
    u, w, d, v, s = g.mean_u(), g.w(), g.depth.mean(), g.variance(), g.star
    return native(u, w, d, s)[0] | alternatives(u, w, d, s, v) | {"trace": integral(g)}


def field():
    g = renton()
    conv = 0.3048**2
    proj = estimate(g)
    sens = {}
    for h, v, s in product((0.9, 1, 1.1), repeat=3):
        q = renton(depth_scale=h, contrast=v, shear=s)
        sens[f"{h}_{v}_{s}"] = estimate(q)
    limits = {
        name: {
            "min": min(x[name] for x in sens.values()),
            "max": max(x[name] for x in sens.values()),
            "inside_70_90": sum(
                int(70 * conv <= x[name] <= 90 * conv) for x in sens.values()
            ),
        }
        for name in proj
    }
    save(
        "renton",
        {
            "tracer": {"longitudinal": [70 * conv, 90 * conv], "lateral": 75 * conv},
            "historic_integration": 84 * conv,
            "section": {
                "u": g.mean_u(),
                "variance": g.variance(),
                "width": g.w(),
                "mean_depth": g.depth.mean(),
                "discharge": g.discharge(),
                "cfs": g.discharge() / 0.3048**3,
            },
            "model": proj,
            "K_in_ft2_per_s": {k: v / conv for k, v in proj.items()},
            "mesh": {n: integral(renton(n)) for n in (15, 29, 58, 116, 232)},
            "sensitivity": sens,
            "ranges": limits,
        },
    )


if __name__ == "__main__":
    from fc_lock import check as frozen

    frozen()
    check()
    field()
