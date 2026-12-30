"""Parallel sediment classes in units per unit mass fraction."""

import json
from pathlib import Path
import sys
import numpy as np
from aging import run, SMALL, LARGE, SPEEDS, PAIRS


def combine(a, b):
    return SMALL * a + LARGE * b


def merge(folder, date, key, pair):
    paths = [folder / (date + "-" + k) for k in pair]
    a, b = [json.loads(p.with_suffix(".json").read_bytes()) for p in paths]
    assert (
        a["issue"] == b["issue"]
        and a["source"] == b["source"]
        and a["water"] == b["water"]
    )
    target = folder / (date + "-" + key)
    with (
        np.load(paths[0].with_suffix(".npz")) as x,
        np.load(paths[1].with_suffix(".npz")) as y,
    ):
        for k in ("times", "sites"):
            np.testing.assert_array_equal(x[k], y[k])
        np.savez(
            target.with_suffix(".npz"),
            times=x["times"],
            sites=x["sites"],
            ssc=combine(x["ssc"].astype(float), y["ssc"].astype(float)),
        )

    def weighted(section, k):
        return combine(a[section][k], b[section][k])

    keys = (
        "mass_start",
        "mass_end",
        "in",
        "out",
        "exchange",
        "deposited_kg",
        "eroded_kg",
        "bed_kg",
    )
    c = {k: weighted("closure", k) for k in keys}
    c["unaccounted"] = (
        c["mass_start"] + c["in"] + c["exchange"] - c["out"] - c["mass_end"]
    )
    c["relative_error"] = abs(c["unaccounted"]) / (c["mass_start"] + c["in"])
    assert c["relative_error"] < 1e-7
    local = {k: weighted("local", k) for k in a["local"]}
    assert abs(local["error_kg"]) < 1e-5
    item = {k: a[k] for k in ("date", "issue", "water", "source")}
    item.update(
        mode=key,
        classes=dict(zip(pair, [SMALL, LARGE], strict=True)),
        closure=c,
        local=local,
    )
    target.with_suffix(".json").write_text(json.dumps(item, indent=2) + "\n")


if __name__ == "__main__":
    w, folder = map(Path, sys.argv[1:3])
    date = sys.argv[3]
    if sys.argv[4:] != ["merge"]:
        run(w, folder, date, tuple(SPEEDS))
    for label, pair in PAIRS.items():
        merge(folder, date, label, pair)
