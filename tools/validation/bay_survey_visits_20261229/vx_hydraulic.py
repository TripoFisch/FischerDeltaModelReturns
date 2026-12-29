"""Compare order effects and opt-in aggregation on later single surveys."""

from collections import Counter
from math import fsum, log

import numpy as np
from fdmr_plugins.river_routing import channel
from fdmr_store import ChannelMeasurement
from id_sources import by, keyed
from sv_measure import year_of

from vx_account import groups
from vx_level import signature
from vx_sources import save

METHODS = ("store", "backward", "omit", "verified")


def aggregate(rows, fact):
    # This optional transfer goes only to a shape diagnostic. A colocated
    # offset and whole-river agreement still cannot prove parallel sections.
    if not all(r.v.valid for r in rows):
        return None, "incomplete or opposing"
    if "scores" not in fact:
        return None, "unlinked"
    if not fact["scores"]["signed"]["overlap"]:
        return None, "unresolved total"
    offsets = {signature(r) for r in rows}
    if None in offsets:
        return None, "unspecified offset"
    if len(offsets) != 1:
        return None, "different offset"
    if any(r.v.offset and r.v.direction == "Unknown" for r in rows):
        return None, "unspecified direction"
    flow = fsum(r.m.flow for r in rows)
    area = fsum(r.m.area for r in rows)
    width = fsum(r.m.width for r in rows)
    return ChannelMeasurement(
        rows[0].t, flow, area, width, flow / area
    ), "signed diagnostic"


def sample(rows, validity):
    early = [r for r in rows if year_of(r.t) <= 2022]
    future = [r for r in rows if year_of(r.t) >= 2023]
    assert not {r.visit for r in early} & {r.visit for r in future}
    same = by(rows, lambda r: r.key)
    single = [r for r in early if len(same[r.key]) == 1]
    inputs = {
        "store": [r.m for r in keyed(early)],
        "backward": [r.m for r in keyed(early[::-1])],
        "omit": [r.m for r in single],
        "verified": [r.m for r in single],
    }
    grouped = Counter()
    for group, active in by(early, lambda r: r.joint).items():
        if len(active) == 1:
            continue
        assert len(same[active[0].key]) == len(active)
        combined, reason = aggregate(active, validity[group])
        grouped[reason] += 1
        assert aggregate(active[::-1], validity[group]) == (combined, reason)
        if combined is not None:
            inputs["verified"].append(combined)
    matches = [r for r in future if r.v.valid and len(same[r.key]) == 1]
    supported = {signature(v) for v in single if signature(v) is not None}
    counts = Counter(r.visit for r in rows)
    data = {
        "early": len(early),
        "later": len(future),
        "single_evaluation": len(matches),
        "repeat_times": len(early) - len(inputs["store"]),
        "reason": dict(grouped),
        "positive_visits": len({r.visit for r in single if r.v.valid}),
        "changed": sum(
            a != b for a, b in zip(inputs["store"], inputs["backward"], strict=True)
        ),
    }
    if data["positive_visits"] < 8:
        return data, []
    models = {k: channel.fit(sorted(v, key=lambda r: r.t)) for k, v in inputs.items()}
    if not all(models.values()):
        return data, []
    data["rows_fit"] = {k: z.n for k, z in models.items()}
    data["breaks"] = {k: z.q_break for k, z in models.items()}
    later = []
    for r in matches:
        x = r.m
        estimates = {}
        for name, z in models.items():
            a = z.area(x.flow)
            w = z.width(x.flow)
            v = x.flow / a
            estimates[name] = {
                "area": log(a / x.area),
                "width": log(w / x.width),
                "velocity": v - x.velocity if x.velocity is not None else None,
            }
        later.append(
            {
                "site": r.site,
                "visit": r.v.visit,
                "year": year_of(r.t),
                "id": r.id,
                "single_visit": counts[r.visit] == 1,
                "known_offset": signature(r) in supported,
                "trial": estimates,
            }
        )
    return data, later


def stats(rows):
    stations = by(rows, lambda r: r["site"])
    result = {}
    for name in ("area", "width", "velocity"):
        site_errors = {}
        counts = {}
        for s, v in stations.items():
            groups = by(
                [r for r in v if r["trial"]["store"][name] is not None],
                lambda r: r["visit"],
            )
            if len(groups) < 2:
                continue
            counts[s] = {"rows": sum(map(len, groups.values())), "visits": len(groups)}
            site_errors[s] = {
                k: np.sqrt(
                    np.mean(
                        [
                            np.mean([r["trial"][k][name] ** 2 for r in values])
                            for values in groups.values()
                        ]
                    )
                )
                for k in METHODS
            }
        x = {"counts": counts, "errors": site_errors}
        if site_errors:
            for k in METHODS:
                x[k] = {
                    "rmse": np.sqrt(np.mean([v[k] ** 2 for v in site_errors.values()])),
                    "improved": [
                        s for s, v in site_errors.items() if v[k] < v["store"] - 1e-10
                    ],
                    "worse": [
                        s for s, v in site_errors.items() if v[k] > v["store"] + 1e-10
                    ],
                    "omit": {
                        s: np.sqrt(
                            np.mean(
                                [v[k] ** 2 for j, v in site_errors.items() if j != s]
                            )
                        )
                        for s in site_errors
                    }
                    if len(site_errors) > 1
                    else {},
                }
        result[name] = x
    return result


def main():
    summary = groups()
    scores = []
    source = {}
    # Preserve source ordering for the baseline and reversed controls.
    from vx_sources import channel_rows

    for s, rows in by(channel_rows(), lambda r: r.site).items():
        audit, matched = sample(rows, summary)
        source[s] = audit
        scores.extend(matched)
    save("hydraulic-support", source)
    evaluation = {}
    for y in (2023, 2024):
        points = [r for r in scores if r["year"] == y]
        affected = [r for r in points if source[r["site"]]["changed"]]
        evaluation[str(y)] = {
            "all": stats(points),
            "single": stats([r for r in points if r["single_visit"]]),
            "stable": stats([r for r in points if r["known_offset"]]),
            "affected": stats(affected),
        }
        v = evaluation[str(y)]["all"]
        print(y, [v["area"][k]["rmse"] for k in METHODS])
    save("hydraulic", evaluation)


if __name__ == "__main__":
    main()
