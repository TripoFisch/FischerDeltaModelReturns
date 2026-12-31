"""Replace only the reference file and expose the raw and time-weighted differences."""
import json
from pathlib import Path
import sys

import h5py
import numpy as np

from control import ARCHIVE, DAYS, opened, origin
from down_project import CFS, FT
from freeze_transfer import STATIONS, ROOT
from generate_wet import CHANNEL, PROOF, DATES, SITES, CASES, digest

TRANSFER = ROOT/"prospect_transfer_20261231"
ATTRIBUTION = ("base", "dsm", "legacy", "weighted", "connected", "center")


def prior(day, private):
    assert day in DAYS
    if day not in DATES:
        path = private/"transfer"/(day+".npz")
        assert digest(path) == json.loads((TRANSFER/"receipt.json").read_bytes())[day]["predictions"]
        with np.load(path, allow_pickle=False) as records:
            return {k:records[k] for k in ("t", "base", "dsm", "center", "connected")}
    label = DATES[day]
    saved = {}
    for name, key in (("passage", "connected"), ("taper", "center")):
        published = ROOT/("prospect_"+name+"_20261231")
        receipt = json.loads((published/"receipt.json").read_bytes())["cases"][label]
        one = private/name/(label+".npz")
        two = private/name/(label+"-downstream.npz")
        assert digest(one) == receipt["predictions"] and digest(two) == receipt["secondary"]
        with np.load(one, allow_pickle=False) as a, np.load(two, allow_pickle=False) as b:
            np.testing.assert_array_equal(a["t"], b["t"])
            for m in ("base", "dsm", key):
                value = np.concatenate([a[m], b[m]], axis=1)
                if m in saved:
                    np.testing.assert_array_equal(saved[m],value)
                saved[m] = value
            saved["t"] = a["t"]
    return saved


def places():
    pos = json.loads(PROOF.read_bytes())["stations"]
    assert list(STATIONS) == [*SITES, *CHANNEL]
    return np.array([.5]*len(SITES) + [pos[s]["options"][0]["fraction"] for s in CHANNEL])


def paired(base, private, day, out):
    check = json.loads((out/(day+".json")).read_bytes())
    assert check["day"] == day and check["water"] == CASES[day]["water_sha256"]
    ticks, grid, _, _ = opened(day)
    time = ticks[ticks >= CASES[day]["issue"]]
    old = prior(day, private)
    np.testing.assert_array_equal(old["t"],time[3::3])
    tf = base/ARCHIVE
    k = origin(tf,time)
    with h5py.File(tf, "r") as f:
        ids = list(f["hydro/geometry/channel_number"][:])
        assert ids == grid.channel_ids[:551]
        cols = [ids.index(c) for c in STATIONS.values()]
        ends = f["hydro/geometry/channel_bottom"][:].T[cols]*FT
        record = slice(k,k+len(time))
        q = f["hydro/data/channel flow"][record][:,cols].astype(float)*CFS
        z = f["hydro/data/channel stage"][record][:,cols].astype(float)*FT + ends[None]
    f = places()
    def estimate(x):
        return x[:,:,0]*(1-f)+x[:,:,1]*f
    q, z = estimate(q), estimate(z)
    raw = np.stack([q[3::3],z[3::3]],axis=2)
    adapted = np.stack([.6*q[3::3]+.4*q[2:-1:3], z[3::3]],axis=2)
    assert np.isfinite(raw+adapted).all()
    delta = (raw-old["dsm"])
    if day == "11-19":
        np.testing.assert_array_equal(raw,old["dsm"])
    records = dict(t=old["t"], base=old["base"], dsm=raw, legacy=old["dsm"],
                   weighted=adapted, connected=old["connected"], center=old["center"])
    path = out/(day+".npz")
    with path.open("xb") as stream:
        np.savez(stream,**records)
    diff = np.max(abs(delta),axis=(0,1))
    return dict(check, max_reference_flow_m3s=float(diff[0]), max_reference_level_m=float(diff[1]),
                predictions=digest(path))


def run(base, private, out):
    receipt = {d:paired(base,private,d,out) for d in DAYS}
    with (out/"receipt.json").open("x") as f:
        json.dump(receipt,f,indent=2,allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:]))
