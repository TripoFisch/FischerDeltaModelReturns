"""Out-of-year field challenge and a lower bound on the cost of dry cells."""

from collections import defaultdict
import numpy as np
from scipy.optimize import isotonic_regression
from archives import BASE, digest, emit, read
from capacity import components
from strips import Section, checks


def values(entries):
    h, b, a = np.array(
        [[r["stage"], r["main"]["width"], r["main"]["area"]] for r in entries]
    ).T
    return [float(np.median(x)) for x in (h, b, a)]


def singles(data, region, quality):
    by_id = defaultdict(list)
    for t, r in data.items():
        if (
            not r["positive"]
            or r["spill"]
            or (quality and r["quality"] not in ("Fair", "Good", "Excellent"))
        ):
            continue
        off = r["main"]["offset_m"]
        if (
            off is None
            or (region == "near" and abs(off) > 100.0)
            or (region == "far" and abs(off) <= 100.0)
        ):
            continue
        by_id[r["visit"]].append(t)
    compact = {}
    for k, times in by_id.items():
        assert len(set(t[:4] for t in times)) == 1
        compact[min(times)] = dict(
            truth=values([data[t] for t in times]), times=sorted(times)
        )
    return dict(sorted(compact.items()))


def isotonic(levels, q):
    x, i, n = np.unique(levels, return_inverse=True, return_counts=True)
    mean = np.bincount(i, weights=q) / n
    return x, isotonic_regression(mean, weights=n).x


def section(visits, dry):
    ref = {d: r for d, r in visits.items() if d[:4] < "2020"}
    later = {d: r for d, r in visits.items() if d[:4] >= "2020"}
    assert not set(ref) & set(later)
    eligible = all(
        len(rows) >= 6 and len({k[:4] for k in rows}) >= 2 for rows in (ref, later)
    )
    summary = dict(
        training=len(ref),
        testing=len(later),
        adequate=eligible,
        passing=False,
        record=visits,
    )
    if not eligible:
        return summary
    h, b, a = np.array([v["truth"] for v in ref.values()]).T
    model = Section.fit(h, b, a)
    control = Section.build([np.median(h - a / b)], [np.median(b)])
    smooth = [isotonic(h, x) for x in (b, a)]

    def predictions(level):
        p = model.predict(level)
        if p[1]:
            assert abs(model.level(p[1]) - level) < 1e-9
        return dict(
            fitted=p,
            rectangle=control.predict(level),
            monotone=[float(np.interp(level, *s)) for s in smooth],
        )

    for d, v in later.items():
        level = v["truth"][0]
        v.update(
            outside=bool(level < h.min() or level > h.max()),
            predictions=predictions(level),
        )
    for d in ref:
        assert "predictions" not in ref[d]
    portable = dict(
        z=model.heights.tolist(),
        width=model.widths.tolist(),
        area=model.capacity.tolist(),
    )
    summary.update(
        section=portable,
        limits=[float(min(h)), float(max(h))],
        outside=sum(v["outside"] for v in later.values()),
        dry_controls={
            t: dict(
                **predictions(level), outside=bool(level < h.min() or level > h.max())
            )
            for t, level in dry.items()
        },
        scores={},
    )
    ok = True
    for i, measure in enumerate(("width", "area")):
        pair = summary["scores"][measure] = {}
        diff = {}
        for arm in ("rectangle", "monotone", "fitted"):
            errors = np.array(
                [r["predictions"][arm][i] - r["truth"][i + 1] for r in later.values()]
            )
            diff[arm] = abs(errors)
            pair[arm] = dict(
                mae=float(abs(errors).mean()),
                relative=float(
                    np.mean(abs(errors) / [r["truth"][i + 1] for r in later.values()])
                ),
                bias=float(errors.mean()),
            )
        gains = pair["drop_best"] = {}
        ok &= pair["fitted"]["relative"] <= 0.2
        for key in ("rectangle", "monotone"):
            impact = diff[key] - diff["fitted"]
            gains[key] = float(impact.sum() - impact.max())
            ok &= impact.sum() > 0 and gains[key] > 0
    summary["passing"] = bool(ok)
    return summary


def run():
    sanity = checks()
    known = read(BASE / "budget.json")["days"]
    dry = {k: r["stage"] for k, r in known.items() if r["given_volume"] == 0.0}
    wet = {k: r for k, r in known.items() if r["given_volume"] > 0.0}
    assert len(dry) == 19 and len(wet) == 20
    report = dict(
        checks=sanity,
        source={k: digest(BASE / k) for k in ("budget.json", "capacity.json")},
        columns=["stage_m", "width_m", "area_m2"],
        dry_days=len(dry),
        positive_flow_dry=sum(known[d]["q"] > 0 for d in dry),
        missed_pixels_dry=sum(
            known[d]["methods"]["original"]["stage"]["qa"][3] for d in dry
        ),
        pixels_dry=sum(known[d]["methods"]["original"]["stage"]["qa"][0] for d in dry),
        wet_days=len(wet),
        positive_volume={},
        comparisons={},
    )
    for name in ("optical", "centered", "bounded"):
        shifts = [abs(r["methods"][name]["shift"]) for r in wet.values()]
        report["positive_volume"][name] = dict(
            exceeds=sum(v > 0.12 for v in shifts), maximum=max(shifts)
        )
    observations, _ = components()
    for region in ("near", "far", "all"):
        for quality in (False, True):
            case = region + ("_fair" if quality else "")
            report["comparisons"][case] = section(
                singles(observations, region, quality), dry
            )
    return report


if __name__ == "__main__":
    records = run()
    print({k: v for k, v in records.items() if k != "comparisons"})
    for key, row in records["comparisons"].items():
        print(key, row["training"], row["testing"], row["passing"], row.get("outside"))
        if row["adequate"]:
            print(
                {
                    k: {a: round(v["mae"], 2) for a, v in o.items() if a != "drop_best"}
                    for k, o in row["scores"].items()
                }
            )
            print(
                "dry",
                sum(t["fitted"][1] > 0 for t in row["dry_controls"].values()),
                "outside",
                sum(t["outside"] for t in row["dry_controls"].values()),
            )
    emit(records, "section")
