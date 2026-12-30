"""Use only prior image pairs on old calibration cells to infer a camera shift."""

import numpy as np
from rebank_inputs import (
    HERE,
    sha,
    read,
    emit,
    grid,
    scene,
    label,
    hydrology,
    counter,
    INITIAL,
    pins,
)
from fields import geometry
from frame import tile
from forward import fit

NAMES = ("center", "west", "east", "south", "north")
OPPOSITE = {
    "center": "center",
    "west": "east",
    "east": "west",
    "south": "north",
    "north": "south",
}


def images(project, bed, head):
    base, shift = project(bed, head)
    frames = dict(zip(NAMES, [base["vote"], *shift], strict=True))
    assert np.allclose(
        np.mean([frames["center"], np.mean(shift, axis=0)], axis=0), base["symmetric"]
    )
    return frames, base["symmetric"]


def registration(frames, allowed, water):
    n = int(allowed.sum())
    if n < 100:
        return dict(coverage=n, chosen="center", ties=[], loss={})
    score = {
        k: float(np.mean((frames[k][allowed].astype(float) - water[allowed]) ** 2))
        for k in NAMES
    }
    best = min(score.values())
    ties = [k for k in NAMES if score[k] <= best + 1.0e-14]
    return dict(coverage=n, chosen=ties[0], ties=ties, loss=score)


def choices(older, recent):
    pick = recent["chosen"]
    both = (
        pick
        if pick == older["chosen"] and len(older["ties"]) == len(recent["ties"]) == 1
        else "center"
    )
    return dict(prior=pick, adverse=OPPOSITE[pick], consistent=both)


def controls():
    y, x = np.indices((20, 22))
    wet = (x < y) & (x > 2) & (y < 16)
    bank = dict(
        zip(
            NAMES,
            [
                np.roll(wet, (dy, dx), axis=(0, 1)).astype(float)
                for dy, dx in [(0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)]
            ],
            strict=True,
        )
    )
    use = np.ones_like(wet)
    for k in NAMES:
        assert registration(bank, use, bank[k])["chosen"] == k
    assert registration(bank, ~use, bank["west"])["chosen"] == "center"
    assert registration(dict.fromkeys(NAMES, wet), use, wet)["chosen"] == "center"
    older = registration(bank, use, bank["west"])
    assert choices(older, older) == dict(
        prior="west", adverse="east", consistent="west"
    )
    assert (
        choices(older, registration(bank, use, bank["south"]))["consistent"] == "center"
    )
    return dict(
        unchanged=True, directions=4, insufficient=True, ties=True, consistency=True
    )


def evaluate(table, method):
    failed = []
    for rate, rows in table.items():
        for day, all_views in rows.items():
            x = all_views[method]
            for control in ("center", "symmetric"):
                y = all_views[control]
                a = x["total"]
                b = y["total"]
                if day.endswith("05-08"):
                    ok = a["wrong"] <= b["wrong"] and a["square"] <= b["square"]
                else:
                    ok = a["wrong"] < b["wrong"] and a["square"] < b["square"]
                if not ok:
                    failed.append([rate, day, control, "total"])
                for stat in ("false", "missed"):
                    if a[stat] > b[stat]:
                        failed.append([rate, day, control, stat])
                if x["fringe"]["wrong"] > y["fringe"]["wrong"]:
                    failed.append([rate, day, control, "margin"])
    return dict(passes=not failed, exceptions=failed)


def run():
    tests = controls()
    previous = read(HERE / "baseline.json")
    use, fold, groups, dry, project, texture, curve = grid()
    steps = hydrology(curve)
    assert previous["steps"] == steps and previous["receipts"] == INITIAL
    bed = geometry()[1][0]
    results = {}
    selected = []
    for step in steps:
        older = step["first"]
        recent = step["issue"]
        target = step["target"]
        phase = step["training"]
        assert older < recent < target
        known = [np.where(tile == phase, label(t), -1) for t in (older, recent)]
        h0, h1, _ = fit(bed, *known, phase)
        assert abs(sum(curve.volumes(h1)) - step["initial_m3"]) < 1.0e-5
        observations = []
        for before, head in [(older, h0), (recent, h1)]:
            ok, water = scene(before)
            mask = (ok & dry)[use] & (fold == phase)
            bank, _ = images(project, texture, head)
            observations.append(registration(bank, mask, water[use]))
        inference = choices(*observations)
        frames, symmetric = images(project, texture, step["h"])
        forecasts = {k: frames[v] for k, v in inference.items()}
        forecasts.update(center=frames["center"], symmetric=symmetric)
        changes = {
            k: float((v - frames["center"]).sum()) * 900.0 for k, v in forecasts.items()
        }
        selected.append(
            dict(
                earlier=observations[0],
                issue=observations[1],
                assumed=inference,
                difference_m2=changes,
                rate=step["rate"],
                training=phase,
                target=target,
            )
        )
        # No target field participates in picking the displacement.
        coverage, seen = scene(target)
        mask = (dry & coverage)[use] & (fold != phase)
        folder = results.setdefault(step["rate"], {}).setdefault(target, {})
        for name, v in forecasts.items():
            counter(mask, seen[use], v, groups, folder.setdefault(name, {}))
    for rate, days in results.items():
        for day, x in days.items():
            for k, v in [("center", "vote"), ("symmetric", "symmetric")]:
                assert x[k] == previous["scores"][rate][day][v]["mapped"]
    assert pins() == INITIAL
    return dict(
        scores=results,
        selected=selected,
        controls=tests,
        baseline=sha(HERE / "baseline.json"),
        gates={k: evaluate(results, k) for k in ("prior", "adverse", "consistent")},
    )


if __name__ == "__main__":
    out = run()
    print(
        [
            (k["target"], k["training"], k["earlier"]["chosen"], k["issue"]["chosen"])
            for k in out["selected"]
            if k["rate"] == "jones"
        ]
    )
    for mode, days in out["scores"].items():
        for d, t in days.items():
            print(
                mode,
                d,
                [
                    (k, x["total"]["wrong"], round(x["total"]["square"]))
                    for k, x in t.items()
                ],
            )
    emit(out, "registration")
