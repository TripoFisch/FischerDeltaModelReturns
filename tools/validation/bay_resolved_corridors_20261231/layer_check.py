"""Compare grouped vertical transport to the full depth resolution, cut by cut."""

import numpy as np
from acquire import SUPPORT, ensure
from audit import save
from corridor_flux import setup
from corridor_inputs import depth_groups, parser
from layer_flux import compress, locate, profile
from receipt_grid import step
from route_geometry import geometry
from route_sections import parts


def channels(q, geo):
    group = geo.accepted[q.section] // 7
    batch = {"san_pablo": group == 1, "transfer": group >= 2, "central": group == 0}
    labels = {}
    for key, region in batch.items():
        for zone, pick in depth_groups(q.depth).items():
            if key == "central" and zone != "all":
                continue
            mask = region & pick
            if mask.any():
                where = np.flatnonzero(mask)
                _, bins = np.unique(q.section[where], return_inverse=True)
                labels[key + "_" + zone] = (where, bins)
    return labels


def summarize(state, name, depth, areas):
    sigma = state.sigma
    base = state.own[name]
    reference = state.own["source"]
    flow = compress(depth, sigma, base)
    delta = sigma @ (flow - base)
    ensure(np.max(abs(delta * state.area)) < 1e-6, "preserve water rate")
    dist = sigma[:, None] * state.area

    def reversed_area(u):
        return dist * ((flow * u < 0) & (abs(flow) > 0.1) & (abs(u) > 0.1))

    def tracer(values, u):
        return (sigma @ ((u - sigma @ u) * values)) * state.area

    stats = {
        "gross": np.sum(abs(flow) * dist, axis=0),
        "opposed_own": reversed_area(base).sum(0),
        "opposed_source": reversed_area(reference).sum(0),
        "dist_own": np.sum((flow - base) ** 2 * dist, axis=0),
        "dist_source": np.sum((flow - reference) ** 2 * dist, axis=0),
        "profile": state.area * (flow[0] - flow[-1]) ** 2,
        "water": state.area * (sigma @ (flow - reference)),
        "water_closure": abs(delta) * state.area,
        "area": state.area,
    }
    quality = {}
    for key, c in state.tracer[name].items():
        full = state.tracer["source"][key]
        prop = tracer(c, flow)
        original = tracer(full, reference)
        own = tracer(c, base)
        signed = state.area * (sigma @ (c * flow - full * reference))
        quality[key] = {
            "cov": prop,
            "cov_own": prop - own,
            "cov_source": prop - original,
            "property": signed,
        }
    result = {}
    for key, (ids, bins) in areas.items():
        row = {}
        for label, values in stats.items():
            row[label] = float(np.sum(values[ids]))

        def integrated(rate, bins=bins, ids=ids):
            return np.bincount(bins, rate[ids])

        water = integrated(stats["water"])
        row["section_count"] = len(water)
        row["section_water_sq"] = float(np.sum(water**2))
        row["quality"] = {
            k: {label: float(np.sum(integrated(values) ** 2)) for label, values in q.items()}
            for k, q in quality.items()
        }
        result[key] = row
    return result


def aggregate(rows):
    def total(k):
        return sum(r[k] for r in rows)

    area = total("area")
    count = total("section_count")

    def rate(k):
        return (total(k) / area) ** 0.5

    props = [r["quality"] for r in rows if r["quality"]]
    detail = {}
    for key in props[0]:
        stats = {}
        for label in props[0][key]:
            mean = sum(p[key][label] for p in props) / (len(props) * rows[0]["section_count"])
            stats[label] = mean**0.5
        detail[key] = stats
    return {
        "section_count": rows[0]["section_count"],
        "property_frames": len(props),
        "mean_gross_m3_s": total("gross") / count,
        "active_own_pct": 100 * total("opposed_own") / area,
        "active_source_pct": 100 * total("opposed_source") / area,
        "water_section_rms_m3_s": (total("section_water_sq") / count) ** 0.5,
        "own_rms_m_s": rate("dist_own"),
        "source_rms_m_s": rate("dist_source"),
        "surface_bed_rms_m_s": rate("profile"),
        "max_abs_additivity_m3_s": max(r["water_closure"] for r in rows),
        "property_rms": detail,
    }


def report(a, env):
    geo = geometry(env)
    part = parts(env, geo)
    q = locate(env, part)
    regions = channels(q, geo)
    cases = {}
    checks = {}
    accepted = []
    for lead in SUPPORT:
        row, info = profile(env, part, q, step(a, env.data, lead))
        checks[str(lead)] = info
        if row is None:
            continue
        accepted.append(int(lead))
        for label in row.own:
            for depth in [1, 2, "jump", "shear", 4, 5, 10, 20]:
                candidate = f"{label}_{depth}"
                cases.setdefault(candidate, []).append(summarize(row, label, depth, regions))
    values = {}
    for zone in regions:
        trials = {k: aggregate([r[zone] for r in seq]) for k, seq in cases.items()}
        for k, v in trials.items():
            orig = trials[k.split("_")[0] + "_20"]
            v["lost_gross_pct"] = 100 * (1 - v["mean_gross_m3_s"] / orig["mean_gross_m3_s"])
            ensure(v["lost_gross_pct"] >= -1e-8, "spurious gross flow")
        values[zone] = trials
    return {"accepted": accepted, "checks": checks, "fragments": len(q.section), "zones": values}


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, report(a, setup(a)))
