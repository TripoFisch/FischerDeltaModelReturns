"""Offline reruns of the original storm and ADCP comparisons."""

import json
import urllib.parse
from unittest.mock import patch

from support import DATA, experiment, save


def current(url, *args, **kwargs):
    s = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
    sid = s["station"][0]
    if s["product"] != ["currents"] or sid not in ("n06010", "n07010"):
        raise ValueError(url)
    return json.loads(
        (DATA / "more" / ("current" + sid + "_20261121.json")).read_bytes()
    )


def main():
    b = experiment(105)
    a = b.c102_mod
    b.c96.CACHE_DIR = DATA / "cache/c96"
    with (
        patch.object(b.c96, "http_json", current),
        patch.object(a, "_ogc_query", return_value=[]),
    ):
        for key, fn in [
            ("two_kills", b.run_c105b_shipping_velocity_transfer),
            ("sandy", a.run_c102b_sandy_raritan_and_shoulder_timing),
            ("january", a.run_c102c_jan2024_extratropical_storm),
        ]:
            out = fn()
            save(key, out)


if __name__ == "__main__":
    main()
