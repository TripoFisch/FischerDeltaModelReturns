"""Measure whether a freshwater-side constraint can resolve the Bay's eastern edge."""
from collections import Counter
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy.sparse import block_diag, coo_matrix, diags

from fdmr_plugins.salinity import from_conductance
from grid import DAY, HOUR, check, cycle, db, digest, iso, save
from network import Network, TIDE_FREQUENCIES, basis, catalogue, measurements, tide
from origins import START, STOP, record
from recovery import ALL, relative, restore, unpack
from sensitivity import libraries

POSITIONS = (.50, .25, .75)
NEW = ("coupled", "damped", "background")
TEST = ALL + tuple(f"{name}_{int(x*100)}" for x in POSITIONS for name in NEW)
DELTA = """
    FROM baseline_snapshots b
    JOIN cycles c USING(cycle,kind) JOIN publication_receipts r USING(cycle,kind)
    JOIN points p ON p.id=b.point WHERE p.source='cdec' AND p.reach='delta'
    AND p.field='ec' AND p.parameter='specific_conductance' AND p.relation IS NULL
    AND b.kind='live:ours' AND r.published<?
"""


def earlier_sites(conn, sensors):
    """Use only instrument locations known before the first restart."""
    names = {s["id"] for s in sensors} | {"MSL"}
    rows = list(conn.execute("SELECT DISTINCT p.site,p.element "+DELTA+" ORDER BY 1,2", (START,)))
    count = Counter(site for site, _ in rows)
    multiplicity = Counter(element for _, element in rows)
    return {i:s for s, i in rows if s not in names and count[s] == multiplicity[i] == 1}


def history(conn, name, element, start, background=False):
    row = conn.execute("SELECT b.state,r.published,c.recorded,p.element "+DELTA+
                       " AND p.site=? ORDER BY r.published DESC,c.cycle DESC,p.id DESC LIMIT 1",
                       (start, name)).fetchone()
    if row is None or row[3] != element:
        return None, dict(reason="assignment")
    state, published, recorded, _ = row
    state = json.loads(state)
    check(recorded == state["captured_at"] and recorded <= published < start, "release")
    t, vals = unpack(state, published, start, "uS/cm")
    check(np.all((start-14*DAY <= t) & (t < start)), "future donor")
    mask = t % HOUR == 0
    earlier = np.full(14*24, np.nan)
    if mask.any():
        earlier[(t[mask]-start)//HOUR + 14*24] = vals[mask]
    status, result = tide(from_conductance(earlier), background=background)
    return result, dict(reason=status, hours=int(mask.sum()), published=published,
                        last=int(t[mask][-1]) if mask.any() else None)


def boundary(c, edges, cut):
    """Project an intersection onto an edge of the named receiving boundary only."""
    x = np.asarray([cut["x"], cut["y"]])
    p, q = edges.T
    a = np.column_stack([c.x[p], c.y[p]])
    direction = np.column_stack([c.x[q], c.y[q]])-a
    scale = ((x-a)*direction).sum(1) / (direction**2).sum(1)
    f = scale.clip(0, 1)
    d = np.linalg.norm(x-a-f[:, None]*direction, axis=1)
    j = int(d.argmin())
    if d[j] > 25.:
        return None
    return [(int(p[j]), 1.-f[j]), (int(q[j]), f[j])], float(d[j])


class Joined:
    transfer = Network.transfer

    def __init__(self, path, reach, nodes, meta, sites, fraction):
        geom = json.loads((path/"geometry/delta.json").read_bytes())
        link, = (h for h in meta["handoffs"] if h["from"] == "delta" and h["to"] == "bay")
        cuts = {e["element"]:e for e in link["cuts"]}
        owned = set(link["owned"])
        check(link["support"] == "supported" and not link["unsupported"] and not link["junctions"]
              and not owned.intersection(cuts) and len(cuts) == len(link["cuts"]), "handoff")
        mesh = basis.mesh(reach.geometry)
        edges = np.array(reach.geometry["edges"]["delta"])
        gate = {x["channel"] for x in geom["gates"] if "channel" in x}
        n = len(mesh.x)
        offered = {}
        joints, links, matches = {}, [], {}
        skipped = Counter()

        def joint(key):
            return joints.setdefault(key, n+len(joints))

        for i, e in enumerate(geom["elements"]):
            if i in owned:
                skipped["owned"] += 1
                continue
            if e["id"] in gate:
                skipped["gate"] += 1
                continue
            if e.get("width_m", 0) <= 0 or max(e.get("bottom_m", [1])) >= 0:
                skipped["section"] += 1
                continue
            a, b = 0., 1.
            if i in cuts:
                cut = cuts[i]
                contact = boundary(mesh, edges, cut)
                if contact is None:
                    skipped["offset"] += 1
                    continue
                receivers, distance = contact
                matches[i] = dict(edge=[j for j, _ in receivers],
                                  fraction=receivers[1][1], offset_m=distance)
                check(cut["inside"] in ("up", "down"), "unknown orientation")
                if cut["inside"] == "up":
                    a = cut["at"]
                else:
                    b = cut["at"]
                check(0 <= a < b <= 1, "unusable segment")
            lhs = receivers if a else [(joint(e["up"]), 1.)]
            rhs = receivers if b < 1 else [(joint(e["down"]), 1.)]
            pieces = [(a, lhs), (b, rhs)]
            if i in sites and i not in cuts:
                node = joint(("monitor", i))
                offered[i] = node
                pieces.insert(1, (fraction, [(node, 1.)]))
            depth = -np.array(e["bottom_m"])
            for (left, u), (right, v) in zip(pieces, pieces[1:]):
                length = (e["end_m"]-e["start_m"])*(right-left)
                z = np.interp([left, right], [0., 1.], depth)
                coefficient = 2*e["width_m"] / ((1/z).sum()*length)
                for m, alpha in u:
                    for k, beta in v:
                        if alpha*beta > 0:
                            links.append((m, k, coefficient*alpha*beta))

        row, col, g = map(np.array, zip(*links))
        check(g.min() > 0 and np.all(row != col), "invalid bypass")
        size = n+len(joints)
        adjacency = coo_matrix((g, (row, col)), shape=(size, size)).tocsr()
        adjacency += adjacency.T
        extra = diags(adjacency.sum(1).A1)-adjacency
        check(np.max(np.abs(extra.sum(1).A1)) < 1.e-9 and (extra-extra.T).nnz == 0, "transfer")
        graph = block_diag((basis.laplacian(mesh, 1.), coo_matrix((size-n, size-n))),
                           format="csr")+extra
        anchors = np.r_[nodes, list(offered.values())]
        self.matrix, self.basin, diagnostics = basis.reduce_graph(graph, anchors)
        self.entry = [{"element":i, "site":sites[i], "channel":geom["elements"][i]["id"],
                       "connected":bool(component in self.basin[:len(nodes)])}
                      for i, component in zip(offered, self.basin[len(nodes):], strict=True)]
        self.report = dict(position=fraction, graph=diagnostics, cuts=matches, removed=skipped,
                           structures=len(gate), extra_nodes=len(joints), edges=len(g),
                           stations=self.entry, excluded=[s for i, s in sites.items() if i not in offered])


def propose(model, net, point, fitted, level, leads):
    n = len(net.nodes)
    active = np.array([v is not None for v in fitted])
    use, transfer = model.transfer(point, active)
    w = transfer[point]
    check(point not in use and np.all(w >= -1.e-9), "self or negative weight")
    means, amplitude, lo, hi = [np.array(v) for v in zip(*(fitted[k] for k in use))]
    bay = use < n
    near, plain = net.transfer(point, active[:n])
    phase = relative(level, point, near, .001, 1.)[0]
    harmonic = np.stack([fitted[k][1] for k in near])
    waves = np.stack([w@amplitude, w[bay]@amplitude[bay], plain[point]@(harmonic*phase)])
    signal = w@means + np.real(np.exp(1j*leads[:, None]*TIDE_FREQUENCIES)@waves.T)
    result = np.clip(signal, lo.min(), hi.max())
    check(np.isfinite(result).all(), "nonfinite transport")
    return dict(pred=result.tolist(), clipped=(result != signal).sum(0).tolist(),
                donors=use.tolist(), weights=w.tolist(), delta=float(w[~bay].sum()))


def joined(base, dest, status):
    controls, receipt, recovered = libraries(dest)
    reach, meta, _ = cycle(base)
    nodes, stations = catalogue(base, reach)
    check(stations == receipt["stations"], "changed station metadata")
    net = Network(reach, nodes)
    status.update(parent=recovered["digest"], methods=TEST, starts={}, sentinels=0)
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn, closing(
            db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")) as history_db:
        eligible = earlier_sites(history_db, stations)
        coupled = [Joined(base/"native-cycle/versions/ours", reach, nodes, meta, eligible, x)
                   for x in POSITIONS]
        check(all(g.entry == coupled[0].entry for g in coupled), "changed sites")
        status["geometry"] = coupled[0].report
        status["positions"] = [g.report["graph"] for g in coupled]
        for start in range(START, STOP+1, DAY):
            records = status["starts"][iso(start)] = {}
            level = net.physics(base, reach, start)[0]
            fits = [None]*len(nodes)
            for s in stations:
                if s["check"]:
                    continue
                data = measurements(conn, s, "salinity", start-14*DAY, start, HOUR, before=start)
                fit = tide(data)[1]
                if fit is None:
                    fit = restore(history_db, s, "salinity", start)[0]
                fits[s["index"]] = fit
            for assignment in coupled[0].entry:
                value = None
                if assignment["connected"]:
                    name, index = assignment["site"], assignment["element"]
                    value, records[name] = history(history_db, name, index, start)
                fits.append(value)
            for point in range(len(nodes)):
                control = controls["recovered"]["salinity", point, start]
                expected = [k for k, f in enumerate(fits[:len(nodes)]) if
                            k != point and f is not None and net.basin[k] == net.basin[point]]
                check(expected == control["donors"], "changed comparison")
                leads = np.arange(1, len(control["pred"])+1)*HOUR
                guesses = []
                for model in coupled:
                    def trial(values):
                        return propose(model, net, point, values, level, leads)
                    result = trial(fits)
                    changed = fits.copy()
                    changed[point] = (1.e9, np.array([1.e8j]*4), -1.e7, 1.e8)
                    check(trial(changed) == result, "target leaked")
                    changed[point] = None
                    check(trial(changed) == result, "missing target changed fit")
                    status["sentinels"] += 1
                    guesses.append(result)
                yield {**control,
                       "pred":np.column_stack([control["pred"], *[r["pred"] for r in guesses]]).tolist(),
                       "clipped":control["clipped"]+sum((r["clipped"] for r in guesses), []),
                       "weights_joined":guesses[0]["weights"], "indices_joined":guesses[0]["donors"],
                       "delta":[r["delta"] for r in guesses]}


def seal(base, dest):
    path = dest/"combined.jsonl.gz"
    receipt = {}
    with path.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
        for row in joined(base, dest, receipt):
            record(out, row)
    receipt.update(sealed=iso(time.time()), digest=digest(path))
    save(dest/"coupled.json", receipt)
    print(receipt["digest"], len(receipt["geometry"]["cuts"]), receipt["sentinels"])


if __name__ == "__main__":
    seal(*map(Path, sys.argv[1:3]))
