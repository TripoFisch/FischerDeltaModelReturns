"""Land-screened surface diagnostics. Build predictions without any target image."""

import hashlib
from functools import lru_cache
import numpy as np
from field_sources import HERE, PREVIOUS, read, sha, emit
from rice_budget import rice, anchor
from pixels import cases
from channel_grid import Placement
from activation import train
from transfer import PRIMARY as EARLIER
from footprint import sample

PRIMARY = "pan"
REFERENCE = "graph"
ENERGY = (
    "instant",
    "closed",
    "linear",
    "gravity",
    "pan",
    "thermal",
    "rain",
    "deep",
    "lower",
    "upper",
)


@lru_cache(maxsize=1)
def geometry():
    place = Placement()
    zones = place.scene.masks
    flat = np.abs(sample()["median"] - 3.89) < 0.005
    land = zones["reach"] & ~zones["corridor"] & flat
    comparison = {
        "reach": zones["reach"],
        "away": zones["reach"] & ~zones["corridor"] & ~anchor(),
        "anchor": zones["reach"] & ~zones["corridor"] & anchor(),
    }
    assert np.array_equal(
        comparison["anchor"] | comparison["away"] | zones["corridor"],
        comparison["reach"],
    )
    return place, land, comparison


@lru_cache(maxsize=4)
def state(omit):
    rows = cases("first")
    return train(geometry()[0], {d: v for d, v in rows.items() if d[:4] != omit}, omit)


def references(day, entry):
    # Same one-vote rule as the earlier transfer, recomputed against the pinned checks.
    assert EARLIER == "contact1"
    place = geometry()[0]
    st = state(day[:4] if day[:4] < "2020" else "none")
    base, _, _ = place.models(day, entry)
    active = st["grid"].kept
    coarse = base["contact"]
    visible = coarse[active]
    c = st["fit"].costs(entry["stage"])
    scores = (c[0] + 1 * visible, c[1] + 1 * (~visible), c[2])
    refined = st["grid"].solve(*scores, 0.5)
    return dict(
        graph=np.where(active, refined, coarse), terrain=base["terrain"], contact=coarse
    )


def predict(day, input0, budget, planting):
    def fraction(name):
        row = budget["energy"][name]
        return float(row["lower"]) if budget["below"] and row["resolved"] else 0.0

    assert budget["stage"] == input0["stage"]
    models = references(day, input0)
    baseline = models[REFERENCE]
    layout, land, zones = geometry()
    assert not (layout.scene.masks["corridor"] & land).any()
    prior, repeat = rice(int(day[:4]))
    if int(day[:4]) <= 2020:
        assert not prior.any()

    def add(name, gate, value):
        # Existing water and the hydraulic channel are immutable.
        assert np.isfinite(value) and 0.0 <= value <= 1.0
        new = np.where(land & gate & ~baseline, value, baseline).astype(float)
        assert not (new < baseline).any() and (new[~land] == baseline[~land]).all()
        if not budget["below"]:
            assert np.array_equal(new, baseline)
        models[name] = new

    for mode in ENERGY:
        add(mode, repeat, fraction(mode))
    basic = fraction("pan")
    add("any_rice", prior, basic)
    add("all_shelf", land, basic)
    issued = planting["match"].get(day)
    if issued:
        assert issued < day
        stats = planting["releases"][issued]["rows"]
        percent = stats["Planted"]["current"] / 100.0
        younger = percent - stats["Emerged"]["current"] / 100.0
    else:
        percent = younger = 0.0
    if not budget["below"]:
        percent = younger = 0.0
    assert 0 <= younger <= percent <= 1.0
    add("planting", repeat, younger)
    add("started", repeat, percent)
    add("calendar", repeat, 1.0 if day[5:7] == "05" and budget["below"] else 0.0)
    add("joint", repeat, basic + (1.0 - basic) * younger)
    add("joint_any", prior, basic + (1.0 - basic) * younger)
    add("static_rice", repeat, float(budget["below"]))
    return models


def digest_maps(options):
    return {
        k: hashlib.sha256(np.ascontiguousarray(m, dtype="<f8").tobytes()).hexdigest()
        for k, m in options.items()
    }


def expected():
    target = read(HERE / "targets.json")["dates"]
    return {d: dict(stage=v["stage"], discharge=v["flow"]) for d, v in target.items()}


def predictions():
    budgets = read(HERE / "balance.json")["days"]
    planting = read(HERE / "planting.json")
    for day, data in expected().items():
        assert day[:4] >= "2020" and budgets[day]["period"] == "later"
        options = predict(day, data, budgets[day], planting)
        yield day, options


def run():
    records = {}
    for day, options in predictions():
        original = options[REFERENCE]
        records[day] = dict(
            sha256=digest_maps(options),
            wet={
                k: int(((v > 0.5) & geometry()[2]["reach"]).sum())
                for k, v in options.items()
            },
            added={
                k: round(float((v.astype(float) - original).sum()), 6)
                for k, v in options.items()
                if k not in ("terrain", "contact")
            },
        )
    return dict(
        primary=PRIMARY,
        baseline=REFERENCE,
        budget=sha(HERE / "balance.json"),
        agriculture=sha(HERE / "planting.json"),
        previous=sha(PREVIOUS / "checks.json"),
        forecasts=False,
        dates=records,
    )


if __name__ == "__main__":
    result = run()
    print(len(result["dates"]))
    for d, r in result["dates"].items():
        if max(r["added"].values()) > 0:
            print(d, r["added"]["pan"], r["added"]["joint"], r["added"]["planting"])
    emit(result, "masks")
