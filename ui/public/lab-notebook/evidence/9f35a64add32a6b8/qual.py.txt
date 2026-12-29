"""Historical, matched-time comparison to the raw QUAL record only."""

import json
import tarfile
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np
from replay_tide import EMM, PRIOR

from score_slough import RESISTANCE, STORAGE, get, read
from trial_water import HERE, save

ROOT = HERE.parent / "salinity_matched_reference"
PKG = Path("/srv/fdmr-compute/salinity/frozen-20261204")
DIGEST = "b8af170a356871491c1a32869fed6d70240c8eabc2262ed41785266198a8253c"
CASES = {"oct03": "oct03", "oct18": "reserved_oct18", "nov02": "nov02"}
BANDS = {"whole": (0, 336), "five": (0, 120), "week2": (168, 336)}
ARMS = ("prior", *RESISTANCE, *STORAGE, "remote", "near", "pulse")


def inputs(z):
    decl = json.load(z.extractfile("matched/declaration.json"))
    p = PKG / "materialization.json"
    from warm import check

    assert (
        check(PKG) == "ba6a3d45769870e54bde48b8a6b4accc971be631803d1089169caeee9924f874"
    )
    keys = read(p)["files"]
    proof = {}
    for k, v in decl["sha256"].items():
        if k.startswith(str(PKG) + "/"):
            rel = Path(k).relative_to(PKG).as_posix()
            if rel in keys:
                assert v == keys[rel]["sha256"]
                proof[rel] = v
    assert "gauges.sqlite" in proof
    return proof


def paired(z, c, names):
    s = "matched/" + CASES[c]
    row = json.load(z.extractfile(s + ".json"))
    buf = z.extractfile(s + ".npz").read()
    assert sha256(buf).hexdigest() == row["trace_sha256"]
    with np.load(BytesIO(buf)) as q, np.load(PRIOR / (c + "-observed.npz")) as o:
        t = o["t"]
        ix = [o["names"].tolist().index(n) for n in names]
        assert set(ix) == set(range(2, 10))
        np.testing.assert_array_equal(t, q["times"])
        obs = o["actual"][:, ix]
        np.testing.assert_array_equal(obs, q["observed"])
        assert obs.shape == (1344, 8)
        return t, obs, q["raw_qual"], o["hold"][ix], ix


def verify():
    pack = ROOT / "matched-evidence.tar.gz"
    assert sha256(pack.read_bytes()).hexdigest() == DIGEST
    names = read(ROOT / "plan.json")["stations"]
    with tarfile.open(pack) as z:
        proof = inputs(z)
        rows = {c: paired(z, c, names) for c in CASES}
    return names, rows, proof


def run(arms):
    names, rows, proof = verify()
    assert {"run/output/hist_fc_mss.h5", "run/qual_ec.inp"} <= set(proof)
    metrics = {}
    for c, (t, obs, qual, hold, ix) in rows.items():
        series = {"qual": qual, "hold": np.broadcast_to(hold, obs.shape)}
        for a in arms:
            with get(c, a) as p:
                np.testing.assert_array_equal(p["t"], t)
                series[a] = p["y"][:, ix]
        hours = (t - t[0] + 900) / 3600
        metrics[c] = {}
        for band, (lo, hi) in BANDS.items():
            rec = metrics[c][band] = {}
            for j, name in enumerate(names):
                x = obs[:, j]
                mask = (
                    (hours > lo)
                    & (hours <= hi)
                    & np.isfinite(x)
                    & np.isfinite(qual[:, j])
                )
                assert np.all(np.abs(qual[mask, j]) < 1e6) and np.all(
                    qual[mask, j] >= 0
                )
                r = rec[name] = {"n": int(mask.sum())}
                if r["n"] < 24:
                    continue
                for tag, y in series.items():
                    diff = y[mask, j] - x[mask]
                    r[tag] = (
                        float(np.mean(diff**2) ** 0.5)
                        if np.isfinite(diff).all()
                        else None
                    )
    summary = {}
    for k in BANDS:
        stats = summary[k] = {}
        for group in ("all", "interior", "emmaton"):
            table = [
                r
                for v in metrics.values()
                for s, r in v[k].items()
                if r["n"] >= 24
                and (group == "all" or (s == EMM) == (group == "emmaton"))
            ]
            stats[group] = {
                a: {
                    comp: [
                        sum(r[a] < r[comp] for r in table if r[comp] is not None),
                        sum(r[comp] is not None for r in table),
                    ]
                    for comp in ("qual", "hold")
                }
                for a in arms
            }
        print(k, stats["interior"]["prior"], stats["emmaton"]["prior"])
    save(
        "qual-pairs.json",
        {"archive": DIGEST, "proof": proof, "metrics": metrics, "summary": summary},
    )


if __name__ == "__main__":
    run(ARMS)
