"""Issue dependence and measurement perturbations for the retained paths."""

import sys

import numpy as np

from issued_orders import OPEN
from orders_source import DAY, read, save
from score_orders import collect, fields, point
from state_orders import metrics


def limits(data, fit):
    y, pred = fields(data, "KWK20")
    labels = [d for k, d in data]
    seen = set()
    cols = []
    keep = []
    total = set()
    for j, entry in enumerate(data.values()):
        issue = entry["x"]["issue"]
        v = y[j]
        days = [issue + DAY * i for i in range(len(v))]
        valid = {t for t, u in zip(days, v, strict=True) if np.isfinite(u)}
        total.update(valid)
        if not seen.intersection(valid):
            seen.update(valid)
            keep.append(j)
        cols.append(np.r_[entry["x"]["latest"]["KWK20"], v])
    dy = np.diff(np.stack(cols))
    high = fit["river_threshold"]
    result = {}
    print("support", len(labels), len(total), len(seen), [labels[j] for j in keep])
    for name, p in pred.items():
        ok = np.isfinite(y) & np.isfinite(p) & np.isfinite(pred["hold"])
        y0 = np.where(ok, y, np.nan)
        err = (p - y0) ** 2
        e0 = (pred["hold"] - y0) ** 2
        by = np.nansum(e0 - err, axis=1)
        leave = {}
        for i, label in enumerate(labels):
            take = np.arange(len(labels)) != i
            leave[label] = {
                "candidate": metrics(p[take] - y0[take]),
                "hold": metrics(pred["hold"][take] - y0[take]),
            }
        # Split candidate and baseline on the same support for every contrast.
        complete = np.stack([v["count"]["KWK20"] == 24 for v in data.values()]) & ok
        d0 = np.where(complete, y, np.nan)
        highstep = dy >= fit["rise_p99"]
        qdot = np.diff(np.column_stack((np.asarray(cols)[:, 0], p)))
        steep = ok & np.isfinite(dy) & np.isfinite(qdot)
        fast = qdot >= fit["rise_p99"]
        result[name] = {
            "gain_by_issue": dict(zip(labels, by, strict=True)),
            "leave_out": leave,
            "better": int((by > 1e-8).sum()),
            "worse": int((by < -1e-8).sum()),
            "nonoverlap": point(y0[keep], p[keep], high),
            "nonoverlap_hold": point(y0[keep], pred["hold"][keep], high),
            "complete": point(d0, p, high),
            "complete_hold": point(d0, pred["hold"], high),
            "rapid": {
                "n": int(steep.sum()),
                "actual": int((highstep & steep).sum()),
                "hit": int((highstep & steep & fast).sum()),
                "false": int((~highstep & steep & fast).sum()),
            },
            "within_five": int((ok & (abs(p - y) <= 0.05 * y)).sum()),
            "pairs": int(ok.sum()),
        }
    return {
        "issues": labels,
        "selected": [labels[j] for j in keep],
        "unique_days": len(total),
        "selected_days": len(seen),
        "rise_threshold": fit["rise_p99"],
        "cases": result,
    }


def additional(data, fit, picks, case="main"):
    from bands_orders import alternatives
    from forecast_orders import day_fields
    from measure_orders import extract

    for (k, d), entry in data.items():
        f = day_fields(k, d)
        q = entry["q"]["KWK20"]

        def alt(x, f=f, q=q):
            return alternatives(x, f, q, fit, picks["anticipation"], picks["risk"])

        values = alt(entry["x"])
        clipped = alt(extract(k, d, case, cut=True)[0])
        assert all(
            np.array_equal(a, clipped[n], equal_nan=True) for n, a in values.items()
        )
        q.update({"ready_" + name: v for name, v in values.items()})
    return data


def run(phase):
    from bands_orders import summary
    from score_orders import CASES, score

    if phase == "development":
        groups = OPEN
    elif phase == "challenge":
        from seal_orders import check

        check()
        groups = ("new",)
    else:
        raise ValueError("Specify development or challenge")
    fit = read("fit")
    picks = {k: v["method"] for k, v in read("choices").items()}
    base = additional(collect(groups, fit, picks["anticipation"]), fit, picks)
    held = limits(base, fit)
    save("dependence-" + phase, held)
    bands = summary(base, fit, picks)
    save("dispersion-" + phase, bands)
    print(
        "bands",
        [
            (
                k,
                round(v["all"]["coverage"], 3),
                round(v["all"]["score"], 1),
                round(v["day14"]["coverage"], 3) if v["day14"] else None,
            )
            for k, v in bands["all"].items()
            if v["all"]
        ],
    )
    print("hold", held["cases"]["hold"]["rapid"])

    def grade(data, factor=1.0):
        z = score(data, {"KWK20": fit["river_threshold"]}, factor=factor)["KWK20"]
        return {
            k: v
            for k, v in z.items()
            if k.startswith("ready_") or k in ("hold", "day", picks["risk"])
        }

    main = grade(base)
    if phase == "development":
        y, p = fields(base, "KWK20")
        opts = [k for k in p if k.startswith("ready_")]
        ok = np.isfinite(y) & np.logical_and.reduce([np.isfinite(p[k]) for k in opts])
        notes = {k: metrics((p[k] - y)[ok]) for k in opts}
        winner = min(opts, key=lambda n: notes[n]["rmse"])
        save("ready", {"method": winner, "metrics": notes})
    else:
        winner = read("ready")["method"]
    variants = {
        "main": main,
        "verify_plus": grade(base, 1.05),
        "verify_minus": grade(base, 0.95),
    }
    for case in CASES[1:]:
        data = additional(
            collect(groups, fit, picks["anticipation"], case), fit, picks, case
        )
        variants[case] = grade(data)
    save("ready-" + phase, variants)
    print(
        "readiness",
        winner,
        [(k, round(v["all"]["rmse"], 2)) for k, v in main.items() if v["all"]],
    )
    for name in [*picks.values(), winner]:
        q = held["cases"][name]
        a, b = q["nonoverlap"]["all"], q["nonoverlap_hold"]["all"]
        if not a:
            continue
        print(
            name,
            "nonoverlap",
            a["n"],
            round(a["rmse"], 2),
            round(b["rmse"], 2),
            "better/worse",
            q["better"],
            q["worse"],
            q["rapid"],
        )


if __name__ == "__main__":
    run(sys.argv[1])
