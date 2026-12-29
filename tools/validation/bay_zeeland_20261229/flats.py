"""A positive bottom area for native pool tables, with identical water volume."""

from copy import deepcopy
from functools import lru_cache
from unittest.mock import patch

import branches
from corridors import A
from profiled import volume
from trials import suite


@lru_cache(maxsize=12)
def positive(key, cut, spacing):
    channels, base = original(key, cut, spacing)
    pools = deepcopy(base)
    for p in pools:
        s = p["shape"]
        first, second = s["z"][:2]
        assert s["w"][0] == 0 and s["w"][1] > 0.0 and second < -3.0
        s["z"] = [0.5 * (first + second), *s["z"][2:]]
        s["w"] = s["w"][1:]
        s["p"] = s["p"][1:]
        p["bed"] = s["z"][0]
    for h in [-1.5, 0.0, 1.5]:
        a = volume(channels, base, h)
        b = volume(channels, pools, h)
        assert max(abs(x - b[k]) for k, x in a.items()) < 1.0e-4
    return channels, pools


original = branches.scenario


def run(period, series, step, gate, change):
    with patch.object(branches, "scenario", positive):
        return branches.run(period, series, step, gate, change)


if __name__ == "__main__":
    for name in A["layouts"]:
        tests = {k: v for k, v in branches.tests(name, 1500).items() if v[1]}
        suite(
            name + "wet", tests, runner=run, gates=("current", "geometry", "effective")
        )
