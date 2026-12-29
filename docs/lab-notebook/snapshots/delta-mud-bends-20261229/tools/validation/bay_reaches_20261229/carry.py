"""Where earlier tide trajectories can support a western salt increment.

No future flow or salinity enters the weights. Starting observations are
separate from the reserved, subsequently read evaluation times.
"""

import sys, json
import numpy as np
from mud_ground import grounds, history, HERE, SCR, save, digest
from water_weights import transition, links
from pathlib import Path


def memory(st, extra, ground):
    w, _, g, i = st[:4]
    n = len(g.net.channel_of)
    pairs = links(g.net)
    proof = {"rounding": 0.0, "substeps": 0}
    z = np.zeros((n, 2))
    influence = z.copy()
    for k in range(i, i - 600, -1):
        z[extra, np.arange(2)] += 1.0
        for A in reversed(list(transition(w, g, k, pairs, proof))):
            z = A.T @ z
        volume = (w.volume[k - 1].astype(float) / g.net.n)[g.net.channel_of]
        influence += z / volume[:, None]
    assert z.min() >= 0 and z.sum(0).max() <= 600.000001
    proof["retained"] = list(z.sum(0) / 600.0)
    section = np.zeros_like(z)
    for j in range(2):
        channel = g.net.channel_of
        total = np.bincount(channel, weights=influence[:, j] * volume)
        section[:, j] = (total / w.volume[i - 600])[channel]
    for a in [influence, section]:
        a /= np.maximum(a.max(axis=0), 1e-16)
        a[ground] = 0.0
        a /= np.maximum(1.0, a.sum(axis=1, keepdims=True))
    proof["peak_cell_weight"] = influence[extra].tolist()
    proof["marginal"] = section[extra].tolist()
    return influence, section, proof


def make(c):
    st, _ = history(c)
    w, _, g, i, _, tr, clock, given, held = st[:9]

    def cell(j, x):
        return g.net.first[j] + min(
            g.net.n[j] - 1, int(x / g.net.length[j] * g.net.n[j])
        )

    ground = np.array([cell(j, x) for _, j, x in [*given, *held]])
    loc = json.loads((HERE / (c + "-mud-predictors.json")).read_bytes())
    extra = np.array(loc["extra"])
    assert len(ground) == 43 and not np.isin(extra, ground).any()
    with np.load(SCR / "mud" / (c + "-weights.npz")) as a:
        graph = {k: a[k] for k in ["mudpair", "muds", "mudc", "mudweek", "mudtide"]}
    for k, r in graph.items():
        assert digest(list(r)) == loc["shapes"][k]["digest"]
    flow, section, proof = memory(st, extra, ground)
    with np.load(SCR / (c + "-resist.npz")) as q:
        unit = q["controlcloud"]
        half = q["penhalf"]
    pair = [u["mudpair"] for u in loc["samples"]]

    def channel(mat, signal):
        return np.array([mat @ np.array(signal), mat.sum(1)])

    inject = channel(flow, pair)

    with (
        np.load(SCR / (c + "-mud-past.npz")) as z,
        np.load(SCR / (c + "-antecedents.npz")) as b,
    ):
        np.testing.assert_array_equal(z["t"], clock[i - 2015 : i + 1])
        np.testing.assert_array_equal(b["t"], z["t"])
        r = b["E"] - z["sample"][:, ::2]
    daily = np.nanmean(r.reshape(7, -1, 2), axis=1)
    assert np.isfinite(daily).all()
    med = np.median(daily, axis=0)
    spread = np.median(np.abs(daily - med), axis=0)
    consistent = (np.sign(daily) == np.sign(med)).all(0)
    robust = consistent * np.sign(med) * np.maximum(0, abs(med) - spread)
    M = grounds(st, ground, extra, np.array([True, True]))
    proof.update(
        daily=daily.tolist(),
        median=med.tolist(),
        spread=spread.tolist(),
        consistent=consistent.tolist(),
        robust=robust.tolist(),
    )
    parts = {
        "pathpoint": inject,
        "pathchan": channel(section, pair),
        "pathmix": 0.5 * (inject + graph["mudpair"]),
        "pathcyg": channel(flow[:, 1:], pair[1:]),
        "pathsnc": channel(flow[:, :1], pair[:1]),
        "joinflat": 0 * inject,
        "joinpair": graph["mudpair"],
        "joinweek": graph["mudweek"],
        "jointide": graph["mudtide"],
        "joincyg": graph["mudc"],
        "joingain": graph["mudweek"],
        "joinhalf": 0.5 * graph["mudweek"],
        "joinpart": 0.75 * graph["mudweek"],
        "joinmed": channel(M, robust),
    }
    answer = {}
    for tag, part in parts.items():
        x, wt = part
        base = half if tag == "joingain" else unit
        np.testing.assert_allclose(x[ground], 0.0, atol=1e-8)
        assert wt.min() >= 0 and wt.max() <= 1.0 + 1.0e-9
        a = base + part * (1.0 - base[1])
        np.testing.assert_allclose(a[:, ground], base[:, ground], atol=1e-10)
        assert np.isfinite(a).all() and a[1].max() < 1.000001
        answer[tag] = a
    proof["shapes"] = {
        k: dict(digest=digest(list(a)), cell=a[0, extra].tolist())
        for k, a in answer.items()
    }
    d = SCR / "carry"
    d.mkdir(exist_ok=True)
    np.savez_compressed(d / (c + "-weights.npz"), **answer)
    save(c + "-carry-predictors.json", proof)
    print(c, proof["retained"], robust)


if __name__ == "__main__":
    for c in sys.argv[1:]:
        make(c)
