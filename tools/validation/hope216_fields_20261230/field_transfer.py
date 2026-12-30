"""Transfer the frozen water balance to the untouched moderate-flow dates."""

from field_sources import HERE, emit, read, sha
from field_lock import frozen
from field_model import predictions, digest_maps, PRIMARY, REFERENCE
from field_scores import compared, summarize, display
from field_images import cases
from spatialpolicy import options, levels
from waterdays import forcing, SHELF
from datetime import date


def prepared():
    a = read(HERE / "masks.json")["dates"]
    b = read(HERE / "spatial.json")["later"]
    forecasts = {}
    antecedent = {}
    for day, base in predictions():
        assert a[day]["sha256"] == digest_maps(base)
        more, _ = options(day, base)
        assert b[day]["sha256"] == digest_maps(more)
        assert all((base[k] == more[k]).all() for k in base.keys() & more.keys())
        combined = forecasts[day] = dict(base, **more)
        episodes = [
            v
            for v in forcing(day, *levels())
            if v.crest is not None and v.crest >= SHELF + 0.12
        ]
        antecedent[day] = dict(
            last_high=str(date.fromordinal(episodes[-1].day)) if episodes else None,
            active=[k for k, x in combined.items() if (x != combined[REFERENCE]).any()],
        )
    assert set(forecasts) == set(a) == set(b)
    return forecasts, antecedent


def rates(marker, ref):
    n, w, a, b = marker["counts"]
    assert [n, w] == ref["counts"][:2]
    return dict(
        over=a - ref["counts"][2],
        miss=b - ref["counts"][3],
        binary=marker["gain"],
        fractional=marker["fractional_gain"],
    )


def gates(data, history):
    totals = summarize(data)
    early = {d: r for d, r in data.items() if d[:4] < "2023"}
    earlier = summarize(early) if early else {}
    audit = {}
    for method in totals["reach_green_nir"]:
        tests = {}
        added = [d for d in data if method in history[d]["active"]]
        # Distinct episodes require separate years with observed high stage and
        # changed predictions during recession. No proof of inundation on farms.
        years = sorted({d[:4] for d in added if history[d]["last_high"]})
        tests["dates"] = len(data) >= 8 and len({d[:4] for d in data}) >= 2
        tests["episodes"] = len(years) >= 2
        previous = {}
        for band in ("green_nir", "green_swir"):
            reach = "reach_" + band
            area = totals[reach]
            hit = area[method]
            delta = rates(hit, area[REFERENCE])
            tests[band + "_pooled"] = delta["binary"] > 0 and delta["fractional"] > 0
            tests[band + "_drop"] = hit["drop_gain"] > 0 and hit["drop_fractional"] > 0
            tests[band + "_paired"] = delta["over"] <= 0 and delta["miss"] <= 0
            other = totals["away_" + band][method]
            tests[band + "_elsewhere"] = (
                bool(other) and other["gain"] > 0 and other["fractional_gain"] > 0
            )
            mark = earlier.get(reach, {})
            before = previous[band] = (
                rates(mark[method], mark[REFERENCE]) if mark.get(method) else None
            )
            tests[band + "_previous"] = (
                bool(before)
                and before["binary"] >= 0
                and before["fractional"] >= 0
                and before["over"] <= 0
                and before["miss"] <= 0
            )
        audit[method] = dict(
            pass_all=all(tests.values()),
            requirements=tests,
            active=added,
            high_years=years,
            early=previous,
        )
    return totals, audit


def run():
    lock = frozen()
    models, history = prepared()
    # Only after every individual mask has matched its receipt.
    scenes = cases()
    days = {}
    assert set(scenes) <= set(models)
    for d, r in scenes.items():
        assert r["stage"] == read(HERE / "targets.json")["dates"][d]["stage"]
        days[d] = compared(r, models[d])
    totals, tests = gates(days, history) if days else ({}, {})
    return dict(
        lock=lock,
        observations=sha(HERE / "support.json"),
        history=history,
        primary=PRIMARY,
        reference=REFERENCE,
        days=days,
        totals=totals,
        gates=tests,
        columns=["false wet", "missed wet", "sum squared fractional error"],
    )


if __name__ == "__main__":
    r = run()
    if r["days"]:
        display(r)
        print("passed", [k for k, v in r["gates"].items() if v["pass_all"]])
    emit(r, "transfer")
