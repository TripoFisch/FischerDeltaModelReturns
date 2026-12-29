"""Score exact station support without writing inside any earlier experiment."""

from pathlib import Path
from unittest.mock import patch

import bay_scores as prior
import numpy as np

from history import DIRECT, WORK, digest, frozen, modes, read, save
from rims_modes import EPOCHS, NAMES, PAIRED

levels = prior.levels
meter = prior.meter


def inputs(epoch):
    earlier = read(modes.shoal_modes.PRISM / f"budget-{epoch}.json")["variants"]
    lock = frozen("tides")
    values = {}
    for k in modes.PRIOR + NAMES:
        if k in modes.PRIOR:
            row = earlier[k]
            path = modes.shoal_modes.PRISM / row["file"]
        else:
            row = read(f"trial-{epoch}-{k}.json")
            assert row["lock"] == lock
            if not row["admissible"]:
                continue
            path = Path(row["file"])
        assert digest(path) == row["sha256"]
        values[k] = dict(np.load(path))
        assert values[k]["supported"].all()
        if k in NAMES:
            assert values[k]["close"].all()
    assert "native" in values
    return values


def sites(y):
    initial = levels.paired

    def add(observed, models, stations, shared=False):
        record = initial(observed, models, stations, shared)
        for name, base in PAIRED.items():
            if name in models:
                record["decisions"][name + "_vs_" + base] = prior.comparison(
                    record["bands"], name, base
                )
        return record

    with patch.object(levels, "paired", add):
        formal = prior.water(y)
    trial = read(f"levels-{y}.json")
    strict = trial["native_strict_stations"]
    old = read(DIRECT / f"levels-{y}.json")
    assert strict == old["native_strict_stations"]
    assert trial["dates"] == old["dates"] and trial["inputs"] == old["inputs"]
    for band in levels.BINS:
        a, b = (x["principal"]["bands"][band]["metrics"] for x in (trial, old))
        assert a["stations"] == b["stations"]
        np.testing.assert_allclose(
            a["models"]["native"]["rmse"],
            b["models"]["native"]["rmse"],
            rtol=0,
            atol=1.0e-10,
        )
    for model, item in formal.items():
        for base in ["published"] + ([PAIRED[model]] if model in PAIRED else []):
            item[base] = prior.acceptance(trial, model + "_vs_" + base, strict)
    return formal


def currents(y):
    result = prior.currents(y)
    for site, table in result.items():
        if "failure" in table:
            continue
        name = f"vector-{y}-{site}.json"
        scored = read(name)
        old = read(DIRECT / name)
        assert old["1"] == scored["1"] and old["5"] == scored["5"]
        for b, measure in old["history"].items():
            other = scored["history"][b]
            assert measure["pairs"] == other["pairs"]
            if "models" in measure:
                np.testing.assert_allclose(
                    other["models"]["native"]["rmse"],
                    measure["models"]["native"]["rmse"],
                    rtol=0,
                    atol=1.0e-10,
                )
        for model, base in PAIRED.items():
            if model in table:
                table[model][base] = meter.summary(model, base, scored)
    return result


def main():
    mark = frozen("tides")
    chosen = {y: list(inputs(y)) for y in EPOCHS}
    result = {"lock": mark, "eligible": chosen, "water": {}, "currents": {}}
    assert not Path("formal.json").exists()
    assert not list(WORK.glob("observed-*.npz"))
    registry = modes.shoal_modes.geometry()
    with (
        patch.object(prior, "cases", inputs),
        patch.object(prior, "SETTINGS", dict.fromkeys(NAMES)),
        patch.object(prior.prism_modes, "registry", return_value=registry),
        patch.object(levels, "registry", return_value=registry),
        patch.object(meter, "registry", return_value=registry),
        patch.object(levels, "transfers", inputs),
        patch.object(meter, "STORE", WORK),
        patch.object(prior.prism_sums, "STORE", WORK),
    ):
        assert prior.prism_sums.STORE == meter.STORE == WORK and WORK.name == "rims"
        for year in (2023, 2024, 2021):
            result["water"][year] = sites(year)
        for year in (2023, 2024):
            result["currents"][year] = currents(year)
        prior.prism_sums.main()
    save("formal", result)


if __name__ == "__main__":
    main()
