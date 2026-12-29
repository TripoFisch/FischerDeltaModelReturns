"""Replay or collect only four frozen retrospective air dates."""

import sys
from pathlib import Path
from unittest.mock import patch

from seasonal_inputs import DATES, HERE, get_weather


def url(date, period):
    with patch.multiple(get_weather, DATES=DATES, STORE=HERE / "weather"):
        return get_weather.path(date, period)


if __name__ == "__main__":
    assert sys.argv[1:] == ["--complete"]
    assert not Path("weather.json").exists()
    with patch.multiple(
        get_weather, DATES=DATES, STORE=HERE / "weather", CAP=350000000
    ):
        get_weather.run("--complete")
