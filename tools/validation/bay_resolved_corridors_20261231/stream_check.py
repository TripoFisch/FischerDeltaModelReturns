"""Single-forecast tracer sensitivity. No external observations or new issue."""

import numpy as np
from acquire import SUPPORT, ensure
from audit import save
from corridor_flux import setup
from corridor_inputs import parser
from directional import orientation, reconstruction, scalar, stencil, water
from dual_geometry import allocate, exact_area, groups, overlap
from dual_links import paths
from receipt_grid import step


def selected(g, x, o):
    blocked = np.bincount(x.link, ~x.support.covered, minlength=len(x.ends)) > 0
    admissible = ~blocked & g.complete[x.ends].all(1)
    groups = {}
    for key, m in g.masks.items():
        if key not in (
            "san_pablo",
            "transfer",
            "basin_suisun",
            "basin_pablo",
            "basin_south",
            "basin_central",
            "bay_all",
        ):
            continue
        groups[key] = admissible & m[x.ends].all(1)
        if key in ("san_pablo", "transfer"):
            groups[key + "_shoals"] = groups[key] & (np.min(g.depth[x.ends], axis=1) <= 1.6)
            groups[key + "_channel"] = groups[key] & (np.min(g.depth[x.ends], axis=1) >= 4.0)
    result = {}
    for key, pick in groups.items():
        if not pick.any():
            continue
        owners = np.unique(x.ends[pick])
        result[key] = (pick, o.owner[owners][:, pick])
    return result


def one(env, g, x, o, r):
    w = water(env, g, x, o, r)
    props = {}
    singular = None
    if r.quality:
        st = stencil(env, g, x, o, w)
        singular = st.bad
        constant = reconstruction(x, o, st, np.ones(len(g.area)))
        ensure(
            np.array_equal(constant[0], np.ones(len(x.idx)))
            and np.array_equal(constant[1], np.ones(len(x.idx))),
            "constant tracer",
        )
        for name, field in r.quality.items():
            props[name] = scalar(env, g, x, o, w, st, field)
    del w.layer
    return {"flows": w, "quality": props, "singular": singular}


def summarize(rows, pick, owner):
    def rms(x):
        return float(np.sqrt(np.mean(x**2)))

    flows = [r["flows"] for r in rows]
    units = [r["quality"] for r in rows if r["quality"]]
    raw = sum(f.gross[pick].sum() for f in flows)
    current = {}
    for count in flows[0].rates:
        sep = sum(f.rates[count]["vertical"][pick].sum() for f in flows)
        combined = sum(f.rates[count]["link"][pick].sum() for f in flows)
        ensure(combined <= sep + 1e-6 and sep <= raw + 1e-6, "extra gross transfer")
        current[str(count)] = {
            "vertical_loss_pct": float(100 * (1 - sep / raw)),
            "horizontal_loss_pct": float(100 * (sep - combined) / raw),
            "total_loss_pct": float(100 * (1 - combined / raw)),
        }
    result = {}
    for name in units[0]:
        true = np.stack([s[name].reference[pick] for s in units])
        anomaly = np.stack([s[name].anomaly[pick] for s in units])
        competitors = {}
        for number, solutions in units[0][name].variants.items():
            for key in solutions:
                candidate = np.stack([s[name].variants[number][key][pick] for s in units])
                error = candidate - true
                net = (owner @ error.T).T
                ensure(abs(net.sum(1)).max() < 1e-5, "unequal owner transfer")
                competitors[key + "_" + str(number)] = {
                    "transfer": rms(error),
                    "convergence": rms(net),
                }
        result[name] = {
            "transfer_rms": rms(true),
            "anomaly_rms": rms(anomaly),
            "convergence_rms": rms(owner @ true.T),
            "errors": competitors,
        }
    return {"links": owner.shape[1], "owners": owner.shape[0], "flow": current, "property": result}


def report(a, env):
    W = overlap(env)
    A = exact_area(env)
    plans = {}
    for key in ("length", "wave"):
        G, _ = groups(env, key)
        g = allocate(env, G, W, A)
        x = paths(env, g)
        o = orientation(g, x)
        masks = selected(g, x, o)
        records = [one(env, g, x, o, step(a, env.data, k)) for k in SUPPORT]
        summary = {name: summarize(records, *subset) for name, subset in masks.items()}
        plans[key] = {
            "frames": len(records),
            "checks": [v["singular"] for v in records if v["quality"]],
            "max_closure_m3_s": max(v["flows"].closure for v in records),
            "results": summary,
        }
        del records
    return plans


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, report(a, setup(a)))
