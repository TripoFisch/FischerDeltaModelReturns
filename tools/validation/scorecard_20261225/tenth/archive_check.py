"""Work backwards through September. Check the required sea boundary first."""

import json
from unittest.mock import patch

import collect
import rotterdam
from support import DATA, stamp


def check(year):
    key = f"sep{year % 100:02d}nl" + rotterdam.MOUTH + "chloride"
    t = stamp(f"{year}-09-01") - 3600
    path = DATA / "tenth" / (key + ".json")
    with patch.object(collect, "DATA", path.parent):
        collect.download(
            (key, *collect.rws_query(rotterdam.MOUTH, "chloride", t, t + 864000))
        )
    if not path.exists():
        return None
    d = json.loads(path.read_bytes())
    return [len(rotterdam.rws.parse(d, 1, z)) for z in (-250, -450, -900)]


if __name__ == "__main__":
    for y in range(2017, 1999, -1):
        values = check(y)
        print(y, values, flush=True)
        if values is None or min(values) > 1000:
            break
