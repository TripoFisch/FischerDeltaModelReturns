"""Would a hypothetical bank shape still fit if no extra water were supplied?"""

import numpy as np
from archives import BASE, digest, read, emit
from series import training
from spatial import survey
from shapes import fit_cut
from geometry216 import relief
from activation216 import upscale
from banks216 import majority, score
from budget_core import centered, Volume, checks

ARMS = ("optical", "centered", "bounded")


def solve(stages, known, old, site, zone, year):
    model = fit_cut(known, year)["surface"]
    surface = old.bed.copy()
    pivot = np.zeros(site["core"].shape)
    pivot[site["core"]] = model.preference
    target = upscale(pivot)[zone]
    bed = old.bed[zone]
    forms = dict(
        optical=target,
        centered=centered(bed, target),
        bounded=centered(bed, target, 0.12),
    )
    curves = {}
    for name, values in forms.items():
        surface[zone] = values
        assert np.array_equal(surface[~zone], old.bed[~zone])
        curves[name] = Volume.make(surface, site["channel"], site["barrier"], 100.0)
    threshold = max(v.law.elevations[-1] for v in (old, *curves.values())) + 1.0
    diagnostics = {}
    for arm, curve in curves.items():
        assert np.array_equal(np.isfinite(curve.entrance), np.isfinite(old.entrance))
        changed = curve.entrance != old.entrance
        diagnostics[arm] = dict(
            raw_volume_delta=float((old.bed[zone] - curve.bed[zone]).sum() * 100.0),
            high_stage=float(threshold),
            high_volume_delta=curve.water(threshold) - old.water(threshold),
            different_inside=int((changed & zone).sum()),
            different_outside=int((changed & ~zone).sum()),
            min_height=float(np.min(curve.bed[zone])),
            max_height=float(np.max(curve.bed[zone])),
        )
        if arm != "optical":
            assert abs(diagnostics[arm]["raw_volume_delta"]) < 1e-5
    results = {}
    prev = {}
    for day, r in sorted(stages.items(), key=lambda x: x[1]["stage"]):
        h, q = r["stage"], r["discharge"]
        available = old.water(h)
        row = results[day] = dict(q=q, stage=h, given_volume=available, methods={})
        for arm, curve in dict(original=old, **curves).items():
            level, residual = curve.match(available)
            m = row["methods"][arm] = dict(
                required_volume_change=curve.water(h) - available,
                solved_level=level,
                residual=residual,
                shift=level - h,
            )
            if available > 0.0 and arm == "original":
                assert abs(level - h) < 1e-8
            for mode, stage in [("stage", h), ("volume", level)]:
                mask = majority(curve.entrance < stage)
                key = (arm, mode)
                if key in prev:
                    assert not np.any(prev[key] & ~mask)
                prev[key] = mask
                m[mode] = {
                    op: score(*r[op], mask)[:5] for op in ("qa", "spectral") if op in r
                }
    return diagnostics, results


def run():
    fields = checks()
    data = training()
    site = survey()
    old = Volume.make(relief()["median"], site["channel"], site["barrier"], 100.0)
    assert np.array_equal(old.entrance, site["z"])
    zone = upscale(site["core"]) & ~site["channel"] & ~site["barrier"]
    assert zone.any()
    prior = read(BASE / "allocation.json")
    days = {}
    references = {}
    for year in sorted(set(d[:4] for d in data)):
        select = {d: r for d, r in data.items() if d[:4] == year}
        ref = {d: r for d, r in data.items() if d[:4] != year}
        references[year], pred = solve(select, ref, old, site, zone, year)
        days.update(pred)
    highest_error = max(
        m["residual"] for d, r in days.items() for m in r["methods"].values()
    )
    verdict = {}
    for name in ARMS:
        high = [g[name]["high_volume_delta"] for g in references.values()]
        changes = [r["methods"][name]["shift"] for r in days.values()]
        annual = dict(minimum=min(high), maximum=max(high))
        methods = verdict[name] = dict(
            volume_extremes=annual,
            exceeds=sum(abs(v) > 0.12 for v in changes),
            max_level_change=max(map(abs, changes)),
            scores={},
        )
        passable = max(map(abs, high)) <= 1.0e-5 and not methods["exceeds"]
        for group in ("all", "moderate", "low", "high", *references):
            sample = {
                d: r
                for d, r in days.items()
                if d[:4] == group
                or group == "all"
                or (group == "moderate" and 50 <= r["q"] <= 500)
                or (group == "low" and r["q"] < 50)
                or (group == "high" and r["q"] > 100)
            }
            item = methods["scores"][group] = {}
            for label in ("qa", "spectral"):
                rows = {
                    d: r["methods"]
                    for d, r in sample.items()
                    if label in r["methods"]["original"]["stage"]
                }
                if not rows:
                    continue
                base = sum(v["original"]["stage"][label][4] for v in rows.values())
                alt = sum(
                    sum(prior["dates"][d]["errors"][label]["mistakes"]["switch_block"])
                    for d in rows
                )
                assert base == sum(
                    sum(prior["dates"][d]["errors"][label]["mistakes"]["original"])
                    for d in rows
                )
                summary = item[label] = dict(n=len(rows), original=base, switch=alt)
                for mode in ("stage", "volume"):
                    n = summary[mode] = sum(
                        v[name][mode][label][4] for v in rows.values()
                    )
                    if group == "all":
                        passable &= n < min(base, alt)
                    if group == "high":
                        passable &= n <= min(base, alt)
        methods["pass"] = passable
    return dict(
        ledger=digest(BASE / "allocation.json"),
        checks=fields,
        altered_area_m2=int(zone.sum()) * 100,
        clearance=highest_error,
        folds=references,
        columns=["valid", "wet", "false_wet", "false_dry", "wrong"],
        totals=verdict,
        days=days,
    )


if __name__ == "__main__":
    result = run()
    print(result["altered_area_m2"], result["clearance"])
    for key, row in result["totals"].items():
        print(
            key,
            row["pass"],
            row["volume_extremes"],
            row["exceeds"],
            row["max_level_change"],
        )
        for period in ("all", "high", "moderate"):
            print(period, row["scores"][period])
    emit(result, "budget")
