"""Extract trusted solver caches at seven open dates, with no forecast modifications."""

import hashlib
import json
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "delta_mud_clock_20261230/report.json"
CASES = json.loads(REFERENCE.read_bytes())["inputs"]
SITES = {
    "TRN": (172, 1571),
    "HOL": (117, 3584),
    "OH4": (90, 2081),
    "RRI": (20, 2247),
    "PPT": (41, 4493),
    "MDM": (144, 829),
    "OBI": (106, 2265),
}
LOCAL = (172, 173, 174, 25, 26, 27, 30, 175, 182)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def get(w, september, out, date):
    from fdmr_plugins.dsm2 import operated_quality as oq

    ref = CASES[date]
    folder = september if date == "09-18" else w if date == "11-19" else w / date
    p = folder / "network.pickle"
    if digest(p) != ref["water_sha256"]:
        raise ValueError("Trusted water cache has changed")
    with p.open("rb") as stream:
        g, water, ch, z = pickle.load(stream)
    axis = oq.clock_of(g, water)
    ids = np.flatnonzero((axis > ref["issue"]) & (axis % 900 == 0))
    assert axis[ids[0]] == ref["issue"] + 900 and axis[ids[-1]] == ref["last"]
    assert np.all(np.diff(axis[ids]) == 900)
    arrays = {"clock": axis[ids]}
    for site, (code, feet) in SITES.items():
        k = g.channel_ids.index(code)
        ratio = feet * 0.3048 / g.net.length[k]
        if not 0 <= ratio <= 1:
            raise ValueError("Bad gauge chainage")
        left, right = water.flow[ids, k, :].astype(float).T
        arrays[site + "q"] = left + ratio * (right - left)
        # Hydraulic output provides stages at evenly spaced profiles.
        t = ratio * (z[k].shape[1] - 1)
        j = min(int(t), z[k].shape[1] - 2)
        arrays[site + "z"] = (1 - (t - j)) * z[k][ids, j].astype(float) + (t - j) * z[
            k
        ][ids, j + 1]
    for channel in LOCAL:
        k = g.channel_ids.index(channel)
        key = str(channel)
        widths = np.zeros(len(ids))
        profiles = ch[k][4]
        for j, (levels, ww, _) in enumerate(profiles):
            factor = (0.5 if j in (0, len(profiles) - 1) else 1) / (len(profiles) - 1)
            widths += factor * np.interp(z[k][ids, j], levels, ww, left=0)
        arrays[key + "area"] = widths * g.net.length[k]
        arrays[key + "vol"] = water.volume[ids, k].astype(float)
        arrays[key + "q"] = water.flow[ids, k].astype(float)
        arrays[key + "z"] = z[k][ids].astype(float).mean(axis=1)
        arrays[key + "topology"] = [
            g.node_ids[g.net.up[k]],
            g.node_ids[g.net.down[k]],
            g.net.length[k],
        ]
        # Closed balance over all 5-minute solver steps between quarterly samples.
        flow = water.flow[ids[:, None] + np.arange(-2, 1), k, :].astype(float)
        arrays[key + "storage_delta"] = water.volume[ids, k].astype(
            float
        ) - water.volume[ids - 3, k].astype(float)
        arrays[key + "face_net"] = 300 * (flow[:, :, 0] - flow[:, :, 1]).sum(axis=1)
    np.savez(out / (date + ".npz"), **arrays)


if __name__ == "__main__":
    get(*map(Path, sys.argv[1:4]), sys.argv[4])
