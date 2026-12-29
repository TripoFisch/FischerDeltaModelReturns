"""Predict an excluded site using only eligible observations from OTHER gauges."""

import zipfile
import numpy as np
from scipy.spatial.distance import cdist
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import csr_matrix
from habitat import IN, XY, sg
from coupled import history
from meter_ec import get_sites, digest
from region_review import HERE, SCR, read, CASES, json, save, csv_rows, BANDS

EXCLUDED = set(range(2, 10))
CODES = ("path", "line", "diffusion", "signal")
MODES = ("direct", "triple", "scaled")
ARMS = ["graphzero", "graphexposed"] + [
    "graph" + graph + rule + period
    for graph in CODES
    for rule in MODES
    for period in ("constant", "fade")
    if graph in ("path", "line") or rule == "triple"
]


def locations(c):
    from replay_tide import sample_in_arm

    st = history(c)[0]
    g = st[2]
    records = get_sites(c)
    index = {r["slot"]: i for i, r in enumerate(records)}
    meters = [None] * len(records)
    for i, point in enumerate(st[7] + st[8]):
        name, j, x = sample_in_arm(g, point)
        assert 0 <= x <= g.net.length[j] + 1e-5
        k = index[str(i)]
        assert (k in EXCLUDED) == (i >= len(st[7]))
        meters[k] = (int(j), float(x))
    with zipfile.ZipFile(IN / "extract.zip") as f:
        z = json.loads(f.read("geometry.json"))
    lines = {m["id"]: (m, seg) for m, seg in zip(z["elements"], z["lines"])}
    coords = []
    rows = []
    for (j, x), site in zip(meters, records):
        m, seg = lines[g.channel_ids[j]]
        assert g.node_ids[g.net.up[j]] == m["up"]
        assert g.node_ids[g.net.down[j]] == m["down"]
        fraction = x / g.net.length[j]
        line = sg.LineString(list(zip(*XY.transform(*zip(*seg)))))
        p = line.interpolate(fraction, normalized=True)
        coords.append([p.x, p.y])
        rows.append(
            dict(
                site=site["site"],
                channel=m["id"],
                fraction=fraction,
                easting=p.x,
                northing=p.y,
            )
        )
    w, i = st[0], st[3]
    with np.load(SCR / (c + "-original-water.npz")) as f:
        subset = [g.channel_ids.index(k) for k in f["keys"]]
        np.testing.assert_array_equal(
            w.flow[i + 1 : i + 577, subset, :], f["flux"][:576]
        )
    q = np.mean(np.abs(w.flow[i + 1 : i + 577].astype(float)), axis=(0, 2))
    assert len(q) == len(g.channel_ids)
    # Insert each sample in its channel. No straight paths across land.
    nn = len(g.node_ids)
    points = nn + np.arange(len(meters))
    edges = []
    for j, L in enumerate(g.net.length):
        line = sorted(
            [(0.0, int(g.net.up[j])), (L, int(g.net.down[j]))]
            + [(x, int(points[k])) for k, (jj, x) in enumerate(meters) if j == jj]
        )
        for (x, a), (xx, b) in zip(line, line[1:]):
            edges.append((a, b, max(xx - x, 0.01), q[j]))
    n = nn + len(points)
    route = np.full((n, n), np.inf)
    conduct = np.zeros((n, n))
    for a, b, d, motion in edges:
        route[a, b] = route[b, a] = min(d, route[a, b])
        conduct[a, b] += motion / d
        conduct[b, a] += motion / d
    path = dijkstra(
        csr_matrix(np.where(np.isfinite(route), route, 0)),
        directed=False,
        indices=points,
    )[:, points]
    # Effective resistance of an undirected graph. Parallel pathways both count.
    active = conduct.sum(0) > 0
    lap = np.diag(conduct.sum(0)) - conduct
    inv = np.linalg.pinv(lap, hermitian=True)[np.ix_(points, points)]
    resistance = np.maximum(0, np.diag(inv)[:, None] + np.diag(inv)[None, :] - 2 * inv)
    linked = np.isfinite(
        dijkstra(csr_matrix(conduct), directed=False, indices=points)[:, points]
    )
    resistance[~linked] = np.inf
    return (
        records,
        rows,
        dict(path=path, line=cdist(coords, coords), diffusion=resistance),
    )


def median(v, w):
    order = np.argsort(v)
    return v[order[np.searchsorted(w[order].cumsum(), w.sum() / 2)]]


def generate(c):
    records, rows, distance = locations(c)
    with read(c, "prior") as z:
        t, base = z["t"], z["y"].astype(float)
    h = (t - t[0] + 900) / 3600
    assert h[0] == 0.25
    level = base[:96].mean(axis=0)
    early = base[:192]
    delta = early - early.mean(0)
    amp = delta.std(0)
    # Comparison in log concentration and normalized tide space.
    u = np.c_[
        np.log1p(early.mean(0)),
        np.log1p(amp),
        (delta / (1 + amp)).T / np.sqrt(len(delta)),
    ]
    distance["signal"] = cdist(u, u)
    with read(c, "recent") as z:
        anchor = z["y"][0].copy()
    receipt = json.loads((HERE / "meter-ec-receipts.json").read_text())[c]
    eligible = np.array(
        [
            j
            for j, r in enumerate(records)
            if j not in EXCLUDED and receipt["sites"][r["site"]]["status"] == "meter"
        ]
    )
    assert set(eligible).isdisjoint(EXCLUDED)
    values = {a: base.copy() for a in ARMS}
    controls = [r["site"] for r in records]
    paths = []
    for j, r in enumerate(records):
        if receipt["sites"][r["site"]]["status"] == "meter":
            values["graphexposed"][:, j] += np.exp(-h / 168) * (anchor[j] - level[j])
        for label, d in distance.items():
            ok = eligible[(eligible != j) & np.isfinite(d[j, eligible])]
            ids = ok[np.argsort(d[j, ok])[:3]]
            if not len(ids):
                continue
            assert j not in ids and set(ids).isdisjoint(EXCLUDED)
            w = 1 / np.maximum(d[j, ids], 1e-8)
            a = anchor[ids] - level[ids]
            for b, m in enumerate(ids):
                paths.append(
                    dict(
                        case=c,
                        target=r["site"],
                        excluded=j in EXCLUDED,
                        metric=label,
                        rank=b + 1,
                        donor=controls[m],
                        path_m=distance["path"][j, m],
                        line_m=distance["line"][j, m],
                        weight=w[b] / w.sum(),
                        value=d[j, m],
                    )
                )
            for rule in MODES:
                if rule == "direct":
                    adj = a[0]
                if rule == "triple":
                    adj = median(a, w)
                if rule == "scaled":
                    adj = (level[j] + 1) * median(a / (level[ids] + 1), w)
                for suffix, decay in [("fade", np.exp(-h / 168)), ("constant", 1.0)]:
                    arm = "graph" + label + rule + suffix
                    if arm in values:
                        values[arm][:, j] += decay * adj
    stamps = {}
    np.testing.assert_array_equal(values["graphzero"], base)
    for tag, array in values.items():
        report = {"negative": int((array < 0).sum())}
        z = np.maximum(array, 0)
        assert np.isfinite(z).all()
        report["hash"] = digest(z)
        np.savez_compressed(SCR / (c + "-aligned" + tag + ".npz"), t=t, y=z)
        stamps[tag] = report
    return paths, rows, stamps


if __name__ == "__main__":
    coords = None
    receipts = {}
    proof = []
    for c in CASES:
        p, here, receipts[c] = generate(c)
        if coords is None:
            coords = here
        assert here == coords
        proof.extend(p)
        print(c, len(p))
    csv_rows("aligned-locations", coords)
    csv_rows("aligned-edges", proof)
    save("aligned-proof.json", receipts)
