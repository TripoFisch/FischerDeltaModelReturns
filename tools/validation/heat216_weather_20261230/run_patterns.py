"""Replay independent forecast daily means, centered fluctuations and flat days."""

import multiprocessing as mp
from unittest.mock import patch

import numpy as np
import run_weather as direct

ORIGINAL = direct.partial
MODES = ("means", "patterns", "flat")
FIRST = 7 * 86400


def separate(mode, native, previous, wind):
    if mode not in MODES:
        raise ValueError("Unknown daily mean option")
    mu = (previous if mode == "patterns" else native).mean()
    pattern = previous if mode == "means" else native
    if mode == "flat" or (wind and pattern.mean() <= 0):
        result = np.full_like(native, mu)
    elif wind:
        result = pattern * (mu / pattern.mean())
    else:
        result = pattern - pattern.mean() + mu
    assert np.isclose(result.mean(), mu, atol=1e-11, rtol=0)
    assert not wind or min(result) >= 0
    return result


def replace(data, sky, mode):
    if mode == "all":
        return ORIGINAL(data, sky, mode)
    new, support = ORIGINAL(data, sky, "all")
    ix = (data["issue"] - data["start"]) // 900 + 1
    week = direct.oq.weekly_weather(data, np.asarray)
    start = ix + FIRST // 900
    weather = new["weather"]
    stop = min(ix + support // 900, len(weather["air_temperature"]))
    assert start < stop
    for i in range(start, stop, 96):
        sl = slice(i, min(stop, i + 96))
        for key in ("air_temperature", "wind_speed"):
            native = np.asarray(weather[key][sl])
            local = np.asarray(week[key][sl])
            weather[key][sl] = separate(
                mode, native, local, key == "wind_speed"
            ).tolist()
        weather["dew_point"][sl] = np.minimum(
            week["dew_point"][sl], weather["air_temperature"][sl]
        ).tolist()
    # Here "supported_s" is the unchanged prefix for replay's identity test.
    # The new daily means still require all later weather up to support.
    return new, FIRST


def record(data, sky, mode):
    new, cap = replace(data, sky, mode)
    assert cap == FIRST
    return new, cap


def job(pair):
    with (
        patch.object(direct, "partial", replace),
        patch.object(direct, "screened", record),
    ):
        direct.replay(pair)


def run():
    # A full, byte-equivalent weather replay must already exist at every start.
    for d in direct.KEYS:
        folder = direct.Path(direct.os.environ["U"]) / "forcing" / "all"
        ref = direct.read(direct.PREVIOUS / "pondflux-levels.json")["issues"][d]["meta"]
        assert (
            direct.read(folder / (d + "-receipt.json"))["thermal"]
            == ref["restored"]["array"]
        )
    with mp.get_context("spawn").Pool(3) as pool:
        list(
            pool.imap_unordered(
                job, [(d, m) for d in direct.KEYS for m in MODES], chunksize=1
            )
        )


if __name__ == "__main__":
    run()
