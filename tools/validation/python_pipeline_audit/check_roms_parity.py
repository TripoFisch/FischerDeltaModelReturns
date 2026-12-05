"""Compare finite ROMS input outputs with saved pre-audit source, offline."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path, help="folder holding grid.py and fields.py from the baseline commit")
    args = parser.parse_args()
    from fdmr_plugins.roms import fields, grid

    before_grid = load("fdmr_plugins.roms.audit_before_grid", args.before / "grid.py")
    before_fields = load("fdmr_plugins.roms.audit_before_fields", args.before / "fields.py")
    before_fields.to_rho = before_grid.to_rho
    random = np.random.default_rng(373)
    count = 0
    outputs = hashlib.sha256()
    for transform in (1, 2):
        for angle in (0, np.pi / 2, -0.3, 1.4):
            for masked in (False, True):
                for upper in (None, 20.):
                    shape, levels = (6, 7), 10
                    mask = np.ones(shape, bool)
                    if masked:
                        mask[1, 2] = False
                    mask_u = np.ones((6, 8), bool)
                    mask_v = np.ones((7, 7), bool)
                    mask_u[:, 1:] &= mask
                    mask_u[:, :-1] &= mask
                    mask_v[1:] &= mask
                    mask_v[:-1] &= mask
                    sigma = np.linspace(-1, 0, levels + 1)
                    g = grid.Grid((0, 6), (0, 7), np.zeros(shape), np.zeros(shape),
                                  random.uniform(30, 200, shape), mask, np.full(shape, angle),
                                  mask_u, mask_v, sigma, sigma.copy(), 10., transform)
                    raw = {"zeta": np.where(mask, random.uniform(-1, 1, shape), np.nan)[None],
                           "u": np.where(mask_u, random.uniform(-1, 1, (1, levels, 6, 8)), np.nan),
                           "v": np.where(mask_v, random.uniform(-1, 1, (1, levels, 7, 7)), np.nan),
                           "temp": random.uniform(5, 20, (1, levels, *shape)),
                           "salt": random.uniform(0, 35, (1, levels, *shape))}
                    options = {"bounds": np.array([0., .2, .6, 1.]), "upper_m": upper, "surface_m": 1.}
                    old, new = before_fields.box(g, raw, **options), fields.box(g, raw, **options)
                    assert old.keys() == new.keys()
                    for key in old:
                        np.testing.assert_array_equal(old[key], new[key], err_msg=key)
                        outputs.update(new[key].tobytes())
                    count += 1
    print(json.dumps({"cases": count, "exact_equal_including_nan_masks": True,
                      "output_sha256": outputs.hexdigest(),
                      "source_sha256": {name: hashlib.sha256(Path(path).read_bytes()).hexdigest() for name, path in
                                        {"before_grid": args.before / "grid.py", "before_fields": args.before / "fields.py",
                                         "after_grid": grid.__file__, "after_fields": fields.__file__}.items()}}, indent=2))


if __name__ == "__main__":
    main()
