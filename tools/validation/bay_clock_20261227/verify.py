"""Recheck the registered Bay-wide diagnostics using local research evidence."""

import json
import math
from pathlib import Path

import bridge
import freeport
import history
import pulses
import tides
import wave_clock

HERE = Path(__file__).resolve().parent


def check(a, b):
    if isinstance(b, dict):
        assert a.keys() == b.keys()
        for k, v in b.items():
            check(a[k], v)
    elif isinstance(b, list):
        for x, y in zip(a, b, strict=True):
            check(x, y)
    elif isinstance(b, float):
        assert math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-7), (a, b)
    else:
        assert a == b, (a, b)


def verify():
    for item in [bridge, freeport, history, pulses, tides, wave_clock]:
        name = item.__name__
        result = json.loads(json.dumps(item.evaluate(), allow_nan=False))
        check(json.loads((HERE / (name + ".json")).read_bytes()), result)
        print(name, "matched", flush=True)
    clock = json.loads((HERE / "wave_clock.json").read_bytes())
    assert len(clock["axes"]) == 29 and clock["max_abs_s"] < 1e-6
    for rec in clock["pulse"].values():
        assert rec["volume_m3"] == rec["expected_volume_m3"]
        assert abs(rec["first_moment_s"] - rec["expected_s"]) < 1e-6
    april = json.loads((HERE / "april.json").read_bytes())
    assert (
        len(april["checks"]) == 180
        and april["ledgers_identical"]
        and april["max_increase"] < 0.05
    )


if __name__ == "__main__":
    verify()
