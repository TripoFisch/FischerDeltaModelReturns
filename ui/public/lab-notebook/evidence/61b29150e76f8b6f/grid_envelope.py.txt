"""Keep patches beyond the smaller survey explicit during ownership checks."""

from pathlib import Path
from unittest.mock import patch

import shapely as sh

import region_inputs as geo


def on_grid(terrain, tags):
    g = geo.survey.EXTENDED
    window = geo.tx(sh.box(g.west, g.south, g.east, g.north), geo.DWR)
    valid = {}
    totals = {}
    for key, poly in terrain.items():
        overlap = poly.intersection(window)
        omitted = poly.difference(window)
        assert abs(overlap.area + omitted.area - poly.area) < 0.1
        totals[key] = {"in_grid_m2": overlap.area, "outside_grid_m2": omitted.area}
        if overlap.area > 0.0:
            valid[key] = overlap
    return valid, totals


def run():
    assert not Path("ownership.json").exists()
    identity = geo.lock("bounds")
    base = geo.trace

    def safe(terrain, tags):
        valid, summary = on_grid(terrain, tags)
        # The earlier trace reader still checks input files for an empty domain.
        result = base(valid, tags)
        for name, items in summary.items():
            if name not in result:
                result[name] = {
                    "pixels": 0,
                    "counts": {},
                    "unsupported": "outside survey",
                }
            result[name].update(items)
            assert result[name]["pixels"] == sum(result[name]["counts"].values())
        tags.update(
            bounds_lock=identity,
            stopped_first="region_inputs.py line 241, negative dimensions on an absent survey intersection",
        )
        return result

    with patch.object(geo, "trace", safe):
        geo.main()


if __name__ == "__main__":
    run()
