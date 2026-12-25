"""Capture the assessment series for the independent periods without changing the inputs."""

import sys
from unittest.mock import patch

import bay_data
import rhine
from support import save, utc
from traces import pack

from gates import read
from unseen import replay


def export(region, p, method):
    key = f"{region}_{method}_{p}"
    target = read(key)
    data = {}
    if region == "nl":
        original = rhine.stats

        def pair(y, m):
            if len(data) < 3:
                name = ("upper", "middle", "lower")[len(data)]
                data[name] = pack(y, m)
            return original(y, m)

        with patch.object(rhine, "stats", pair):
            result = replay("nl", p, method)
        data.update(first=target["start"], interval=600)
        assert result["scores"] == target["scores"]
    else:
        original = bay_data.score

        def capture(k, m):
            y = bay_data.observations(k)
            for i, name in enumerate(("upper", "lower")):
                data[name] = pack(y[384:, i], m[384:, i])
            data.update(first=utc(bay_data.clock(k)[384]), interval=900)
            return original(k, m)

        with patch.object(bay_data, "score", capture):
            result = replay("bay", p, method)
        assert result["all"] == target["all"]
    save("trace_" + key, data)


if __name__ == "__main__":
    region, method = sys.argv[1:]
    for p in ("sep25", "oct23nl") if region == "nl" else ("feb26",):
        export(region, p, method)
