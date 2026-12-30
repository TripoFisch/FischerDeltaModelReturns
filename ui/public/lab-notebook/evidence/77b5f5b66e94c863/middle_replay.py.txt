"""Reopen each middle overpass only for testing the frozen interpolated states."""

from collections import defaultdict
import numpy as np
from outlet_sources import HERE, emit, read, sha
from middle_states import support
from shared_volume import volume_map, observe
from area_receipt import footprint
from score_exchange import screens, count
from optics216 import APRIL


def masks(g, day):
    if day in APRIL:
        return screens(g, day)
    choices = {}
    for k, (x, t) in observe(g, day).items():
        for name, labels in t.items():
            choices["direct" if k == "direct" else k + "_" + name] = (x, labels)
    assert len(choices) == 5
    return choices


def run():
    g, curve = support()
    projection = footprint(g)
    source = HERE / "middle_states.json"
    rows = read(source)["states"]
    candidates = defaultdict(dict)
    for r in rows:
        candidates[r["alpha"], r["middle"], r["screen"]][r["training"]] = r
    trials = []
    methods = ("volume", "elevation", "terrain_area", "pixel_count")
    for alpha in (0.5, 0.25, 0.75):
        threshold = volume_map(g, alpha, projection)
        for (fraction, day, mode), states in candidates.items():
            if fraction != alpha:
                continue
            assert set(states) == {0, 1}
            views = masks(g, day)
            results = {}
            for law in methods:
                volumes = [s["middle_m3"][law] for s in (states[0], states[1])]
                prediction = threshold < np.where(
                    g["fold"] == 0, volumes[1], volumes[0]
                )
                direct, observed = views["direct"]
                primary = count(direct, observed, prediction)
                halves = [
                    count(direct & (g["fold"] != phase), observed, prediction)
                    for phase in (0, 1)
                ]
                assert all(primary[k] == sum(x[k] for x in halves) for k in primary)
                other = {
                    name: count(valid, y, prediction)
                    for name, (valid, y) in views.items()
                    if name != "direct"
                }
                results[law] = dict(
                    direct=primary,
                    halves=halves,
                    alternative=other,
                    stage_m=[curve.level(v) for v in volumes],
                )
            reference = results["volume"]
            lower = all(
                reference["direct"]["wrong"] < results[law]["direct"]["wrong"]
                for law in methods[1:]
            )
            alternative = all(
                reference["alternative"][k]["wrong"]
                <= results[law]["alternative"][k]["wrong"]
                for law in methods[1:]
                for k in reference["alternative"]
            )
            split = all(
                reference["halves"][p]["wrong"] <= results[law]["halves"][p]["wrong"]
                for law in methods[1:]
                for p in (0, 1)
            )
            trials.append(
                dict(
                    alpha=alpha,
                    method=mode,
                    target=day,
                    results=results,
                    lower_mismatches=lower,
                    alternative_consistency=alternative,
                    spatial_consistency=split,
                )
            )
            print(
                alpha,
                day,
                mode,
                *(results[k]["direct"]["wrong"] for k in methods),
                lower,
                alternative,
                split,
            )
    emit(
        dict(
            tests=trials,
            states_sha256=sha(source),
            transfer=all(
                r["lower_mismatches"]
                and r["alternative_consistency"]
                and r["spatial_consistency"]
                for r in trials
                if r["alpha"] == 0.5 and r["method"] == "direct"
            ),
        ),
        "middle_scores",
    )


if __name__ == "__main__":
    run()
