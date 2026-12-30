"""Evaluate additional 2024 forecasts on the identical hourly support."""

import json

import numpy as np
from season import NAMES, ROLE, fingerprint, load
from transfer import METHODS, run, test


def inputs(root):
    source = root / "historical.npz"
    assert fingerprint(source) == load(root / "season.json")["array"]
    with np.load(source) as data:
        return dict(data)


def ends(root):
    return tuple([NAMES.index(k) for k in stations] for stations in ROLE.values())


def save(root, label, controls, variants, details):
    assert set(controls).isdisjoint(variants)
    for new in variants.values():
        local = controls["confidence"]
        assert np.array_equal(np.isfinite(local), np.isfinite(new))
        np.testing.assert_array_equal(new[..., :24], local[..., :24])
    output = root / (label + ".npz")
    np.savez(output, **controls, **variants)
    meta = load(root / "season.json")
    meta["based_on"] = meta["array"]
    meta.update(array=fingerprint(output), diagnostics=details)
    (root / (label + "-inputs.json")).write_text(
        json.dumps(meta, allow_nan=False) + "\n"
    )
    run(
        root,
        names=(*METHODS, *variants),
        source=label,
        metadata=label + "-inputs",
        label=label,
    )
    table = load(root / (label + ".json"))
    for group, r in table["results"].items():
        for method in variants:
            alias = {
                b: {**values, "pooled_confidence": values[method]}
                for b, values in r["metrics"].items()
            }
            r["checks"][method] = test(alias, "pooled_confidence")
            print(group, method, r["checks"][method])
    (root / (label + ".json")).write_text(
        json.dumps(table, indent=2, allow_nan=False) + "\n"
    )
