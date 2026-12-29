"""Use just the pre-cutoff December simulation history in the operator tests."""

import io
import json
import os
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np

import map_name
import mouth_grid
from mouth_grid import digest, freeze


def flow_source(net, receipt):
    src = Path(os.environ["RESEARCH"]) / "input/extract.zip"
    assert digest(src) == receipt["input"]
    fields = ("t", "area", "flow_up", "flow_down")
    with ZipFile(src) as z:
        window = json.loads(z.read("window.json"))
        members = {f: z.read("ours-" + f + ".npy") for f in fields}
        members["elements"] = z.read("ours-elements.json")
        elements = json.loads(members["elements"])
    assert len(elements) == len(net["elements"])
    for m, e in zip(elements, net["elements"], strict=True):
        assert all(m[k] == e[k] for k in ("id", "up", "down", "start_m", "end_m"))
    history = np.load(io.BytesIO(members["t"]), allow_pickle=False)
    keep = (
        (history >= window["start"])
        & (history <= window["cutoff"])
        & (history >= int(datetime(2026, 12, 1, tzinfo=UTC).timestamp()))
        & (history < int(datetime(2027, 1, 1, tzinfo=UTC).timestamp()))
    )
    data = {
        k: np.load(io.BytesIO(members[k]), allow_pickle=False)[keep] for k in fields
    }
    t = data["t"]
    date = [datetime.fromtimestamp(int(q), UTC) for q in (t.min(), t.max())]
    assert all(d.year == 2026 and d.month == 12 for d in date)
    assert np.all(np.diff(t) > 0)
    n = len(elements)
    for k in fields[1:]:
        assert data[k].shape == (len(t), n)
        data[k] = data[k].astype(float)
    note = {
        "source": receipt["input"],
        "metadata_window": window,
        "utc": [str(d) for d in date],
        "intervals": np.unique(np.diff(t)).tolist(),
        "count": len(t),
        "excluded_rows": len(history) - len(t),
        "channels": n,
        "sha256": {k: sha256(v).hexdigest() for k, v in members.items()},
    }
    return data, note


if __name__ == "__main__":
    freeze("window")
    with patch.object(mouth_grid, "flow_source", flow_source):
        map_name.run()
