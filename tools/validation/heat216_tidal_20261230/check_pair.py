"""Clock and fallback checks. Pass --archive for the authorized paired replays."""

import sys
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_shadow import sample
from paired_point import Scenario, pair
from thermal_point import Unsupported


def cases():
    c, r, z = sample()
    a = Scenario(c, r, tuple(z))
    b = Scenario(
        c,
        replace(r, water_c=r.water_c - 1, net_w_m2=r.net_w_m2 - 100),
        tuple(replace(d, change_c=-d.change_c) for d in z),
    )
    return a, b


class WeatherPair(unittest.TestCase):
    def test_mean_on_same_weather(self):
        a, b = cases()
        p = pair(a, b)
        self.assertFalse(p.issued)
        np.testing.assert_allclose(p.matched_water_c, 16.5)
        np.testing.assert_array_equal(
            p.temperature_c,
            0.5 * (p.regional.temperature_c + p.difference.temperature_c),
        )
        np.testing.assert_array_equal(
            p.temperature_c, pair(a, replace(b, sources=b.sources[::-1])).temperature_c
        )

    def test_missing_or_late(self):
        a, b = cases()
        for u in (
            None,
            replace(b, reach=replace(b.reach, solar_w_m2=None)),
            replace(b, clock=replace(b.clock, weather_cycle=None)),
            replace(b, clock=replace(b.clock, weather_published=b.clock.issue)),
            replace(b, clock=replace(b.clock, input_received=b.clock.issue + 1)),
        ):
            with self.assertRaises(Unsupported):
                pair(a, u, allow_unverified_archive=True)

    def test_mismatched_physics_and_history(self):
        a, b = cases()
        for u in (
            replace(b, reach=replace(b.reach, volume_m3=b.reach.volume_m3 + 1)),
            replace(
                b, reach=replace(b.reach, observations_c=b.reach.observations_c + 1)
            ),
            replace(b, clock=replace(b.clock, valid_through=b.clock.valid_through + 1)),
            replace(b, sources=b.sources[:-1]),
        ):
            with self.assertRaises(Unsupported):
                pair(a, u)

    def test_fallback_is_explicit_in_both(self):
        a, b = cases()
        p = pair(replace(a, sources=()), replace(b, sources=()))
        self.assertTrue(p.regional.fallback and p.difference.fallback)
        np.testing.assert_allclose(p.temperature_c, a.reach.observations_c[-1])

    def test_missing_receipts(self):
        a, b = cases()
        unknown = replace(a.clock, input_received=None)
        x, y = replace(a, clock=unknown), replace(b, clock=unknown)
        with self.assertRaises(Unsupported):
            pair(x, y)
        t = pair(x, y, allow_unverified_archive=True)
        self.assertTrue(t.regional.missing_receipts and t.difference.missing_receipts)


def check_archived():
    from pairshadow import LAYOUT, OMIT, compose, each, ingredients, rebuild
    from records import ROOT, load

    receipt = load(ROOT / "pairshadow.json")
    count = fallback = 0
    for date, params, db, support in each():
        drivers = rebuild(date, params)
        for name, (_, _, idx, y, _) in support.items():
            history = receipt["issues"][date]["sites"][name]
            for h in (0, 4):
                scenarios = []
                for label in ("regional", "difference"):
                    frame, clocks = drivers[label]
                    t, r, z = ingredients(compose(db, name, frame), name, *clocks[h])
                    scenarios.append(Scenario(t, r, tuple(z)))
                for k in OMIT:
                    ch = None if k == "all" else LAYOUT["cdec:" + k]["channel"]
                    pair_inputs = [
                        replace(
                            f, sources=tuple(d for d in f.sources if d.channel != ch)
                        )
                        for f in scenarios
                    ]
                    p = pair(*pair_inputs, allow_unverified_archive=True)
                    assert p.regional.missing_receipts and p.difference.missing_receipts
                    assert not p.issued
                    assert p.regional.fallback == p.difference.fallback
                    count += 1
                    fallback += int(bool(p.regional.fallback))
                    ref = history[str(h)]
                    row = ref["band"]["all"]
                    if k == "all":
                        assert row[0] == len(y)
                        assert (
                            abs(
                                float(
                                    np.sqrt(np.mean((p.matched_water_c[idx] - y) ** 2))
                                )
                                - row[-2]
                            )
                            < 1e-8
                        )
                    expected = row[-1] if k == "all" else ref["omissions"][k]
                    assert (
                        abs(
                            float(np.sqrt(np.mean((p.temperature_c[idx] - y) ** 2)))
                            - expected
                        )
                        < 1e-8
                    )
    assert count == 1316 and fallback == 12
    print(count, "paired forecasts reproduced including", fallback, "fallbacks")


if __name__ == "__main__":
    if sys.argv[1:] == ["--archive"]:
        check_archived()
    else:
        unittest.main()
