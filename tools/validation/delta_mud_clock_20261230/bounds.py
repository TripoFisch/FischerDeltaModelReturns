"""Can the location within a channel explain the early component?"""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from analyze import DATES, HERE, phase, screen, unpack
from extract_clock import digest, oq


def one(w, september, out, date):
    if date not in DATES:
        raise ValueError("Unexpected period")
    folder = september if date == "09-18" else w if date == "11-19" else w / date
    ref = json.loads((HERE / "report.json").read_bytes())
    meta = ref["inputs"][date]
    source = folder / "network.pickle"
    if digest(source) != meta["water_sha256"]:
        raise ValueError("Changed trusted cache")
    with source.open("rb") as f:
        g, water, _, _ = pickle.load(f)
    clock = oq.clock_of(g, water)
    ids = np.flatnonzero((clock > meta["issue"]) & (clock % 900 == 0))
    key = date + "-HOL.json"
    archive = out / "web" / key
    if digest(archive) != ref["receipts"][key]["sha256"]:
        raise ValueError("Changed vintage")
    records = json.loads(archive.read_bytes())
    result = {}
    for site in ("HOL", "OH4", "TRN"):
        p = meta["sites"][site]
        k = g.channel_ids.index(p["channel"])
        x, y = water.flow[ids, k, :].astype(float).T
        obs, _ = screen(unpack(records, site, 20), clock[ids], "m3/s")
        result[site] = {}
        for label, ratio in (("start", 0.0), ("gauge", p["fraction"]), ("end", 1.0)):
            result[site][label] = phase(x + ratio * (y - x), obs)["delay_minutes"]
        if site == "TRN":
            z = 1270 * 0.3048 / g.net.length[k]
            assert 0 <= z <= 1
            result[site]["alternate_position"] = phase(x + z * (y - x), obs)[
                "delay_minutes"
            ]
        expected = ref["results"][date][site]["historical"]["diagnostic"]["component"]
        np.testing.assert_allclose(result[site]["gauge"], expected["delay_minutes"])
    (out / (date + "-bounds.json")).write_text(json.dumps(result) + "\n")
    print(date, *(round(v, 2) for v in result["TRN"].values()), flush=True)


if __name__ == "__main__":
    one(*map(Path, sys.argv[1:4]), sys.argv[4])
