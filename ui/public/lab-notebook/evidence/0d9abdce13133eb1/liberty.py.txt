"""Verify Liberty Island measurements on fixed pool, cell and channel support."""

import json
import os
from contextlib import closing
from pathlib import Path

import numpy as np
from pondchannels import ARCHIVE, KEYS, ROOT, connect, digest, expanded, matched, scores


def pairs(times):
    index = {t: i for i, t in enumerate(times)}
    a = np.array([index[t - 86400] for t in times if t - 86400 in index], dtype=int)
    b = np.array([i for i, t in enumerate(times) if t - 86400 in index], dtype=int)
    assert len(times) == len(index) and np.all(times[b] - times[a] == 86400)
    return a, b


def run():
    u = Path(os.environ["U"])
    src = Path(os.environ["REF"])
    assert digest(src) == ARCHIVE
    prior = json.loads((ROOT / "pondflux-levels.json").read_bytes())["issues"]
    out = {"archive": ARCHIVE, "issues": {}}
    with closing(connect(src)) as db:
        for day in KEYS:
            m = prior[day]["meta"]
            cols, times, outputs, certified = expanded(u, day, m)
            column = cols["names"].index("LIB")
            assert cols["channel_ids"][column] == 404
            checks, data = matched(db, "LIB", m["issue"], times)
            out["issues"][day] = checks
            checks["certified"] = certified
            if data is None:
                continue
            ix, y, held = data
            a, b = pairs(times[ix])
            checks["daily_pairs"] = len(a)
            if len(a) < 100:
                continue
            fields = {"hold": held}
            for key, values in outputs.items():
                for point, idx in (("channel", column), ("cell", -2), ("pool", -1)):
                    fields[key + "_" + point] = values[ix, idx].astype(float)
            checks["levels"] = scores(y, fields)
            checks["changes"] = scores(
                y[b] - y[a], {k: v[b] - v[a] for k, v in fields.items()}
            )
    (u / "liberty.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run()
