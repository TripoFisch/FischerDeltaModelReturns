"""Run unmodified and opt-in guarded fits in parallel. No production writes."""

from collections import Counter
from dataclasses import asdict

import numpy as np
from fdmr_plugins.river_routing import channel
from flume_guarded_fit import fit as guard

from sv_measure import STARTS, observations
from sv_sources import read, save


def trial(rows, fit):
    try:
        value = fit(rows)
    except (
        ValueError,
        ZeroDivisionError,
        OverflowError,
        FloatingPointError,
        np.linalg.LinAlgError,
    ) as e:
        return None, type(e).__name__
    if value is None:
        return None, "unsupported"
    if not np.isfinite(list(asdict(value).values())).all():
        return value, "nonfinite diagnostic"
    return value, ("hinge" if value.q_break > 0 else "single")


def contrast(rows):
    values = [v.m for v in rows]
    p, first = trial(values, channel.fit)
    g, second = trial(values, guard)
    inc = [v.m for v in rows if v.valid]
    widths = len({x.width for x in inc})
    areas = len({x.area for x in inc})
    changed = []
    delta = None
    if p is not None and g is not None:
        a, b = asdict(p), asdict(g)
        changed = [
            k for k in a if a[k] != b[k] and not (np.isnan(a[k]) and np.isnan(b[k]))
        ]
        q = np.geomspace(min(x.flow for x in inc), max(x.flow for x in inc), 30)
        delta = max(
            float(np.max(abs(getattr(p, k)(q) - getattr(g, k)(q))))
            for k in ("area", "width", "depth", "velocity")
        )
        assert not set(changed) - {"area_r2", "width_r2"} and delta == 0.0
    revived = first == "ZeroDivisionError" and second in ("single", "hinge")
    if revived:
        assert widths == 1 or areas == 1
    if first == "unsupported":
        assert first == second
    return {
        "production": first,
        "guarded": second,
        "n": len(rows),
        "usable": len(inc),
        "widths": widths,
        "areas": areas,
        "constant": len(inc) >= 8 and min(widths, areas) == 1,
        "revived": revived,
        "changed": changed,
        "prediction_difference": delta,
    }


def audit(site, unique):
    index = 2 if unique else 1
    clean = observations(site)[index]
    checks = {}
    for year in (2021, 2023, 2025):
        checks[str(year - 1)] = contrast([v for v in clean if v.m.t < STARTS[year]])
    summary = Counter()
    changes = []
    # A prefix ends at the visit date, not at a year specified later.
    usable = [v for v in clean if v.valid]
    for i in range(8, len(usable) + 1):
        info = contrast(usable[:i])
        summary["prefixes"] += 1
        summary[info["production"]] += 1
        summary["constant"] += int(info["constant"])
        summary["revived"] += int(info["revived"])
        summary["changed"] += int(bool(info["changed"]))
        if (
            info["revived"]
            or info["changed"]
            or info["production"] not in ("hinge", "single", "unsupported")
        ):
            changes.append({"through": usable[i - 1].m.t, **info})
    return {"checks": checks, "prefixes": summary, "events": changes}


def main():
    out = {}
    for name in ("stored", "unique"):
        stations = {}
        common = Counter()
        for site in read("sources")["available"]:
            vals = audit(site, name == "unique")
            stations[site] = vals
            common.update(vals["prefixes"])
        out[name] = {"counts": common, "stations": stations}
        print(name, common, flush=True)
    save("guard", out)


if __name__ == "__main__":
    main()
